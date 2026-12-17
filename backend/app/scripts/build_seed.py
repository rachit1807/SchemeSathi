"""Encode the starter catalog from the official sources listed in each entry."""

import json
from pathlib import Path

from app.scripts.catalog_expansion import scholarship_schemes
from app.scripts.public_programs import public_programs

DATA = Path(__file__).resolve().parents[1] / "data"
REVIEWED_ON = "2026-12-16"


def t(en, hi):
    return {"en": en, "hi": hi}


def rule(field, op, value, en, hi):
    return {"field": field, "op": op, "value": value, "label": t(en, hi)}


def doc(key, en, hi, guidance_en, guidance_hi):
    return {"id": key, "label": t(en, hi), "guidance": t(guidance_en, guidance_hi)}


def scheme(
    key,
    name,
    department,
    categories,
    summary,
    benefits,
    benefit_type,
    rules,
    official,
    source,
    documents,
    steps,
    *,
    state=None,
    amount=None,
    mode="online",
    start=None,
    deadline=None,
    status="verify-at-source",
    note=None,
):
    return {
        "id": key,
        "name": name,
        "department": department,
        "level": "state" if state else "central",
        "state": state,
        "categories": categories,
        "summary": summary,
        "benefits": benefits,
        "benefit_type": benefit_type,
        "benefit_amount": amount,
        "rules": {"operator": "and", "rules": rules},
        "documents": documents,
        "steps": steps,
        "application_mode": mode,
        "official_url": official,
        "source_url": source,
        "start_date": start,
        "deadline": deadline,
        "last_verified": REVIEWED_ON,
        "status": status,
        "source_note": note
        or t(
            "The linked government source supports this summary. Confirm the current application instructions and window on the official portal.",
            "यह सारांश दिए गए सरकारी स्रोत पर आधारित है। आवेदन के वर्तमान निर्देश और समय-सीमा आधिकारिक पोर्टल पर देखें।",
        ),
    }


income = doc(
    "income-certificate",
    "Income certificate",
    "आय प्रमाणपत्र",
    "Ask your local revenue office or e-District service.",
    "स्थानीय राजस्व कार्यालय या ई-डिस्ट्रिक्ट सेवा से संपर्क करें।",
)
marks = doc(
    "marksheet",
    "Marksheet",
    "अंकपत्र",
    "Request it from your school, board or college.",
    "अपने विद्यालय, बोर्ड या कॉलेज से प्राप्त करें।",
)
caste = doc(
    "caste-certificate",
    "Caste certificate",
    "जाति प्रमाणपत्र",
    "Use your district's authorized certificate service.",
    "जिले की अधिकृत प्रमाणपत्र सेवा का उपयोग करें।",
)
identity = doc(
    "identity",
    "Identity document",
    "पहचान दस्तावेज़",
    "Follow the identity requirements on the official portal.",
    "आधिकारिक पोर्टल पर दिए गए पहचान संबंधी निर्देशों का पालन करें।",
)

