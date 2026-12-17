"""Verified program summaries outside the two scholarship catalogs."""

from app.scripts.catalog_expansion import (
    CHECKED_ON,
    criterion,
    documents_for,
    source_check,
    text,
)


def program(
    slug,
    name,
    department,
    categories,
    summary,
    benefits,
    benefit_type,
    official,
    source,
    criteria,
    documents,
    steps,
    *,
    state=None,
    amount=None,
    mode="both",
    start=None,
    note=None,
):
    return {
        "id": slug,
        "name": text(*name),
        "department": text(*department),
        "categories": categories,
        "summary": text(*summary),
        "benefits": text(*benefits),
        "level": "state" if state else "central",
        "state": state,
        "benefit_type": benefit_type,
        "benefit_amount": amount,
        "official_url": official,
        "source_url": source,
        "start_date": start,
        "deadline": None,
        "last_verified": CHECKED_ON,
        "status": "verify-at-source",
        "rules": {"operator": "and", "rules": criteria},
        "documents": documents_for(documents),
        "steps": [text(*step) for step in steps],
        "application_mode": mode,
        "source_note": text(
            *(
                note
                or (
                    "The official source explains current program rules. Check the latest application window and document list with the administering office.",
                    "सरकारी स्रोत में योजना के नियम दिए गए हैं। नवीनतम आवेदन अवधि और दस्तावेज़ सूची संबंधित कार्यालय से जाँचें।",
                )
            )
        ),
    }


HOUSING = ("Ministry of Housing and Urban Affairs", "आवासन और शहरी कार्य मंत्रालय")
FINANCE = ("Department of Financial Services", "वित्तीय सेवा विभाग")
RURAL = ("Ministry of Rural Development", "ग्रामीण विकास मंत्रालय")
WOMEN = ("Ministry of Women and Child Development", "महिला और बाल विकास मंत्रालय")
UP = criterion(
    "state", "eq", "Uttar Pradesh", "Uttar Pradesh domicile", "उत्तर प्रदेश का अधिवास"
)
URBAN = criterion(
    "residence_type",
    "eq",
    "urban",
    "Resides in an eligible urban area",
    "पात्र शहरी क्षेत्र में निवास",
)
BPL = criterion(
    "bpl",
    "eq",
    True,
    "Household identified under the applicable poverty criteria",
    "लागू गरीबी मानदंड के तहत परिवार की पहचान",
)


