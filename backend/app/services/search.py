import logging
import math
import re
from collections import Counter
from functools import lru_cache

logger = logging.getLogger(__name__)

from app.config import SEMANTIC_MODEL_PATH
from app.schemas import Scheme
from app.services.catalog import load_json
from app.services.privacy import normalize

STOP = set(
    "i am a an is the for of find show me which what can to open now how apply "
    "my with in do need documents required scheme schemes है हैं मुझे लिए की का के कौन सी आवेदन दस्तावेज़ योजना योजनाएँ".split()
)
CATEGORY_ALIASES = {
    "scholarship": "scholarships students scholarship student btech छात्र छात्रा छात्रवृत्ति विद्यार्थी",
    "farmer": "agriculture farming cultivable किसान खेती कृषि",
    "women": "woman women family widow परिवार महिला विधवा",
    "health": "hospital treatment medical health चिकित्सा इलाज अस्पताल",
    "pension": "pensions pension retirement पेंशन वृद्धावस्था",
    "business": "startup entrepreneur credit loans business ऋण व्यवसाय",
}


def tokens(text: str) -> list[str]:
    words = re.findall(r"[\w\u0900-\u097f]+", normalize(text).lower())
    return [word for word in words if len(word) > 1 and word not in STOP]


@lru_cache(maxsize=1)
def categories() -> dict:
    return load_json("categories")


def searchable(scheme: Scheme) -> str:
    labels = categories()
    return " ".join(
        [
            scheme.id.replace("-", " "),
            scheme.name.en,
            scheme.name.hi,
            scheme.summary.en,
            scheme.summary.hi,
            *[
                labels[key][language]
                for key in scheme.categories
                for language in ("en", "hi")
            ],
            *[CATEGORY_ALIASES.get(key, "") for key in scheme.categories],
            scheme.state or "",
        ]
    )


@lru_cache(maxsize=2)
def tfidf_index(documents: tuple[str, ...]):
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
    except ImportError:
        return None
    vectorizer = TfidfVectorizer(analyzer=tokens)
    return vectorizer, vectorizer.fit_transform(documents)


def lexical_scores(query: str, schemes: list[Scheme]) -> dict[str, float]:
    if not schemes or not tokens(query):
        return {}
    corpus = tuple(searchable(scheme) for scheme in schemes)
    index = tfidf_index(corpus)
    if index:
        vectorizer, documents = index
        vector = vectorizer.transform([query])
        scores = (documents @ vector.T).toarray().ravel()
        return {
            scheme.id: float(score)
            for scheme, score in zip(schemes, scores, strict=True)
            if score
        }
    terms = Counter(tokens(query))
    documents = [Counter(tokens(document)) for document in corpus]
    frequencies = Counter(token for document in documents for token in document)
    weights = {
        token: 1 + math.log((1 + len(documents)) / (1 + count))
        for token, count in frequencies.items()
    }
    query_vector = {
        term: count * weights[term] for term, count in terms.items() if term in weights
    }
    norm = math.sqrt(sum(value**2 for value in query_vector.values()))
    if not norm:
        return {}
    scores = {}
    for scheme, document in zip(schemes, documents, strict=True):
        vector = {term: count * weights[term] for term, count in document.items()}
        denominator = norm * math.sqrt(sum(value**2 for value in vector.values()))
        similarity = (
            sum(vector.get(key, 0) * value for key, value in query_vector.items())
            / denominator
        )
        if similarity:
            scores[scheme.id] = similarity
    return scores


@lru_cache(maxsize=1)
def semantic_model():
    try:
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer(SEMANTIC_MODEL_PATH, local_files_only=True)
    except (ImportError, OSError, ValueError):
        logger.warning(
            "Configured semantic model is unavailable. Using lexical search.",
            exc_info=True,
        )
        return None


@lru_cache(maxsize=4)
def semantic_vectors(documents: tuple[str, ...]):
    return semantic_model().encode(documents, normalize_embeddings=True)


def search(query: str, schemes: list[Scheme], *, semantic: bool = True) -> list[Scheme]:
    if not query.strip():
        return schemes
    scores = lexical_scores(query, schemes)
    if semantic and SEMANTIC_MODEL_PATH and schemes:
        model = semantic_model()
        if model is not None:
            corpus = tuple(searchable(scheme) for scheme in schemes)
            query_vector = model.encode(query, normalize_embeddings=True)
            for scheme, score in zip(
                schemes, semantic_vectors(corpus) @ query_vector, strict=True
            ):
                if score >= 0.45:
                    scores[scheme.id] = scores.get(scheme.id, 0) + 0.2 * float(score)
    query_terms = " ".join(tokens(query))
    if query_terms:
        for scheme in schemes:
            if scheme.id not in scores:
                continue
            names = (scheme.id.replace("-", " "), scheme.name.en, scheme.name.hi)
            if any(query_terms == " ".join(tokens(name)) for name in names):
                scores[scheme.id] += 1
            elif any(
                f" {query_terms} " in f" {' '.join(tokens(name))} " for name in names
            ):
                scores[scheme.id] += 0.25
    return sorted(
        (scheme for scheme in schemes if scheme.id in scores),
        key=lambda row: -scores[row.id],
    )