schemes = [
    scheme(
        "pm-kisan",
        t("PM-KISAN Samman Nidhi", "पीएम-किसान सम्मान निधि"),
        t("Ministry of Agriculture and Farmers Welfare", "कृषि एवं किसान कल्याण मंत्रालय"),
        ["farmer"],
        t(
            "Income support for eligible landholding farmer families.",
            "पात्र भूमिधारक किसान परिवारों के लिए आय सहायता।",
        ),
        t("₹6,000 per year in three instalments.", "तीन किस्तों में ₹6,000 प्रति वर्ष।"),
        "cash",
        [
            rule(
                "owns_farmland",
                "eq",
                True,
                "Family owns cultivable land in official records",
                "सरकारी अभिलेखों में परिवार के पास खेती योग्य भूमि है",
            ),
            rule(
                "eligible_pmkisan_household",
                "eq",
                True,
                "Family meets the official exclusion criteria",
                "परिवार आधिकारिक अपवर्जन नियमों के अनुसार पात्र है",
            ),
        ],
        "https://pmkisan.gov.in/",
        "https://pmkisan.gov.in/Documents/RevisedPM-KISANOperationalGuidelines%28English%29.pdf",
        [
            doc(
                "land-records",
                "Land records",
                "भूमि अभिलेख",
                "Check the current records with the state land or revenue office.",
                "राज्य के भूमि या राजस्व कार्यालय से नवीनतम अभिलेख जाँचें।",
            ),
            identity,
        ],
        [
            t("Review the official operational guidelines.", "आधिकारिक दिशानिर्देश देखें।"),
            t(
                "Use New Farmer Registration on the PM-KISAN portal and follow the state verification instructions.",
                "पीएम-किसान पोर्टल पर नया किसान पंजीकरण खोलें और राज्य सत्यापन के निर्देशों का पालन करें।",
            ),
        ],
        amount=6000,
    ),
    scheme(
        "ujjwala",
        t("Pradhan Mantri Ujjwala Yojana", "प्रधानमंत्री उज्ज्वला योजना"),
        t("Ministry of Petroleum and Natural Gas", "पेट्रोलियम और प्राकृतिक गैस मंत्रालय"),
        ["women"],
        t(
            "LPG connection support for eligible women from poor households.",
            "गरीब परिवारों की पात्र महिलाओं के लिए एलपीजी कनेक्शन सहायता।",
        ),
        t(
            "An LPG connection for eligible applicants under Ujjwala 2.0.",
            "उज्ज्वला 2.0 के तहत पात्र आवेदकों को एलपीजी कनेक्शन।",
        ),
        "subsidy",
        [
            rule("age", "gte", 18, "Age 18 or above", "आयु कम से कम 18 वर्ष"),
            rule("gender", "eq", "woman", "Applicant is a woman", "आवेदक महिला है"),
            rule(
                "household_has_lpg",
                "eq",
                False,
                "No existing household LPG connection",
                "घर में पहले से एलपीजी कनेक्शन नहीं है",
            ),
            rule(
                "eligible_lpg_household",
                "eq",
                True,
                "Household qualifies under the prescribed deprivation declaration",
                "निर्धारित वंचना घोषणा के अनुसार परिवार पात्र है",
            ),
        ],
        "https://www.pmuy.gov.in/ujjwala2.html",
        "https://www.pmuy.gov.in/ujjwala2.html",
        [
            identity,
            doc(
                "ration-card",
                "Ration card or household composition proof",
                "राशन कार्ड या परिवार संरचना का प्रमाण",
                "Check the accepted documents or migrant declaration on the official page.",
                "आधिकारिक पृष्ठ पर स्वीकृत दस्तावेज़ या प्रवासी घोषणा देखें।",
            ),
            doc(
                "deprivation-declaration",
                "Deprivation declaration",
                "वंचना घोषणा",
                "Use the form on the official scheme page.",
                "आधिकारिक योजना पृष्ठ का प्रपत्र इस्तेमाल करें।",
            ),
            doc(
                "bank-proof",
                "Bank proof",
                "बैंक प्रमाण",
                "Check the officially accepted proof with your bank or distributor.",
                "बैंक या वितरक से स्वीकृत प्रमाण की जानकारी लें।",
            ),
        ],
        [
            t(
                "Review the checklist and download the prescribed forms.",
                "सूची देखें और निर्धारित प्रपत्र डाउनलोड करें।",
            ),
            t(
                "Apply through the online link or at your chosen LPG distributor.",
                "ऑनलाइन लिंक या चुने हुए एलपीजी वितरक के माध्यम से आवेदन करें।",
            ),
        ],
        mode="both",
    ),
    scheme(
        "pm-usp-csss",
        t("PM-USP Central Sector Scholarship", "पीएम-यूएसपी केंद्रीय क्षेत्र छात्रवृत्ति"),
        t("Department of Higher Education", "उच्च शिक्षा विभाग"),
        ["scholarship", "education"],
        t(
            "Merit-cum-means support for eligible college and university students.",
            "पात्र कॉलेज और विश्वविद्यालय छात्रों के लिए योग्यता एवं आय आधारित सहायता।",
        ),
        t(
            "Financial assistance toward day-to-day higher education expenses.",
            "उच्च शिक्षा के दैनिक खर्चों के लिए वित्तीय सहायता।",
        ),
        "cash",
        [
            rule(
                "board_percentile",
                "gt",
                80,
                "Above the 80th percentile in the Class XII board stream",
                "कक्षा 12 की बोर्ड स्ट्रीम में 80वें पर्सेंटाइल से ऊपर",
            ),
            rule(
                "income_annual",
                "lte",
                450000,
                "Annual family income up to ₹4,50,000",
                "वार्षिक पारिवारिक आय ₹4,50,000 तक",
            ),
            rule(
                "regular_course",
                "eq",
                True,
                "Enrolled in a regular course",
                "नियमित पाठ्यक्रम में नामांकन",
            ),
            rule(
                "has_other_scholarship",
                "eq",
                False,
                "No other scholarship or fee reimbursement",
                "अन्य छात्रवृत्ति या शुल्क प्रतिपूर्ति नहीं",
            ),
            rule(
                "meets_csss_application_rules",
                "eq",
                True,
                "Meets the remaining official fresh-application requirements",
                "नए आवेदन की शेष आधिकारिक शर्तें पूरी हैं",
            ),
        ],
        "https://scholarships.gov.in/",
        "https://www.education.gov.in/sites/upload_files/mhrd/files/upload_document/FAQs_PM_USP2526.pdf",
        [marks, income],
        [
            t(
                "Read the Ministry of Education guidance for fresh applications.",
                "नए आवेदन के लिए शिक्षा मंत्रालय के निर्देश पढ़ें।",
            ),
            t(
                "Look for the current scheme window on the National Scholarship Portal and follow its submission and verification process.",
                "राष्ट्रीय छात्रवृत्ति पोर्टल पर वर्तमान आवेदन अवधि देखें और आवेदन व सत्यापन प्रक्रिया का पालन करें।",
            ),
        ],
        deadline="2026-12-31",
        status="active",
        note=t(
            "The National Scholarship Portal lists 31 December 2026 for fresh applications. The eligibility summary uses the Ministry FAQ. Review the current specifications before applying.",
            "राष्ट्रीय छात्रवृत्ति पोर्टल पर नए आवेदन की अंतिम तिथि 31 दिसंबर 2026 है। पात्रता सारांश मंत्रालय के प्रश्नोत्तर पर आधारित है। आवेदन से पहले मौजूदा शर्तें पढ़ें।",
        ),
    ),
    scheme(
        "pm-jay-70",
        t("Ayushman Bharat PM-JAY for ages 70+", "आयुष्मान भारत पीएम-जय: 70 वर्ष और अधिक"),
        t("National Health Authority", "राष्ट्रीय स्वास्थ्य प्राधिकरण"),
        ["health", "senior"],
        t(
            "Health coverage for Indian citizens aged 70 or above.",
            "70 वर्ष या अधिक आयु के भारतीय नागरिकों के लिए स्वास्थ्य कवर।",
        ),
        t(
            "Up to ₹5 lakh annual hospital coverage, subject to PM-JAY family and top-up rules.",
            "पीएम-जय के परिवार और अतिरिक्त कवर के नियमों के अनुसार अस्पताल उपचार के लिए सालाना ₹5 लाख तक।",
        ),
        "insurance",
        [
            rule("age", "gte", 70, "Age 70 or above", "आयु कम से कम 70 वर्ष"),
            rule("indian_citizen", "eq", True, "Indian citizen", "भारतीय नागरिक"),
        ],
        "https://beneficiary.nha.gov.in/",
        "https://nha.gov.in/img/resources/English_FAQs_related_to_the_benefits_for_senior_citizens.pdf",
        [identity],
        [
            t(
                "Read the National Health Authority FAQ on the official source page.",
                "आधिकारिक स्रोत पर राष्ट्रीय स्वास्थ्य प्राधिकरण के प्रश्नोत्तर पढ़ें।",
            ),
            t(
                "Use the beneficiary portal to check enrollment instructions.",
                "पंजीकरण के निर्देशों के लिए लाभार्थी पोर्टल खोलें।",
            ),
        ],
        amount=500000,
    ),
    scheme(
        "atal-pension",
        t("Atal Pension Yojana", "अटल पेंशन योजना"),
        t("Department of Financial Services", "वित्तीय सेवा विभाग"),
        ["pension", "senior"],
        t(
            "A contributory pension scheme for eligible new subscribers.",
            "पात्र नए सदस्यों के लिए अंशदान आधारित पेंशन योजना।",
        ),
        t(
            "The chosen contribution supports a minimum monthly pension of ₹1,000–₹5,000 from age 60.",
            "चुने गए अंशदान के अनुसार 60 वर्ष की आयु से ₹1,000–₹5,000 की न्यूनतम मासिक पेंशन।",
        ),
        "pension",
        [
            rule("age", "between", [18, 40], "Age 18 to 40", "आयु 18 से 40 वर्ष"),
            rule(
                "income_taxpayer",
                "eq",
                False,
                "New subscriber is not an income-tax payer",
                "नया सदस्य आयकरदाता नहीं है",
            ),
            rule(
                "has_savings_account",
                "eq",
                True,
                "Has a savings account for contributions",
                "अंशदान के लिए बचत खाता है",
            ),
        ],
        "https://www.pib.gov.in/newsite/erelcontent.aspx?lang=2&reg=48&relid=288677",
        "https://www.pib.gov.in/newsite/erelcontent.aspx?lang=2&reg=48&relid=288677",
        [
            doc(
                "bank-proof",
                "Bank proof",
                "बैंक प्रमाण",
                "Ask your bank which records are accepted for enrollment.",
                "नामांकन के लिए स्वीकृत दस्तावेज़ों की जानकारी अपने बैंक से लें।",
            )
        ],
        [
            t("Review the contribution and pension options.", "अंशदान और पेंशन विकल्प देखें।"),
            t(
                "Ask the bank that holds your savings account about enrollment.",
                "नामांकन की जानकारी अपने बचत खाता वाले बैंक से लें।",
            ),
        ],
        mode="both",
    ),
    scheme(
        "pm-vishwakarma",
        t("PM Vishwakarma", "पीएम विश्वकर्मा"),
        t(
            "Ministry of Micro, Small and Medium Enterprises",
            "सूक्ष्म, लघु और मध्यम उद्यम मंत्रालय",
        ),
        ["employment", "business"],
        t(
            "Support for artisans and craftspeople in 18 traditional trades.",
            "18 पारंपरिक व्यवसायों के कारीगरों और शिल्पकारों के लिए सहायता।",
        ),
        t(
            "Training, toolkit support, credit and market support under scheme rules.",
            "योजना के नियमों के अनुसार प्रशिक्षण, उपकरण, ऋण और बाज़ार सहायता।",
        ),
        "loan",
        [
            rule("age", "gte", 18, "Age 18 or above", "आयु कम से कम 18 वर्ष"),
            rule(
                "notified_artisan",
                "eq",
                True,
                "Works in one of the notified traditional trades",
                "अधिसूचित पारंपरिक व्यवसाय में कार्यरत",
            ),
            rule(
                "meets_artisan_program_rules",
                "eq",
                True,
                "Meets the remaining official household and loan conditions",
                "परिवार और ऋण की शेष आधिकारिक शर्तें पूरी हैं",
            ),
        ],
        "https://pmvishwakarma.gov.in/",
        "https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=1959098&lang=2&reg=48",
        [identity],
        [
            t(
                "Check the list of trades and other conditions in the official guidelines.",
                "आधिकारिक दिशानिर्देशों में व्यवसायों की सूची और अन्य शर्तें देखें।",
            ),
            t(
                "Check the official portal for the Common Service Centre registration process.",
                "सामान्य सेवा केंद्र की पंजीकरण प्रक्रिया आधिकारिक पोर्टल पर देखें।",
            ),
        ],
        mode="both",
    ),
    scheme(
        "bihar-post-matric-sc-st",
        t(
            "Bihar Post-Matric Scholarship for SC/ST",
            "बिहार एससी/एसटी पोस्ट-मैट्रिक छात्रवृत्ति",
        ),
        t("Bihar Education Department", "बिहार शिक्षा विभाग"),
        ["scholarship", "education"],
        t(
            "Post-matric scholarship for eligible SC and ST students in Bihar.",
            "बिहार के पात्र एससी और एसटी विद्यार्थियों के लिए पोस्ट-मैट्रिक छात्रवृत्ति।",
        ),
        t(
            "Education assistance under the notified academic session.",
            "अधिसूचित शैक्षणिक सत्र के अंतर्गत शिक्षा सहायता।",
        ),
        "cash",
        [
            rule("state", "eq", "Bihar", "Bihar residence", "बिहार का निवास"),
            rule(
                "category",
                "in",
                ["SC", "ST"],
                "Scheduled Caste or Scheduled Tribe",
                "अनुसूचित जाति या अनुसूचित जनजाति",
            ),
            rule(
                "occupation", "eq", "student", "Currently studying", "वर्तमान में अध्ययनरत"
            ),
            rule(
                "meets_bihar_pms_rules",
                "eq",
                True,
                "Meets the current course, institution and other admission rules",
                "वर्तमान पाठ्यक्रम, संस्थान और अन्य प्रवेश नियम पूरे हैं",
            ),
        ],
        "https://scstpmsonline.bihar.gov.in/2026-27/pms/pms_online/",
        "https://scstpmsonline.bihar.gov.in/2026-27/pms/pms_online/",
        [caste, marks],
        [
            t(
                "Check the official student portal for the current academic year and course coverage.",
                "वर्तमान शैक्षणिक वर्ष और पाठ्यक्रम की जानकारी के लिए सरकारी छात्र पोर्टल देखें।",
            ),
            t(
                "When applications are open, register and follow institution and district verification steps.",
                "आवेदन खुले हों तो पंजीकरण करें और संस्थान व जिला सत्यापन चरण पूरे करें।",
            ),
        ],
        state="Bihar",
        start="2026-07-15",
        deadline="2026-09-30",
        status="closed",
    ),
    scheme(
        "national-widow-pension",
        t(
            "Indira Gandhi National Widow Pension Scheme",
            "इंदिरा गांधी राष्ट्रीय विधवा पेंशन योजना",
        ),
        t("Ministry of Rural Development", "ग्रामीण विकास मंत्रालय"),
        ["women", "pension"],
        t(
            "Pension support for eligible widows from below-poverty-line families.",
            "गरीबी रेखा से नीचे के परिवारों की पात्र विधवाओं के लिए पेंशन सहायता।",
        ),
        t(
            "Central assistance of ₹300 per month for the 40–79 age group. State supplements vary.",
            "40–79 आयु वर्ग के लिए केंद्र से ₹300 प्रति माह। राज्य की अतिरिक्त सहायता अलग हो सकती है।",
        ),
        "pension",
        [
            rule(
                "age",
                "between",
                [40, 79],
                "Age 40 to 79 for this pension category",
                "इस पेंशन श्रेणी के लिए आयु 40 से 79 वर्ष",
            ),
            rule("gender", "eq", "woman", "Applicant is a woman", "आवेदक महिला है"),
            rule(
                "marital_status",
                "eq",
                "widowed",
                "Applicant is widowed",
                "आवेदक विधवा है",
            ),
            rule(
                "bpl",
                "eq",
                True,
                "Family falls below the poverty line under program rules",
                "योजना के नियमों के अनुसार परिवार गरीबी रेखा से नीचे है",
            ),
        ],
        "https://nsap.nic.in/",
        "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2210378&lang=1&reg=1",
        [
            doc(
                "bpl-proof",
                "BPL proof",
                "बीपीएल प्रमाण",
                "Ask your local scheme office which state records it accepts.",
                "स्थानीय योजना कार्यालय से स्वीकृत राज्य दस्तावेज़ों के बारे में पूछें।",
            )
        ],
        [
            t(
                "Review the National Social Assistance Programme information.",
                "राष्ट्रीय सामाजिक सहायता कार्यक्रम की जानकारी देखें।",
            ),
            t(
                "Confirm your state’s application process with the local welfare or rural development office.",
                "स्थानीय कल्याण या ग्रामीण विकास कार्यालय से अपने राज्य की आवेदन प्रक्रिया की पुष्टि करें।",
            ),
        ],
        amount=300,
        mode="offline",
    ),
]