def public_programs() -> list[dict]:
    return [
        program(
            "pmay-urban-2",
            ("PM Awas Yojana Urban 2.0", "प्रधानमंत्री आवास योजना शहरी 2.0"),
            HOUSING,
            ["housing"],
            (
                "Housing support for eligible urban households under PMAY-U 2.0.",
                "पीएमएवाई-यू 2.0 के तहत पात्र शहरी परिवारों के लिए आवास सहायता।",
            ),
            (
                "Housing support depends on the approved component, such as beneficiary-led construction, affordable housing, rental housing, or interest subsidy.",
                "लाभ स्वीकृत घटक पर निर्भर है, जैसे लाभार्थी निर्माण, किफायती आवास, किराये का आवास या ब्याज सब्सिडी।",
            ),
            "subsidy",
            "https://pmay-urban.gov.in/",
            "https://pmay-urban.gov.in/pmay-u-2.0-guidelines",
            [
                URBAN,
                source_check(
                    "pmay-urban-2",
                    "Household meets the component income rules, has no pucca house anywhere in India, and passes prior benefit checks.",
                    "परिवार घटक के आय नियम पूरे करता हो, भारत में कहीं पक्का मकान न हो और पूर्व लाभ जाँच पूरी हो।",
                ),
            ],
            "income,domicile",
            [
                (
                    "Read the PMAY-U 2.0 guidelines for the relevant component.",
                    "संबंधित घटक के लिए पीएमएवाई-यू 2.0 के निर्देश पढ़ें।",
                ),
                (
                    "Use the official portal or check submission with your participating urban local body.",
                    "आधिकारिक पोर्टल या स्थानीय शहरी निकाय से आवेदन प्रक्रिया जाँचें।",
                ),
            ],
        ),
        program(
            "pm-svanidhi",
            ("PM SVANidhi Street Vendor Credit", "पीएम स्वनिधि पथ विक्रेता ऋण"),
            HOUSING,
            ["business", "employment"],
            (
                "Working-capital credit for eligible street vendors.",
                "पात्र पथ विक्रेताओं के लिए कार्यशील पूँजी ऋण।",
            ),
            (
                "Working-capital loans are provided in stages subject to the official eligibility and repayment conditions.",
                "सरकारी पात्रता और चुकौती की शर्तों के अनुसार चरणों में कार्यशील पूँजी ऋण मिलता है।",
            ),
            "loan",
            "https://pmsvanidhi.mohua.gov.in/",
            "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/may/doc2026530879701.pdf",
            [
                source_check(
                    "pm-svanidhi",
                    "Street vendor with the valid vending certificate or letter of recommendation accepted in the current scheme.",
                    "योजना में मान्य विक्रय प्रमाणपत्र या अनुशंसा पत्र वाला पथ विक्रेता।",
                )
            ],
            "service",
            [
                (
                    "Check whether your municipality has issued or can help verify your vending certificate or recommendation letter.",
                    "नगरपालिका से विक्रय प्रमाणपत्र या अनुशंसा पत्र की स्थिति और सत्यापन जाँचें।",
                ),
                (
                    "Check the current loan application on the official portal or with your urban local body.",
                    "वर्तमान ऋण आवेदन सरकारी पोर्टल या शहरी स्थानीय निकाय से देखें।",
                ),
            ],
        ),
        program(
            "pm-mudra",
            ("Pradhan Mantri MUDRA Yojana", "प्रधानमंत्री मुद्रा योजना"),
            FINANCE,
            ["business", "employment"],
            (
                "Institutional credit for eligible microenterprises.",
                "पात्र सूक्ष्म उद्यमों के लिए संस्थागत ऋण।",
            ),
            (
                "Collateral-free loans under Shishu, Kishore, Tarun, and Tarun Plus. Tarun Plus requires successful repayment of a previous Tarun loan.",
                "शिशु, किशोर, तरुण और तरुण प्लस के तहत बिना जमानत ऋण। तरुण प्लस के लिए पिछले तरुण ऋण की सफल चुकौती आवश्यक है।",
            ),
            "loan",
            "https://financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy",
            "https://financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy",
            [
                source_check(
                    "pm-mudra",
                    "The requested loan supports a covered non-farm microenterprise or allied activity and meets the lender’s category requirements.",
                    "ऋण पात्र गैर-कृषि सूक्ष्म उद्यम या संबद्ध गतिविधि के लिए है और ऋणदाता की श्रेणी शर्तें पूरी करता है।",
                )
            ],
            "service",
            [
                (
                    "Use the department’s scheme description to identify the lending category.",
                    "ऋण श्रेणी चुनने के लिए विभाग का योजना विवरण देखें।",
                ),
                (
                    "Ask a participating lending institution for its current eligibility and required proposal or business documents.",
                    "भाग लेने वाले ऋणदाता से वर्तमान पात्रता, प्रस्ताव और व्यवसाय के लिए आवश्यक कागज़ पूछें।",
                ),
            ],
        ),
        program(
            "pmsby",
            ("Pradhan Mantri Suraksha Bima Yojana", "प्रधानमंत्री सुरक्षा बीमा योजना"),
            FINANCE,
            ["health", "disability"],
            (
                "Renewable personal accident insurance through participating banks or post offices.",
                "सहभागी बैंक या डाकघर के माध्यम से नवीकरण योग्य व्यक्तिगत दुर्घटना बीमा।",
            ),
            (
                "The official FAQ lists ₹2 lakh for covered accidental death or specified total disability and ₹1 lakh for specified partial disability.",
                "सरकारी प्रश्नोत्तर में कवर की गई दुर्घटना में मृत्यु या निर्दिष्ट पूर्ण दिव्यांगता पर ₹2 लाख और निर्दिष्ट आंशिक दिव्यांगता पर ₹1 लाख बताया गया है।",
            ),
            "insurance",
            "https://jansuraksha.gov.in/",
            "https://jansuraksha.gov.in/Files/PMSBY/English/FAQ.pdf",
            [
                criterion(
                    "age", "between", [18, 70], "Age 18 to 70", "उम्र 18 से 70 वर्ष"
                ),
                source_check(
                    "pmsby",
                    "Holds an account at a participating bank or post office and meets the one-account and consent rules.",
                    "सहभागी बैंक या डाकघर में खाता है और एक खाता व सहमति नियम पूरे हैं।",
                ),
            ],
            "service",
            [
                (
                    "Review the official premium and benefits in the FAQ.",
                    "सरकारी प्रश्नोत्तर में प्रीमियम और लाभ देखें।",
                ),
                (
                    "Ask your participating bank or post office how to enroll and authorize the premium deduction.",
                    "भाग लेने वाले बैंक या डाकघर से नामांकन और प्रीमियम कटौती की जानकारी लें।",
                ),
            ],
            amount=200000,
        ),
        program(
            "vb-g-ram-g",
            (
                "Viksit Bharat–G RAM G Rural Employment",
                "विकसित भारत–जी राम जी ग्रामीण रोज़गार",
            ),
            RURAL,
            ["employment"],
            (
                "The rural household employment guarantee under the Viksit Bharat–G RAM G Act.",
                "विकसित भारत–जी राम जी अधिनियम के तहत ग्रामीण परिवार रोज़गार गारंटी।",
            ),
            (
                "Statutory guarantee of 125 days of unskilled wage employment per eligible rural household in a financial year under the published framework.",
                "प्रकाशित रूपरेखा के तहत पात्र ग्रामीण परिवार को वित्तीय वर्ष में 125 दिन अकुशल मज़दूरी रोज़गार की वैधानिक गारंटी।",
            ),
            "service",
            "https://www.pib.gov.in/FaqDetails.aspx?ModuleId=4&NoteId=158511&lang=1&reg=3",
            "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2259703&lang=1&reg=3",
            [
                criterion(
                    "residence_type", "eq", "rural", "Rural household", "ग्रामीण परिवार"
                ),
                criterion(
                    "age", "gte", 18, "Adult household member", "परिवार का वयस्क सदस्य"
                ),
                source_check(
                    "vb-g-ram-g",
                    "Prepared to undertake unskilled manual work and satisfies the current local registration conditions.",
                    "अकुशल शारीरिक काम के लिए तैयार और वर्तमान स्थानीय पंजीकरण शर्तें पूरी हैं।",
                ),
            ],
            "domicile",
            [
                (
                    "Check the government FAQ for registration and work-demand channels.",
                    "पंजीकरण और काम माँगने के माध्यम सरकारी प्रश्नोत्तर में देखें।",
                ),
                (
                    "Ask your Gram Panchayat to verify the current registration or job-card process and how to request work.",
                    "वर्तमान पंजीकरण, जॉब कार्ड और काम माँगने की प्रक्रिया ग्राम पंचायत से जाँचें।",
                ),
            ],
            start="2026-07-01",
        ),
        program(
            "pmmvy",
            ("Pradhan Mantri Matru Vandana Yojana", "प्रधानमंत्री मातृ वंदना योजना"),
            WOMEN,
            ["women", "health"],
            (
                "Maternity benefit for eligible mothers at specified pregnancy and child-health milestones.",
                "निर्धारित गर्भावस्था और बाल स्वास्थ्य चरणों पर पात्र माताओं के लिए मातृत्व सहायता।",
            ),
            (
                "₹5,000 in installments for the first living child. ₹6,000 is available for the second child when the child is a girl, subject to scheme requirements.",
                "पहले जीवित बच्चे के लिए किस्तों में ₹5,000। दूसरी संतान बालिका होने पर योजना की शर्तों के अनुसार ₹6,000।",
            ),
            "cash",
            "https://pmmvy.wcd.gov.in/",
            "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2345613&lang=1&reg=3",
            [
                source_check(
                    "pmmvy",
                    "Meets current maternity eligibility, child-order, enrollment and health milestone rules for PMMVY.",
                    "पीएमएमवीवाई के वर्तमान मातृत्व, संतान क्रम, नामांकन और स्वास्थ्य चरण के नियम पूरे हैं।",
                )
            ],
            "service",
            [
                (
                    "Check the PMMVY eligibility and health milestone rules.",
                    "पीएमएमवीवाई की पात्रता और स्वास्थ्य चरण की शर्तें देखें।",
                ),
                (
                    "Use the official portal or ask the Anganwadi worker how to register with the prescribed maternal and child health records.",
                    "सरकारी पोर्टल या आंगनवाड़ी कार्यकर्ता से मातृ और बाल स्वास्थ्य अभिलेख के साथ पंजीकरण की प्रक्रिया पूछें।",
                ),
            ],
        ),
        program(
            "up-post-matric",
            (
                "Uttar Pradesh Post-Matric Scholarship and Fee Reimbursement",
                "उत्तर प्रदेश मैट्रिकोत्तर छात्रवृत्ति और शुल्क प्रतिपूर्ति",
            ),
            (
                "Uttar Pradesh Social Welfare and Participating Welfare Departments",
                "उत्तर प्रदेश समाज कल्याण और सहभागी कल्याण विभाग",
            ),
            ["scholarship", "education"],
            (
                "State scholarship and fee reimbursement for eligible post-matric students, including eligible higher education programs.",
                "पात्र मैट्रिकोत्तर विद्यार्थियों और पात्र उच्च शिक्षा पाठ्यक्रमों के लिए राज्य छात्रवृत्ति और शुल्क प्रतिपूर्ति।",
            ),
            (
                "Scholarship and admissible fee reimbursement as published for the applicant’s category, course, and session.",
                "आवेदक की श्रेणी, पाठ्यक्रम और सत्र के लिए प्रकाशित छात्रवृत्ति और पात्र शुल्क प्रतिपूर्ति।",
            ),
            "cash",
            "https://scholarship.up.gov.in/",
            "https://cdnbbsr.s3waas.gov.in/s3296472c9542ad4d4788d543508116cbc/uploads/2026/10/2026102837.pdf",
            [
                UP,
                criterion(
                    "occupation", "eq", "student", "Current student", "वर्तमान विद्यार्थी"
                ),
                source_check(
                    "up-post-matric",
                    "Meets the current category, income, course, institution and admission rules for Dashmottar or post-matric support.",
                    "दशमोत्तर या मैट्रिकोत्तर सहायता के वर्तमान वर्ग, आय, पाठ्यक्रम, संस्थान और प्रवेश नियम पूरे हैं।",
                ),
            ],
            "income,domicile,admission,marks",
            [
                (
                    "Confirm the current scheme, applicant group and year on the UP Scholarship Portal.",
                    "यूपी छात्रवृत्ति पोर्टल पर वर्तमान योजना, आवेदक श्रेणी और वर्ष की पुष्टि करें।",
                ),
                (
                    "Complete the required registration and submit the application for institution and district verification through the official portal.",
                    "आवश्यक पंजीकरण पूरा करें और सरकारी पोर्टल से संस्थान व जिला सत्यापन के लिए आवेदन जमा करें।",
                ),
            ],
            state="Uttar Pradesh",
            mode="online",
            start="2026-07-22",
        ),
        program(
            "up-kanya-sumangala",
            ("Mukhyamantri Kanya Sumangala Yojana", "मुख्यमंत्री कन्या सुमंगला योजना"),
            ("Uttar Pradesh Women Welfare Department", "उत्तर प्रदेश महिला कल्याण विभाग"),
            ["women", "education"],
            (
                "Stage-based assistance for eligible girls in Uttar Pradesh.",
                "उत्तर प्रदेश की पात्र बालिकाओं के लिए चरणबद्ध सहायता।",
            ),
            (
                "Stage-specific assistance up to a combined ₹25,000 across the notified stages when each stage is approved.",
                "अधिसूचित चरणों में प्रत्येक पात्र चरण स्वीकृत होने पर कुल ₹25,000 तक चरणबद्ध सहायता।",
            ),
            "cash",
            "https://mksy.up.gov.in/women_welfare/",
            "https://mksy.up.gov.in/women_welfare/pdf/MKSY-Presentation.pdf",
            [
                UP,
                criterion(
                    "gender", "eq", "woman", "Beneficiary is a girl", "लाभार्थी बालिका है"
                ),
                criterion(
                    "income_annual",
                    "lte",
                    300000,
                    "Annual family income up to ₹3 lakh",
                    "पारिवारिक वार्षिक आय ₹3 लाख तक",
                ),
                source_check(
                    "up-kanya-sumangala",
                    "Meets the current beneficiary stage and household child-count rules, including published exceptions.",
                    "वर्तमान लाभार्थी चरण और परिवार में बच्चों की संख्या के नियम, प्रकाशित अपवाद सहित, पूरे हैं।",
                ),
            ],
            "domicile,income,service",
            [
                (
                    "Identify the beneficiary’s current stage and consult its official checklist.",
                    "लाभार्थी का वर्तमान चरण पहचानें और उसकी सरकारी सूची देखें।",
                ),
                (
                    "Apply for that stage through the official Kanya Sumangala portal.",
                    "उस चरण के लिए सरकारी कन्या सुमंगला पोर्टल से आवेदन करें।",
                ),
            ],
            state="Uttar Pradesh",
            mode="online",
            amount=25000,
        ),
        program(
            "pm-divyangjan-pension",
            ("PM Divyangjan Pension Yojana", "प्रधानमंत्री दिव्यांगजन पेंशन योजना"),
            RURAL,
            ["pension", "disability"],
            (
                "Disability pension under the revised central social assistance program.",
                "संशोधित केंद्रीय सामाजिक सहायता कार्यक्रम के तहत दिव्यांगता पेंशन।",
            ),
            (
                "The central Cabinet announcement lists ₹375 per month below age 80 and ₹625 per month from age 80. Verify current local implementation and supplements.",
                "केंद्रीय मंत्रिमंडल की घोषणा में 80 वर्ष से कम के लिए ₹375 और 80 वर्ष से ₹625 मासिक है। स्थानीय कार्यान्वयन और अतिरिक्त सहायता जाँचें।",
            ),
            "pension",
            "https://nsap.nic.in/",
            "https://www.pib.gov.in/PressNoteDetails.aspx?ModuleId=3&NoteId=160529&id=160529&lang=1&reg=3",
            [
                BPL,
                criterion(
                    "disability",
                    "eq",
                    True,
                    "Applicant has a disability",
                    "आवेदक को दिव्यांगता है",
                ),
                source_check(
                    "pm-divyangjan-pension",
                    "Has the 40% benchmark disability certification under the revised scheme and meets locally applicable operational rules.",
                    "संशोधित योजना के तहत 40% बेंचमार्क दिव्यांगता प्रमाण तथा स्थानीय कार्यान्वयन नियम पूरे हैं।",
                ),
            ],
            "disability,domicile",
            [
                (
                    "Review the revised central announcement and confirm current state implementation with the local welfare office.",
                    "संशोधित केंद्रीय घोषणा पढ़ें और स्थानीय कल्याण कार्यालय से राज्य का वर्तमान कार्यान्वयन जाँचें।",
                ),
                (
                    "Submit the prescribed disability and household eligibility proof through the state process.",
                    "निर्धारित दिव्यांगता और पारिवारिक पात्रता प्रमाण राज्य की प्रक्रिया से जमा करें।",
                ),
            ],
        ),
    ]
