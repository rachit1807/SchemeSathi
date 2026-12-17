"""Seed entries compiled from the official MahaDBT and NSP scheme records."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKED_ON = "2026-12-17"
MAHADBT = "https://mahadbt2.maharashtra.gov.in/"
NSP = "https://scholarships.gov.in/All-Scholarships"

DEPARTMENTS = {
    "social": (
        "Maharashtra Social Justice and Special Assistance Department",
        "महाराष्ट्र सामाजिक न्याय और विशेष सहायता विभाग",
    ),
    "tribal": (
        "Maharashtra Tribal Development Department",
        "महाराष्ट्र जनजातीय विकास विभाग",
    ),
    "higher": (
        "Maharashtra Directorate of Higher Education",
        "महाराष्ट्र उच्च शिक्षा निदेशालय",
    ),
    "technical": (
        "Maharashtra Directorate of Technical Education",
        "महाराष्ट्र तकनीकी शिक्षा निदेशालय",
    ),
    "school": (
        "Maharashtra School Education and Sports Department",
        "महाराष्ट्र विद्यालय शिक्षा और खेल विभाग",
    ),
    "obc": (
        "Maharashtra OBC, SEBC, VJNT and SBC Welfare Department",
        "महाराष्ट्र ओबीसी, एसईबीसी, वीजेएनटी और एसबीसी कल्याण विभाग",
    ),
    "minority": (
        "Maharashtra Minority Development Department",
        "महाराष्ट्र अल्पसंख्यक विकास विभाग",
    ),
    "art": ("Maharashtra Directorate of Art", "महाराष्ट्र कला निदेशालय"),
    "agriculture": (
        "Maharashtra Agricultural Education Authorities",
        "महाराष्ट्र कृषि शिक्षा प्राधिकरण",
    ),
    "veterinary": (
        "Maharashtra Animal and Fishery Sciences University",
        "महाराष्ट्र पशु और मत्स्य विज्ञान विश्वविद्यालय",
    ),
    "home": ("Ministry of Home Affairs", "गृह मंत्रालय"),
    "aicte": (
        "All India Council for Technical Education",
        "अखिल भारतीय तकनीकी शिक्षा परिषद",
    ),
    "ugc": ("University Grants Commission", "विश्वविद्यालय अनुदान आयोग"),
    "labour": ("Ministry of Labour and Employment", "श्रम और रोज़गार मंत्रालय"),
    "backward": (
        "Department of Social Justice and Empowerment, Backward Classes",
        "सामाजिक न्याय और अधिकारिता विभाग, पिछड़ा वर्ग",
    ),
    "renewable": (
        "Ministry of New and Renewable Energy",
        "नवीन और नवीकरणीय ऊर्जा मंत्रालय",
    ),
    "statistics": (
        "Ministry of Statistics and Programme Implementation",
        "सांख्यिकी और कार्यक्रम कार्यान्वयन मंत्रालय",
    ),
    "icar": ("Indian Council of Agricultural Research", "भारतीय कृषि अनुसंधान परिषद"),
    "social-central": (
        "Department of Social Justice and Empowerment",
        "सामाजिक न्याय और अधिकारिता विभाग",
    ),
    "disability-central": (
        "Department of Empowerment of Persons with Disabilities",
        "दिव्यांगजन सशक्तिकरण विभाग",
    ),
    "education": ("Ministry of Education", "शिक्षा मंत्रालय"),
    "tribal-central": ("Ministry of Tribal Affairs", "जनजातीय कार्य मंत्रालय"),
    "northeast": ("North Eastern Council", "पूर्वोत्तर परिषद"),
    "railways": ("Ministry of Railways", "रेल मंत्रालय"),
}

BENEFITS = {
    "fees": (
        "Eligible tuition and examination fee reimbursement, at the rates for the course and institution.",
        "पाठ्यक्रम और संस्थान की दरों के अनुसार पात्र शिक्षण और परीक्षा शुल्क की प्रतिपूर्ति।",
        "subsidy",
        None,
    ),
    "study-fees": (
        "Covered education fees under the program’s approved schedule.",
        "योजना के अनुमोदित विवरण के अनुसार पात्र शिक्षा शुल्क।",
        "subsidy",
        None,
    ),
    "training": (
        "Vocational training fee reimbursement according to the applicable admission and income category.",
        "लागू प्रवेश तथा आय श्रेणी के अनुसार व्यावसायिक प्रशिक्षण शुल्क की प्रतिपूर्ति।",
        "subsidy",
        None,
    ),
    "maintenance": (
        "Maintenance or living-cost support under the course and accommodation rules.",
        "पाठ्यक्रम और आवास नियमों के अनुसार निर्वाह या रहने के खर्च में सहायता।",
        "cash",
        None,
    ),
    "fee-maintenance": (
        "Assistance with eligible educational costs and maintenance, according to the scheme’s benefit schedule.",
        "योजना की लाभ सूची के अनुसार पात्र शिक्षा और निर्वाह खर्च में सहायता।",
        "cash",
        None,
    ),
    "cash": (
        "A scholarship payment at the applicable level and rates in the official scheme rules.",
        "आधिकारिक योजना नियमों में निर्धारित स्तर और दर के अनुसार छात्रवृत्ति राशि।",
        "cash",
        None,
    ),
    "research": (
        "A stipend or research fellowship under the applicable award and progression rules.",
        "लागू पुरस्कार और शैक्षणिक प्रगति के नियमों के तहत वजीफा या शोधवृत्ति।",
        "cash",
        None,
    ),
    "sc-merit": (
        "₹300 per month for 10 months in an eligible academic year.",
        "पात्र शैक्षणिक वर्ष में दस माह तक ₹300 प्रति माह।",
        "cash",
        3000,
    ),
    "eklavya": (
        "₹5,000 for selected students.",
        "चयनित विद्यार्थियों के लिए ₹5,000।",
        "cash",
        5000,
    ),
    "open-merit": (
        "₹100 per month under the published scheme rules.",
        "प्रकाशित योजना नियमों के अनुसार ₹100 प्रति माह।",
        "cash",
        None,
    ),
    "jnu": (
        "The linked government page lists a monthly scholarship and additional yearly assistance under the applicable resolution.",
        "सरकारी पृष्ठ में लागू संकल्प के तहत मासिक छात्रवृत्ति और अतिरिक्त वार्षिक सहायता की जानकारी दी गई है।",
        "cash",
        None,
    ),
    "junior": (
        "₹50 per month for 10 months under the junior college open merit scheme.",
        "जूनियर कॉलेज खुली मेधा योजना के तहत दस माह तक ₹50 प्रति माह।",
        "cash",
        500,
    ),
    "minority-fees": (
        "Up to ₹50,000 per year or the designated course fees, whichever is lower, under the current scheme rules.",
        "लागू योजना नियमों के तहत प्रति वर्ष ₹50,000 तक या निर्धारित पाठ्यक्रम शुल्क, जो कम हो।",
        "cash",
        50000,
    ),
    "aicte": (
        "₹50,000 for an eligible year of study, subject to the award and renewal limits.",
        "पुरस्कार और नवीनीकरण सीमा के अनुसार पात्र अध्ययन वर्ष के लिए ₹50,000।",
        "cash",
        50000,
    ),
    "coaching": (
        "Approved coaching support for notified examinations under the scheme.",
        "योजना के तहत अधिसूचित परीक्षाओं के लिए अनुमोदित कोचिंग सहायता।",
        "service",
        None,
    ),
    "icar-ug": (
        "The published guideline lists ₹2,000 per month for the undergraduate award.",
        "प्रकाशित दिशानिर्देश में स्नातक पुरस्कार के लिए ₹2,000 प्रति माह का उल्लेख है।",
        "cash",
        None,
    ),
    "icar-pg": (
        "The published guideline lists ₹3,000 per month for the postgraduate award.",
        "प्रकाशित दिशानिर्देश में स्नातकोत्तर पुरस्कार के लिए ₹3,000 प्रति माह का उल्लेख है।",
        "cash",
        None,
    ),
    "nmmss": (
        "₹12,000 per year for a selected eligible student under the scheme.",
        "योजना के तहत चयनित पात्र विद्यार्थी को ₹12,000 प्रति वर्ष।",
        "cash",
        12000,
    ),
}

DOCUMENTS = {
    "income": (
        "Income certificate",
        "आय प्रमाणपत्र",
        "Check the format and issuing authority in the official notice, then contact your revenue office.",
        "सरकारी सूचना में प्रारूप और जारीकर्ता की जाँच करें, फिर अपने राजस्व कार्यालय से संपर्क करें।",
    ),
    "caste": (
        "Community or caste proof",
        "समुदाय या जाति प्रमाण",
        "Use the certificate or caste validity proof specified in the government checklist.",
        "सरकारी सूची में बताया गया जाति या जाति वैधता प्रमाण इस्तेमाल करें।",
    ),
    "marks": (
        "Qualifying marksheet",
        "पात्रता परीक्षा का अंकपत्र",
        "Get the relevant board or university marksheet named in the notice.",
        "सूचना में बताए गए बोर्ड या विश्वविद्यालय का अंकपत्र प्राप्त करें।",
    ),
    "admission": (
        "Admission or study certificate",
        "प्रवेश या अध्ययन प्रमाणपत्र",
        "Ask your institution for the admission receipt or bonafide certificate accepted for the scheme.",
        "योजना में मान्य प्रवेश रसीद या बोनाफाइड प्रमाणपत्र संस्थान से प्राप्त करें।",
    ),
    "domicile": (
        "Domicile certificate",
        "अधिवास प्रमाणपत्र",
        "Ask the state’s authorized revenue or certificate service about the required proof.",
        "आवश्यक प्रमाण के लिए राज्य की अधिकृत राजस्व या प्रमाणपत्र सेवा से संपर्क करें।",
    ),
    "disability": (
        "Disability certificate",
        "दिव्यांगता प्रमाणपत्र",
        "Obtain the prescribed proof from the authorized certification authority and use it only on the government portal.",
        "निर्धारित प्रमाण अधिकृत प्रमाणन संस्था से लें और उसे केवल सरकारी पोर्टल पर इस्तेमाल करें।",
    ),
    "hostel": (
        "Hostel or accommodation proof",
        "छात्रावास या आवास प्रमाण",
        "Get the current certificate or receipt accepted by the scheme from the hostel or institution.",
        "छात्रावास या संस्थान से योजना में मान्य वर्तमान प्रमाणपत्र या रसीद प्राप्त करें।",
    ),
    "service": (
        "Dependency or service evidence, where applicable",
        "जहाँ लागू हो, आश्रित या सेवा का प्रमाण",
        "Check which status document the official guidelines require for your circumstances.",
        "अपने मामले में आवश्यक स्थिति प्रमाणपत्र की जानकारी आधिकारिक दिशानिर्देश में देखें।",
    ),
    "cap": (
        "Centralized admission allotment",
        "केंद्रीकृत प्रवेश आवंटन",
        "Use your allotment letter if the official scheme requires centralized admission for your course.",
        "पाठ्यक्रम के लिए योजना में केंद्रीकृत प्रवेश आवश्यक हो तो अपना आवंटन पत्र इस्तेमाल करें।",
    ),
    "minority": (
        "Minority status declaration",
        "अल्पसंख्यक स्थिति की घोषणा",
        "Check the prescribed declaration or accepted evidence on the official scheme page.",
        "सरकारी योजना पृष्ठ पर निर्धारित घोषणा या स्वीकृत प्रमाण देखें।",
    ),
}
DOC_IDS = {
    "income": "income-certificate",
    "caste": "caste-certificate",
    "marks": "marksheet",
    "admission": "admission-certificate",
    "domicile": "domicile-certificate",
    "disability": "disability-certificate",
    "hostel": "hostel-proof",
    "service": "eligibility-status-proof",
    "cap": "cap-allotment",
    "minority": "minority-declaration",
}


def text(en: str, hi: str) -> dict:
    return {"en": en, "hi": hi}


def criterion(field: str, op: str, value, en: str, hi: str) -> dict:
    return {"field": field, "op": op, "value": value, "label": text(en, hi)}


def source_check(key: str, en: str, hi: str) -> dict:
    return {**criterion("source_checks", "eq", True, en, hi), "check_key": key}


def basic_filters(filters: str):
    for value in filter(None, filters.split(",")):
        if value.startswith("income"):
            separator = ">" if ">" in value else "="
            amount = int(value.split(separator, 1)[1])
            label = f"₹{amount:,}"
            if separator == ">":
                yield criterion(
                    "income_annual",
                    "gt",
                    amount,
                    f"Annual family income above {label}",
                    f"परिवार की वार्षिक आय {label} से अधिक",
                )
            else:
                yield criterion(
                    "income_annual",
                    "lte",
                    amount,
                    f"Annual family income up to {label}",
                    f"परिवार की वार्षिक आय {label} तक",
                )
        elif value in {"SC", "ST", "OBC"}:
            yield criterion(
                "category",
                "eq",
                value,
                f"Belongs to the {value} category",
                f"{dict(SC='अजा', ST='अजजा', OBC='ओबीसी')[value]} श्रेणी में आते हैं",
            )
        elif value == "woman":
            yield criterion(
                "gender",
                "eq",
                "woman",
                "Scheme is for female students",
                "योजना छात्राओं के लिए है",
            )
        elif value == "minority":
            yield criterion(
                "minority",
                "eq",
                True,
                "Belongs to an eligible notified minority community",
                "पात्र अधिसूचित अल्पसंख्यक समुदाय से हैं",
            )
        elif value == "disability":
            yield criterion(
                "disability",
                "eq",
                True,
                "Has a disability covered by the official rules",
                "सरकारी नियमों में शामिल दिव्यांगता है",
            )
        elif value in {"undergraduate", "postgraduate"}:
            hindi = "स्नातक" if value == "undergraduate" else "स्नातकोत्तर"
            yield criterion(
                "education_level",
                "eq",
                value,
                f"Studying at {value} level",
                f"{hindi} स्तर की पढ़ाई कर रहे हैं",
            )
        else:
            raise ValueError(f"Unknown source filter: {value}")


def documents_for(keys: str) -> list[dict]:
    return [
        {
            "id": DOC_IDS[key],
            "label": text(*DOCUMENTS[key][:2]),
            "guidance": text(*DOCUMENTS[key][2:]),
        }
        for key in keys.split(",")
    ]


def scholarship_schemes() -> list[dict]:
    sources = json.loads((HERE / "catalog_sources.json").read_text(encoding="utf-8"))
    output = []
    for group, filename in (
        ("maha", "maharashtra_catalog.txt"),
        ("nsp", "national_catalog.txt"),
    ):
        for line in (HERE / filename).read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#"):
                continue
            (
                number,
                slug,
                department,
                name,
                hindi,
                condition,
                condition_hi,
                benefit,
                filters,
                documents,
            ) = line.split("|")
            maharashtra = group == "maha"
            identifier = f"maha-{slug}" if maharashtra else slug
            location = (
                [
                    criterion(
                        "state",
                        "eq",
                        "Maharashtra",
                        "Maharashtra residence or domicile",
                        "महाराष्ट्र निवास या अधिवास",
                    )
                ]
                if maharashtra
                else []
            )
            rules = [
                *location,
                criterion(
                    "occupation",
                    "eq",
                    "student",
                    "Current or newly admitted student",
                    "वर्तमान या नया प्रवेश प्राप्त विद्यार्थी",
                ),
                *basic_filters(filters),
                source_check(identifier, condition, condition_hi),
            ]
            categories = ["scholarship", "education"]
            if "disability" in filters:
                categories.append("disability")
            if "woman" in filters:
                categories.append("women")
            if benefit == "coaching":
                categories.append("employment")
            metadata = sources[group][number]
            en, hi, benefit_type, amount = BENEFITS[benefit]
            if maharashtra:
                start, deadline, status, source = (
                    None,
                    None,
                    "verify-at-source",
                    metadata,
                )
                steps = [
                    text(
                        "Review this program’s eligibility and fee schedule in the linked MahaDBT scheme record.",
                        "दिए गए महा-डीबीटी योजना पृष्ठ पर पात्रता और शुल्क विवरण पढ़ें।",
                    ),
                    text(
                        "Open the current MahaDBT portal, complete the student profile, and select this exact program in the active academic-year listing.",
                        "वर्तमान महा-डीबीटी पोर्टल खोलें, विद्यार्थी प्रोफ़ाइल भरें और सक्रिय शैक्षणिक वर्ष की सूची में यही योजना चुनें।",
                    ),
                    text(
                        "Submit the requested evidence on MahaDBT and check the institution verification status.",
                        "महा-डीबीटी पर मांगे गए प्रमाण जमा करें और संस्थान सत्यापन स्थिति जाँचें।",
                    ),
                ]
                note = text(
                    "The linked scheme record provides the eligibility and document requirements. MahaDBT identifies its 2.0 portal for 2026–27 applications. Confirm the current window and any revised rules there.",
                    "दिया गया योजना पृष्ठ पात्रता और दस्तावेज़ों की शर्तें बताता है। महा-डीबीटी ने 2026–27 के आवेदन के लिए 2.0 पोर्टल बताया है। वर्तमान अवधि और बदले हुए नियम वहीं जाँचें।",
                )
            else:
                start, deadline, status, source = (
                    metadata[key] for key in ("start", "deadline", "status", "source")
                )
                if number == "291":
                    status = "verify-at-source"
                steps = [
                    text(
                        "Open the scheme listing and use its current specifications to check your course and application type.",
                        "योजना सूची खोलकर नवीनतम शर्तों में अपना पाठ्यक्रम और आवेदन प्रकार जाँचें।",
                    ),
                    text(
                        "Sign in to the National Scholarship Portal and select the exact scheme for your academic year.",
                        "राष्ट्रीय छात्रवृत्ति पोर्टल पर साइन इन करें और अपने शैक्षणिक वर्ष की यही योजना चुनें।",
                    ),
                    text(
                        "Submit the official application and follow the relevant institution or department verification.",
                        "आधिकारिक आवेदन जमा करें और संबंधित संस्थान या विभाग के सत्यापन की स्थिति देखें।",
                    ),
                ]
                note = text(
                    "The National Scholarship Portal publishes the applicant window. Confirm institution and verification cutoffs there.",
                    "राष्ट्रीय छात्रवृत्ति पोर्टल आवेदन अवधि प्रकाशित करता है। संस्थान और सत्यापन की अंतिम तिथियाँ वहीं देखें।",
                )
                if metadata["renewal"]:
                    note = text(
                        "The listed window applies to renewal applications. Check the official portal for a separate fresh-application window.",
                        "सूचीबद्ध समय-सीमा नवीनीकरण आवेदनों की है। नए आवेदन की अलग अवधि के लिए सरकारी पोर्टल देखें।",
                    )
                elif number == "188":
                    note = text(
                        "Check state-specific exceptions in the NSP announcements before preparing an application.",
                        "आवेदन तैयार करने से पहले एनएसपी की घोषणाओं में राज्य-विशिष्ट अपवाद देखें।",
                    )
                elif number == "291":
                    note = text(
                        "NSP shows an applicant date later than two verification cutoffs. Confirm the applicable window with the state nodal officer or official portal.",
                        "एनएसपी में आवेदन की तारीख दो सत्यापन अंतिम तिथियों के बाद है। लागू अवधि की पुष्टि राज्य नोडल अधिकारी या सरकारी पोर्टल से करें।",
                    )
            output.append(
                {
                    "id": identifier,
                    "name": text(name, hindi),
                    "department": text(*DEPARTMENTS[department]),
                    "level": "state" if maharashtra else "central",
                    "state": "Maharashtra" if maharashtra else None,
                    "categories": categories,
                    "summary": text(condition, condition_hi),
                    "benefits": text(en, hi),
                    "benefit_type": benefit_type,
                    "benefit_amount": amount,
                    "rules": {"operator": "and", "rules": rules},
                    "documents": documents_for(documents),
                    "steps": steps,
                    "application_mode": "online",
                    "official_url": MAHADBT if maharashtra else NSP,
                    "source_url": source,
                    "start_date": start,
                    "deadline": deadline,
                    "last_verified": CHECKED_ON,
                    "source_note": note,
                    "status": status,
                }
            )
    return output
