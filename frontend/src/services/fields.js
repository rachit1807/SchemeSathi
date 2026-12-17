const yesNo = [
  [true, 'Yes', 'हाँ'],
  [false, 'No', 'नहीं'],
]
const number = (min, max, step = 1) => ({ type: 'number', min, max, step })
const text = (maxLength) => ({ type: 'text', maxLength })
export const fields = [
  ['age', 'Your age', 'आपकी उम्र', number(0, 125)],
  ['state', 'State or union territory', 'राज्य या केंद्र शासित प्रदेश', 'states'],
  ['district', 'District', 'ज़िला', text(70)],
  [
    'occupation',
    'Work or studies',
    'काम या पढ़ाई',
    [
      ['student', 'Student', 'विद्यार्थी'],
      ['farmer', 'Farmer', 'किसान'],
      ['worker', 'Worker', 'कामगार'],
      ['self-employed', 'Self-employed', 'स्वरोज़गार'],
      ['entrepreneur', 'Entrepreneur', 'उद्यमी'],
      ['unemployed', 'Looking for work', 'काम की तलाश'],
      ['homemaker', 'Homemaker', 'गृहस्थ'],
      ['senior citizen', 'Senior citizen', 'वरिष्ठ नागरिक'],
    ],
  ],
  [
    'gender',
    'Gender',
    'लिंग',
    [
      ['woman', 'Woman', 'महिला'],
      ['man', 'Man', 'पुरुष'],
      ['nonbinary', 'Nonbinary', 'नॉन-बाइनरी'],
      ['other', 'Other', 'अन्य'],
    ],
  ],
  [
    'category',
    'Social category',
    'सामाजिक श्रेणी',
    [
      ['General', 'General', 'सामान्य'],
      ['OBC', 'OBC', 'ओबीसी'],
      ['SC', 'SC', 'एससी'],
      ['ST', 'ST', 'एसटी'],
      ['EWS', 'EWS', 'ईडब्ल्यूएस'],
    ],
  ],
  ['income_annual', 'Annual family income (₹)', 'वार्षिक पारिवारिक आय (₹)', number(0, 100000000)],
  ['minority', 'Notified minority community', 'अधिसूचित अल्पसंख्यक समुदाय', yesNo],
  [
    'education_level',
    'Education level',
    'शिक्षा का स्तर',
    [
      ['pre-matric', 'Before Class 10', 'कक्षा 10 से पहले'],
      ['secondary', 'Secondary school', 'माध्यमिक विद्यालय'],
      ['undergraduate', 'Undergraduate', 'स्नातक'],
      ['postgraduate', 'Postgraduate', 'स्नातकोत्तर'],
    ],
  ],
  ['course', 'Course', 'पाठ्यक्रम', text(60)],
  ['course_year', 'Course year', 'पाठ्यक्रम वर्ष', number(1, 10)],
  ['percentage', 'Last exam percentage', 'पिछली परीक्षा का प्रतिशत', number(0, 100, 0.01)],
  ['board_percentile', 'Class XII board percentile', 'कक्षा 12 बोर्ड पर्सेंटाइल', number(0, 100, 0.01)],
  ['disability', 'Disability', 'दिव्यांगता', yesNo],
  ['bpl', 'Below poverty line classification', 'गरीबी रेखा से नीचे की श्रेणी', yesNo],
  [
    'residence_type',
    'Residence type',
    'निवास का प्रकार',
    [
      ['rural', 'Rural', 'ग्रामीण'],
      ['urban', 'Urban', 'शहरी'],
    ],
  ],
  [
    'marital_status',
    'Marital status',
    'वैवाहिक स्थिति',
    [
      ['single', 'Single', 'अविवाहित'],
      ['married', 'Married', 'विवाहित'],
      ['widowed', 'Widowed', 'विधवा / विधुर'],
      ['divorced', 'Divorced', 'तलाकशुदा'],
    ],
  ],
  ['children', 'Number of children', 'बच्चों की संख्या', number(0, 30)],
  ['land_acres', 'Land holding (acres)', 'भूमि (एकड़)', number(0, 100000, 0.01)],
  [
    'boarding',
    'Student housing',
    'विद्यार्थी आवास',
    [
      ['hostel', 'Hostel', 'छात्रावास'],
      ['day scholar', 'Day scholar', 'दिन का विद्यार्थी'],
    ],
  ],
  [
    'delhi_distress_pension_rules',
    'Meets Delhi’s residence duration, personal income and other pension conditions',
    'दिल्ली की निवास अवधि, व्यक्तिगत आय और पेंशन की बाकी शर्तें पूरी हैं',
    yesNo,
  ],
  [
    'rajasthan_anuprati_rules',
    'Meets official Anuprati category, income and exam conditions',
    'अनुप्रति की आधिकारिक वर्ग, आय और परीक्षा शर्तें पूरी हैं',
    yesNo,
  ],
  ['indian_citizen', 'Indian citizen', 'भारतीय नागरिक', yesNo],
  ['owns_farmland', 'Family owns cultivable land', 'परिवार के पास खेती योग्य भूमि है', yesNo],
  [
    'eligible_pmkisan_household',
    'Meets official PM-KISAN exclusions',
    'पीएम-किसान के अपवर्जन नियमों के अनुसार पात्र',
    yesNo,
  ],
  ['household_has_lpg', 'Household has an LPG connection', 'घर में एलपीजी कनेक्शन है', yesNo],
  [
    'eligible_lpg_household',
    'Meets the Ujjwala deprivation criteria',
    'उज्ज्वला की वंचना शर्तें पूरी हैं',
    yesNo,
  ],
  ['income_taxpayer', 'Income-tax payer', 'आयकरदाता', yesNo],
  ['has_savings_account', 'Has a savings account', 'बचत खाता है', yesNo],
  [
    'notified_artisan',
    'Works in a PM Vishwakarma notified trade',
    'पीएम विश्वकर्मा के अधिसूचित व्यवसाय में कार्यरत',
    yesNo,
  ],
  [
    'meets_artisan_program_rules',
    'Meets other PM Vishwakarma rules',
    'पीएम विश्वकर्मा की बाकी शर्तें पूरी हैं',
    yesNo,
  ],
  ['regular_course', 'Enrolled in a regular course', 'नियमित पाठ्यक्रम में नामांकित', yesNo],
  [
    'has_other_scholarship',
    'Receives another scholarship or fee reimbursement',
    'दूसरी छात्रवृत्ति या शुल्क प्रतिपूर्ति मिलती है',
    yesNo,
  ],
  [
    'meets_csss_application_rules',
    'Meets other PM-USP application rules',
    'पीएम-यूएसपी की बाकी शर्तें पूरी हैं',
    yesNo,
  ],
  [
    'maharashtra_sc_pms_eligible',
    'Meets the official Maharashtra SC scholarship conditions',
    'महाराष्ट्र एससी छात्रवृत्ति की आधिकारिक शर्तें पूरी हैं',
    yesNo,
  ],
  [
    'pmfby_notified_crop',
    'Cultivates a notified PMFBY crop in the notified area',
    'अधिसूचित क्षेत्र में पीएमएफबीवाई की अधिसूचित फसल उगाते हैं',
    yesNo,
  ],
  [
    'pmfby_insurable_interest',
    'Can show insurable interest for this crop',
    'इस फसल में बीमायोग्य हित का प्रमाण है',
    yesNo,
  ],
  [
    'bihar_bc_ebc',
    'Recognized as BC or EBC in Bihar',
    'बिहार में बीसी या ईबीसी के रूप में मान्यता प्राप्त',
    yesNo,
  ],
  [
    'meets_bihar_pms_rules',
    'Meets other Bihar post-matric scholarship rules',
    'बिहार पोस्ट-मैट्रिक छात्रवृत्ति की बाकी शर्तें पूरी हैं',
    yesNo,
  ],
]
export const fieldMap = Object.fromEntries(fields.map((row) => [row[0], row]))
export function sensitiveInput(value) {
  const clean = String(value)
    .normalize('NFKC')
    .replace(/[०-९]/g, (digit) => String(digit.charCodeAt(0) - 0x0966))
  return /\b[a-z]{5}\s*\d{4}\s*[a-z]\b|(?:\d[ .-]?){8,}\d|(?:aadha?a?r|pan|otp|passport|voter\s*id|account\s*(?:number|no\.?)|आधार|ओटीपी|खाता\s*(?:संख्या|नंबर))\s*(?:number|is|है|[:#=-])*\s*[a-z0-9-]*\d/i.test(
    clean,
  )
}