schemes.extend(
    [
        scheme(
            "maharashtra-sc-post-matric",
            t(
                "Maharashtra Post-Matric Scholarship for SC and Neo-Buddhist students",
                "एससी और नव-बौद्ध विद्यार्थियों के लिए महाराष्ट्र पोस्ट-मैट्रिक छात्रवृत्ति",
            ),
            t(
                "Social Justice and Special Assistance Department, Maharashtra",
                "सामाजिक न्याय और विशेष सहायता विभाग, महाराष्ट्र",
            ),
            ["scholarship", "education"],
            t(
                "Post-matric financial assistance for eligible SC and Neo-Buddhist students in Maharashtra.",
                "महाराष्ट्र के पात्र एससी और नव-बौद्ध विद्यार्थियों के लिए पोस्ट-मैट्रिक वित्तीय सहायता।",
            ),
            t(
                "Eligible tuition, exam fees and maintenance allowance subject to official rules.",
                "आधिकारिक नियमों के अनुसार पात्र शिक्षण शुल्क, परीक्षा शुल्क और निर्वाह भत्ता।",
            ),
            "cash",
            [
                rule(
                    "state",
                    "eq",
                    "Maharashtra",
                    "Maharashtra domicile",
                    "महाराष्ट्र का अधिवास",
                ),
                rule(
                    "occupation",
                    "eq",
                    "student",
                    "Currently studying",
                    "वर्तमान में अध्ययनरत",
                ),
                rule(
                    "income_annual",
                    "lte",
                    250000,
                    "Family income up to ₹2,50,000 annually",
                    "परिवार की वार्षिक आय ₹2,50,000 तक",
                ),
                rule(
                    "maharashtra_sc_pms_eligible",
                    "eq",
                    True,
                    "Meets the official community, prior study and institution requirements",
                    "आधिकारिक समुदाय, पूर्व शिक्षा और संस्थान की शर्तें पूरी हैं",
                ),
            ],
            "https://mahadbt.maharashtra.gov.in/",
            "https://www.mahadbt.maharashtra.gov.in/SchemeData/SchemeData?str=E9DDFA703C38E51ACE99921E698B1EE85995B38445F14746E1B0DD7E66FFF88B",
            [income, caste, marks],
            [
                t(
                    "Review the official MahaDBT scholarship page and document list.",
                    "महा-डीबीटी का आधिकारिक छात्रवृत्ति पृष्ठ और दस्तावेज़ सूची देखें।",
                ),
                t(
                    "Sign in to MahaDBT when the application window is open and follow the institution approval steps.",
                    "आवेदन खुले होने पर महा-डीबीटी में साइन इन करें और संस्थान सत्यापन के चरणों का पालन करें।",
                ),
            ],
            state="Maharashtra",
        ),
        scheme(
            "pm-fasal-bima",
            t("Pradhan Mantri Fasal Bima Yojana", "प्रधानमंत्री फसल बीमा योजना"),
            t(
                "Ministry of Agriculture and Farmers Welfare",
                "कृषि एवं किसान कल्याण मंत्रालय",
            ),
            ["farmer"],
            t(
                "Crop insurance for eligible farmers and notified crops.",
                "पात्र किसानों और अधिसूचित फसलों के लिए फसल बीमा।",
            ),
            t(
                "Insurance for covered crop losses as set out in the applicable season notification.",
                "संबंधित मौसम की अधिसूचना के अनुसार कवर किए गए फसल नुकसान का बीमा।",
            ),
            "insurance",
            [
                rule(
                    "pmfby_notified_crop",
                    "eq",
                    True,
                    "Cultivates a notified crop in the notified area",
                    "अधिसूचित क्षेत्र में अधिसूचित फसल उगाते हैं",
                ),
                rule(
                    "pmfby_insurable_interest",
                    "eq",
                    True,
                    "Can show insurable interest under the current season notice",
                    "वर्तमान मौसम की अधिसूचना के अनुसार बीमायोग्य हित का प्रमाण है",
                ),
            ],
            "https://pmfby.gov.in/",
            "https://pmfby.gov.in/pdf/Oprational_Guidelines.pdf",
            [
                doc(
                    "crop-record",
                    "Crop or cultivation records",
                    "फसल या खेती के अभिलेख",
                    "Check the documents required in the official season notification.",
                    "आधिकारिक मौसम अधिसूचना में आवश्यक दस्तावेज़ देखें।",
                )
            ],
            [
                t(
                    "Find your state, crop and season on the official portal.",
                    "सरकारी पोर्टल पर अपना राज्य, फसल और मौसम देखें।",
                ),
                t(
                    "Follow the enrollment instructions and deadline for your notified area.",
                    "अपने अधिसूचित क्षेत्र के पंजीकरण निर्देश और अंतिम तिथि देखें।",
                ),
            ],
            mode="both",
        ),
        scheme(
            "bihar-post-matric-bc-ebc",
            t(
                "Bihar Post-Matric Scholarship for BC/EBC",
                "बिहार बीसी/ईबीसी पोस्ट-मैट्रिक छात्रवृत्ति",
            ),
            t("Bihar Education Department", "बिहार शिक्षा विभाग"),
            ["scholarship", "education"],
            t(
                "Education assistance for eligible backward and extremely backward class students in Bihar.",
                "बिहार में पात्र पिछड़ा और अति पिछड़ा वर्ग के विद्यार्थियों के लिए शिक्षा सहायता।",
            ),
            t(
                "Scholarship assistance as notified for the academic year.",
                "शैक्षणिक वर्ष की अधिसूचना के अनुसार छात्रवृत्ति सहायता।",
            ),
            "cash",
            [
                rule("state", "eq", "Bihar", "Bihar residence", "बिहार का निवास"),
                rule(
                    "occupation",
                    "eq",
                    "student",
                    "Currently studying",
                    "वर्तमान में अध्ययनरत",
                ),
                rule(
                    "bihar_bc_ebc",
                    "eq",
                    True,
                    "Recognized as BC or EBC in Bihar",
                    "बिहार में बीसी या ईबीसी श्रेणी में मान्यता प्राप्त",
                ),
                rule(
                    "meets_bihar_pms_rules",
                    "eq",
                    True,
                    "Meets the current course, institution and other rules",
                    "वर्तमान पाठ्यक्रम, संस्थान और अन्य नियम पूरे हैं",
                ),
            ],
            "https://pmsonline.bihar.gov.in/2026-27/pms/pms_online/Default.aspx",
            "https://pmsonline.bihar.gov.in/2026-27/pms/pms_online/Default.aspx",
            [caste, marks],
            [
                t(
                    "Check the current application cycle on the official Bihar BC/EBC portal.",
                    "बिहार के आधिकारिक बीसी/ईबीसी पोर्टल पर वर्तमान आवेदन अवधि देखें।",
                ),
                t(
                    "When the window opens, register and follow institution verification steps.",
                    "आवेदन खुलने पर पंजीकरण करें और संस्थान सत्यापन के चरण पूरे करें।",
                ),
            ],
            state="Bihar",
            start="2026-07-15",
            deadline="2026-09-30",
            status="closed",
        ),
    ]
)

schemes.extend(
    [
        scheme(
            "delhi-women-in-distress-pension",
            t(
                "Delhi Pension Scheme for Women in Distress",
                "संकटग्रस्त महिलाओं के लिए दिल्ली पेंशन योजना",
            ),
            t(
                "Department of Women and Child Development, Delhi",
                "महिला एवं बाल विकास विभाग, दिल्ली",
            ),
            ["women", "pension"],
            t(
                "Financial assistance for eligible widows and other women in distress in Delhi.",
                "दिल्ली की पात्र विधवाओं और अन्य संकटग्रस्त महिलाओं के लिए वित्तीय सहायता।",
            ),
            t(
                "Social-security pension under Delhi’s scheme rules.",
                "दिल्ली योजना के नियमों के तहत सामाजिक सुरक्षा पेंशन।",
            ),
            "pension",
            [
                rule("state", "eq", "Delhi", "Lives in Delhi", "दिल्ली में निवास"),
                rule("gender", "eq", "woman", "Applicant is a woman", "आवेदक महिला है"),
                rule(
                    "age",
                    "gte",
                    18,
                    "The applicant is at least 18",
                    "आवेदक की आयु कम से कम 18 वर्ष",
                ),
                rule(
                    "delhi_distress_pension_rules",
                    "eq",
                    True,
                    "Meets the official residence duration, personal income and other pension rules",
                    "निवास अवधि, व्यक्तिगत आय और पेंशन की अन्य सरकारी शर्तें पूरी हैं",
                ),
            ],
            "https://edistrict.delhi.gov.in/",
            "https://wcd.delhi.gov.in/wcd/delhi-pension-scheme-women-distress-widows-divorced-separated-destitute-abandoned-women",
            [
                doc(
                    "residence-proof",
                    "Delhi residence proof",
                    "दिल्ली निवास प्रमाण",
                    "Use the documents accepted by the e-District service for the required residence period.",
                    "आवश्यक निवास अवधि के लिए ई-डिस्ट्रिक्ट सेवा के स्वीकृत दस्तावेज़ देखें।",
                ),
                doc(
                    "income-declaration",
                    "Income self-declaration",
                    "आय स्वघोषणा",
                    "Use the scheme format on the Women and Child Development page.",
                    "महिला एवं बाल विकास विभाग के पृष्ठ का योजना प्रारूप इस्तेमाल करें।",
                ),
            ],
            [
                t(
                    "Review the latest scheme notification and document checklist.",
                    "नवीनतम योजना अधिसूचना और दस्तावेज़ सूची देखें।",
                ),
                t(
                    "Open Delhi e-District and use the relevant women-in-distress pension service.",
                    "दिल्ली ई-डिस्ट्रिक्ट खोलें और संकटग्रस्त महिला पेंशन सेवा चुनें।",
                ),
            ],
            state="Delhi",
        ),
        scheme(
            "rajasthan-anuprati-coaching",
            t(
                "Rajasthan Mukhyamantri Anuprati Coaching Yojana",
                "राजस्थान मुख्यमंत्री अनुप्रति कोचिंग योजना",
            ),
            t(
                "Social Justice and Empowerment Department, Rajasthan",
                "सामाजिक न्याय एवं अधिकारिता विभाग, राजस्थान",
            ),
            ["education", "employment"],
            t(
                "Competitive and entrance exam coaching for applicants who meet Rajasthan’s scheme conditions.",
                "राजस्थान योजना की शर्तें पूरी करने वाले आवेदकों के लिए प्रतियोगी एवं प्रवेश परीक्षा की कोचिंग।",
            ),
            t(
                "Coaching support under the notified exam and institution rules.",
                "अधिसूचित परीक्षा और संस्थान के नियमों के अनुसार कोचिंग सहायता।",
            ),
            "service",
            [
                rule(
                    "state",
                    "eq",
                    "Rajasthan",
                    "Rajasthan domicile",
                    "राजस्थान का अधिवास",
                ),
                rule(
                    "rajasthan_anuprati_rules",
                    "eq",
                    True,
                    "Meets the official category, income and exam-specific conditions",
                    "आधिकारिक वर्ग, आय और परीक्षा-विशिष्ट शर्तें पूरी हैं",
                ),
            ],
            "https://sso.rajasthan.gov.in/",
            "https://sje.rajasthan.gov.in/siteadmin/Uploads/202402151513010010.pdf",
            [income, marks],
            [
                t(
                    "Review the department’s applicant guide and current notice for your exam.",
                    "अपनी परीक्षा के लिए विभाग की आवेदक पुस्तिका और वर्तमान सूचना देखें।",
                ),
                t(
                    "Sign in to Rajasthan SSO and use the Anuprati application service when open.",
                    "आवेदन खुलने पर राजस्थान एसएसओ में साइन इन करके अनुप्रति आवेदन सेवा खोलें।",
                ),
            ],
            state="Rajasthan",
        ),
    ]
)

if __name__ == "__main__":
    schemes.extend(public_programs())
    schemes.extend(scholarship_schemes())
    (DATA / "schemes.json").write_text(
        json.dumps(schemes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
