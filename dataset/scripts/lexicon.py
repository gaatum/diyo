"""Name and place lexicon for the synthetic dataset.

Every entry gives one name element in four scripts:
  (latin variants, devanagari variants, tamil, telugu)
The first latin and first devanagari item are the canonical form.
Other items are spellings that really occur for that name
(romanisation habits, clerk spellings, regional pronunciation).

Names are common name ELEMENTS only. People in the dataset are random
combinations of these elements, with random ages and places, so no row
describes a real person.
"""

# ---------- Nepal: given names ----------
NP_GIVEN_M = [
    (["Ram", "Raam"], ["राम"], "ராம்", "రామ్"),
    (["Hari"], ["हरि", "हरी"], "ஹரி", "హరి"),
    (["Krishna", "Krisna", "Kishna"], ["कृष्ण", "क्रिष्ण", "कृष्णा"], "கிருஷ்ணா", "కృష్ణ"),
    (["Bishnu", "Vishnu", "Bisnu"], ["विष्णु", "बिष्णु", "विस्नु"], "விஷ்ணு", "విష్ణు"),
    (["Pemba", "Pempa"], ["पेम्बा", "पेम्वा"], "பெம்பா", "పెంబా"),
    (["Dorje", "Dorjee", "Dorji"], ["दोर्जे", "दोर्जी"], "டோர்ஜே", "దోర్జే"),
    (["Tashi", "Tasi"], ["ताशी", "तासी"], "தாஷி", "తాషి"),
    (["Nima", "Neema"], ["निमा", "नीमा"], "நிமா", "నిమా"),
    (["Mingmar", "Mingma"], ["मिङमार", "मिङ्मार", "मिंगमार"], "மிங்மார்", "మింగ్మార్"),
    (["Chhiring", "Chhring", "Tsering", "Chiring"], ["छिरिङ", "छिरिंग", "छिरीङ"], "சிரிங்", "ఛిరింగ్"),
    (["Sonam"], ["सोनाम", "सोनम"], "சோனம்", "సోనమ్"),
    (["Karma"], ["कर्मा"], "கர்மா", "కర్మా"),
    (["Pasang", "Pasaang"], ["पासाङ", "पासाङ्ग", "पासांग"], "பாசாங்", "పాసాంగ్"),
    (["Bikash", "Bikas", "Vikash"], ["विकास", "बिकास"], "விகாஸ்", "వికాస్"),
    (["Suman"], ["सुमन"], "சுமன்", "సుమన్"),
    (["Dipak", "Deepak"], ["दीपक", "दिपक"], "தீபக்", "దీపక్"),
    (["Santosh", "Santos"], ["सन्तोष", "संतोष", "सन्तोस"], "சந்தோஷ்", "సంతోష్"),
    (["Prakash", "Parkash"], ["प्रकाश", "प्रकास"], "பிரகாஷ்", "ప్రకాష్"),
    (["Bal Bahadur", "Balbahadur", "Bal Bdr"], ["बलबहादुर", "बल बहादुर", "बल ब."], "பல் பகதூர்", "బల్ బహదూర్"),
    (["Man Bahadur", "Manbahadur", "Man Bdr"], ["मानबहादुर", "मान बहादुर", "मान ब."], "மான் பகதூர்", "మాన్ బహదూర్"),
    (["Dil Kumar", "Dilkumar"], ["दिलकुमार", "दिल कुमार"], "தில் குமார்", "దిల్ కుమార్"),
    (["Ganesh", "Ganes"], ["गणेश", "गनेश"], "கணேஷ்", "గణేష్"),
    (["Nabin", "Navin", "Naveen"], ["नवीन", "नबिन", "नविन"], "நவீன்", "నవీన్"),
    (["Saroj"], ["सरोज"], "சரோஜ்", "సరోజ్"),
]
NP_GIVEN_F = [
    (["Sita", "Seeta"], ["सीता", "सिता"], "சீதா", "సీత"),
    (["Gita", "Geeta"], ["गीता", "गिता"], "கீதா", "గీత"),
    (["Laxmi", "Lakshmi", "Laksmi"], ["लक्ष्मी", "लक्ष्मि", "लछमी"], "லட்சுமி", "లక్ష్మి"),
    (["Maya"], ["माया"], "மாயா", "మాయ"),
    (["Dolma", "Dolama"], ["डोल्मा", "डोल्मो"], "டோல்மா", "డోల్మా"),
    (["Lhamu", "Lamu"], ["ल्हामु", "ल्हामू", "लामु"], "லாமு", "ల్హాము"),
    (["Pema", "Pemma"], ["पेमा", "पेम्मा"], "பேமா", "పేమా"),
    (["Sunita", "Suneeta"], ["सुनिता", "सुनीता"], "சுனிதா", "సునీత"),
    (["Sabitri", "Savitri", "Sabitra"], ["सावित्री", "साबित्री", "सावित्रि"], "சாவித்ரி", "సావిత్రి"),
    (["Kamala", "Kamla"], ["कमला"], "கமலா", "కమల"),
    (["Bimala", "Vimala"], ["विमला", "बिमला"], "விமலா", "విమల"),
    (["Anita", "Aneeta"], ["अनिता", "अनीता"], "அனிதா", "అనిత"),
    (["Sarita"], ["सरिता"], "சரிதா", "సరిత"),
    (["Mina", "Meena"], ["मीना", "मिना"], "மீனா", "మీనా"),
    (["Sangita", "Sangeeta"], ["सङ्गीता", "संगीता", "सँगीता"], "சங்கீதா", "సంగీత"),
    (["Kalpana"], ["कल्पना"], "கல்பனா", "కల్పన"),
    (["Rekha"], ["रेखा"], "ரேகா", "రేఖ"),
    (["Phurba", "Phurwa"], ["फुर्बा", "फुर्वा"], "புர்பா", "ఫుర్బా"),
]
NP_SURNAME = [
    # (latin, deva, tamil, telugu), weight, home districts it is common in
    ((["Tamang"], ["तामाङ", "तामाङ्ग", "तामांग"], "தமாங்", "తమాంగ్"), 9, ["Rasuwa", "Nuwakot", "Dhading", "Sindhupalchok", "Makwanpur"]),
    ((["Ghale", "Gale"], ["घले", "घाले"], "கலே", "ఘలే"), 3, ["Rasuwa", "Gorkha"]),
    ((["Gurung"], ["गुरुङ", "गुरुङ्ग", "गुरूङ"], "குருங்", "గురుంగ్"), 4, ["Rasuwa", "Gorkha", "Kaski"]),
    ((["Lama"], ["लामा"], "லாமா", "లామా"), 5, ["Rasuwa", "Nuwakot", "Sindhupalchok"]),
    ((["Shrestha", "Shresta", "Srestha"], ["श्रेष्ठ", "स्रेष्ठ", "श्रेस्ठ"], "ஷ்ரேஷ்டா", "శ్రేష్ఠ"), 4, ["Rasuwa", "Nuwakot", "Kathmandu", "Kavre"]),
    ((["Sherpa"], ["शेर्पा", "सेर्पा"], "ஷெர்பா", "షెర్పా"), 2, ["Rasuwa", "Solukhumbu"]),
    ((["Bhujel", "Bujel"], ["भुजेल"], "புஜேல்", "భుజేల్"), 1, ["Nuwakot", "Dhading"]),
    ((["Poudel", "Paudel", "Poudyal", "Paudyal"], ["पौडेल", "पौड्याल"], "பௌடேல்", "పౌడేల్"), 3, ["Nuwakot", "Dhading", "Gorkha", "Chitwan"]),
    ((["Adhikari", "Adhikary"], ["अधिकारी"], "அதிகாரி", "అధికారి"), 3, ["Nuwakot", "Dhading", "Kavre"]),
    ((["Thapa"], ["थापा"], "தாபா", "థాపా"), 3, ["Dang", "Rolpa", "Gorkha"]),
    ((["Magar"], ["मगर"], "மகர்", "మగర్"), 3, ["Rolpa", "Dang", "Nuwakot"]),
    ((["Bhandari", "Bhandary"], ["भण्डारी", "भंडारी"], "பண்டாரி", "భండారి"), 2, ["Nuwakot", "Kavre"]),
    ((["Neupane", "Nyaupane", "Neupaney"], ["न्यौपाने", "नेउपाने", "न्यौपने"], "நியௌபானே", "న్యౌపానే"), 2, ["Nuwakot", "Dhading"]),
    ((["Chaudhary", "Chaudhari", "Choudhary"], ["चौधरी"], "சௌத்ரி", "చౌదరి"), 3, ["Sarlahi", "Dang", "Siraha"]),
    ((["Yadav", "Yadab"], ["यादव", "यादब"], "யாதவ்", "యాదవ్"), 3, ["Sarlahi", "Siraha"]),
    ((["KC", "K.C.", "Khatri Chhetri"], ["केसी", "के.सी.", "खत्री क्षेत्री"], "கே.சி.", "కే.సీ."), 2, ["Dang", "Kavre", "Dhading"]),
    ((["Rai"], ["राई"], "ராய்", "రాయ్"), 2, ["Jhapa", "Okhaldhunga"]),
    ((["Limbu"], ["लिम्बु", "लिम्बू"], "லிம்பு", "లింబు"), 1, ["Jhapa"]),
    ((["Pariyar", "Pariar"], ["परियार"], "பரியார்", "పరియార్"), 2, ["Nuwakot", "Gorkha"]),
    ((["BK", "B.K.", "Bishwakarma", "Biswokarma"], ["वि.क.", "बि.क.", "विश्वकर्मा", "बिश्वकर्मा"], "விஸ்வகர்மா", "విశ్వకర్మ"), 2, ["Dhading", "Dang", "Rolpa"]),
    ((["Karki"], ["कार्की"], "கார்கி", "కార్కీ"), 2, ["Kavre", "Okhaldhunga"]),
    ((["Basnet", "Basnyat"], ["बस्नेत", "बस्न्यात"], "பஸ்னேத்", "బస్నేత్"), 1, ["Kathmandu", "Kavre"]),
    ((["Maharjan"], ["महर्जन"], "மகர்ஜன்", "మహర్జన్"), 1, ["Kathmandu"]),
]

# ---------- Tamil Nadu ----------
# Tamil convention: father's initial + given name ("K. Selvam").
TA_GIVEN_M = [
    (["Murugan", "Murugam"], ["मुरुगन", "मुरुगन्"], "முருகன்", "మురుగన్"),
    (["Senthil", "Sendhil", "Senthill"], ["सेन्थिल", "सेंथिल", "सेन्तिल"], "செந்தில்", "సెంథిల్"),
    (["Karthik", "Karthick", "Kartik"], ["कार्तिक", "कार्थिक"], "கார்த்திக்", "కార్తీక్"),
    (["Saravanan", "Sarvanan", "Saravanam"], ["सरवणन", "सरवनन", "सरभनन"], "சரவணன்", "శరవణన్"),
    (["Rajendran", "Rajendren"], ["राजेन्द्रन", "राजेंद्रन"], "ராஜேந்திரன்", "రాజేంద్రన్"),
    (["Balasubramanian", "Balasubramaniam", "Bala Subramanian"], ["बालसुब्रमणियन", "बाला सुब्रमनियम"], "பாலசுப்பிரமணியன்", "బాలసుబ్రమణియన్"),
    (["Ganesan", "Ganeshan"], ["गणेशन", "गनेसन"], "கணேசன்", "గణేశన్"),
    (["Selvam", "Selvem", "Selvan"], ["सेल्वम", "सेल्भम", "सेल्वन"], "செல்வம்", "సెల్వం"),
    (["Arumugam", "Arumugham", "Aarumugam"], ["आरुमुगम", "अरुमुगम"], "ஆறுமுகம்", "ఆరుముగం"),
    (["Kumar"], ["कुमार"], "குமார்", "కుమార్"),
    (["Palanisamy", "Palaniswamy", "Palanisami"], ["पलनीसामी", "पलनिस्वामी"], "பழனிசாமி", "పళనిస్వామి"),
]
TA_GIVEN_F = [
    (["Lakshmi", "Latchumi", "Laxmi"], ["लक्ष्मी", "लछमी"], "லட்சுமி", "లక్ష్మి"),
    (["Meenakshi", "Minakshi", "Meenatchi"], ["मीनाक्षी", "मीनाक्षि", "मिनाक्सी"], "மீனாட்சி", "మీనాక్షి"),
    (["Kavitha", "Kavita"], ["कविता", "कवीता", "कभिता"], "கவிதா", "కవిత"),
    (["Revathi", "Revathy"], ["रेवती", "रेवथी", "रेभती"], "ரேவதி", "రేవతి"),
    (["Selvi"], ["सेल्वी", "सेल्भी"], "செல்வி", "సెల్వి"),
    (["Vasantha", "Vasanta"], ["वसन्ता", "वसंथा", "बसन्ता"], "வசந்தா", "వసంత"),
    (["Malathi", "Malati"], ["मालती", "मालथी"], "மாலதி", "మాలతి"),
    (["Priya", "Preeya"], ["प्रिया"], "பிரியா", "ప్రియ"),
]
TA_INITIAL = [
    ("K.", "के.", "க.", "కె."), ("R.", "आर.", "ர.", "ఆర్."), ("S.", "एस.", "ச.", "ఎస్."),
    ("M.", "एम.", "ம.", "ఎం."), ("P.", "पी.", "ப.", "పి."), ("A.", "ए.", "அ.", "ఎ."),
    ("V.", "वी.", "வ.", "వి."),
]

# ---------- Andhra Pradesh / Telangana ----------
# Telugu convention: family name first ("Vemula Srinivas").
TE_GIVEN_M = [
    (["Venkatesh", "Venkatesha", "Venkatesh"], ["वेंकटेश", "वेङ्कटेश", "भेंकटेस"], "வெங்கடேஷ்", "వెంకటేష్"),
    (["Srinivas", "Srinivasa", "Sreenivas", "Shrinivas"], ["श्रीनिवास", "स्रीनिवास", "श्रीनिबास"], "ஸ்ரீனிவாஸ்", "శ్రీనివాస్"),
    (["Ramesh", "Rames"], ["रमेश", "रमेस"], "ரமேஷ்", "రమేష్"),
    (["Suresh", "Suresh"], ["सुरेश", "सुरेस"], "சுரேஷ்", "సురేష్"),
    (["Nagaraju", "Nagraju", "Nagaraj"], ["नागराजु", "नागराजू", "नागराज"], "நாகராஜு", "నాగరాజు"),
    (["Ravi"], ["रवि", "रबि", "रवी"], "ரவி", "రవి"),
    (["Satyanarayana", "Sathyanarayana", "Satyanarayan"], ["सत्यनारायण", "सत्यनारायणा"], "சத்யநாராயணா", "సత్యనారాయణ"),
    (["Prasad", "Prasada"], ["प्रसाद"], "பிரசாத்", "ప్రసాద్"),
    (["Anil"], ["अनिल"], "அனில்", "అనిల్"),
]
TE_GIVEN_F = [
    (["Padma", "Padmaja"], ["पद्मा", "पद्म"], "பத்மா", "పద్మ"),
    (["Sravani", "Shravani"], ["श्रावणी", "स्रावणी", "श्राबणी"], "ஸ்ராவணி", "శ్రావణి"),
    (["Swathi", "Swati"], ["स्वाति", "स्वाती", "स्वाथी"], "ஸ்வாதி", "స్వాతి"),
    (["Anitha", "Anita"], ["अनिता", "अनीथा"], "அனிதா", "అనిత"),
    (["Sujatha", "Sujata"], ["सुजाता", "सुजाथा"], "சுஜாதா", "సుజాత"),
    (["Bhavani", "Bhawani"], ["भवानी", "भबानी"], "பவானி", "భవాని"),
    (["Lakshmi", "Laxmi"], ["लक्ष्मी"], "லட்சுமி", "లక్ష్మి"),
]
TE_FAMILY = [
    (["Gollapudi", "Golapudi"], ["गोल्लपुडि", "गोलापुडी"], "கொல்லபூடி", "గొల్లపూడి"),
    (["Pothula", "Potula"], ["पोथुला", "पोतुल"], "போதுலா", "పోతుల"),
    (["Vemula", "Vemulla"], ["वेमुला", "भेमुला"], "வேமுலா", "వేముల"),
    (["Kandula", "Kandulla"], ["कन्दुला", "कंदुला"], "கந்துலா", "కందుల"),
    (["Bandaru", "Bandar"], ["बण्डारु", "बंडारु"], "பண்டாரு", "బండారు"),
    (["Chintala", "Chintalla"], ["चिन्तला", "चिंतला"], "சிந்தலா", "చింతల"),
]
TE_SUFFIX = [  # optional caste/title suffix; collides with Nepali "Chaudhary" on purpose
    (["Reddy", "Reddi", "Redy"], ["रेड्डी", "रेड्डि"], "ரெட்டி", "రెడ్డి"),
    (["Naidu", "Nayudu"], ["नायडु", "नायडू"], "நாயுடு", "నాయుడు"),
    (["Rao"], ["राव"], "ராவ்", "రావు"),
    (["Chowdary", "Choudary", "Chaudhary"], ["चौधरी", "चौधरि"], "சௌத்ரி", "చౌదరి"),
]

# ---------- Hindi belt (UP / Bihar) ----------
HI_GIVEN_M = [
    (["Sunil", "Suneel"], ["सुनील", "सुनिल"], "சுனில்", "సునీల్"),
    (["Manoj"], ["मनोज"], "மனோஜ்", "మనోజ్"),
    (["Pankaj"], ["पंकज", "पङ्कज"], "பங்கஜ்", "పంకజ్"),
    (["Rajesh", "Rajes"], ["राजेश", "राजेस"], "ராஜேஷ்", "రాజేష్"),
    (["Shyam", "Shyaam", "Syam"], ["श्याम", "स्याम"], "ஷ்யாம்", "శ్యామ్"),
]
HI_GIVEN_F = [
    (["Pooja", "Puja"], ["पूजा", "पुजा"], "பூஜா", "పూజ"),
    (["Savitri", "Sabitri"], ["सावित्री", "साबित्री"], "சாவித்ரி", "సావిత్రి"),
    (["Anju"], ["अंजू", "अन्जु"], "அஞ்சு", "అంజు"),
    (["Sunita", "Suneeta"], ["सुनीता", "सुनिता"], "சுனிதா", "సునీత"),
]
HI_SURNAME = [
    (["Mishra", "Misra"], ["मिश्रा", "मिश्र", "मिस्रा"], "மிஸ்ரா", "మిశ్రా"),
    (["Gupta"], ["गुप्ता"], "குப்தா", "గుప్తా"),
    (["Singh"], ["सिंह", "सिंग"], "சிங்", "సింగ్"),
    (["Kushwaha", "Kushwah"], ["कुशवाहा", "कुसवाहा"], "குஷ்வாஹா", "కుష్వాహా"),
    (["Yadav"], ["यादव"], "யாதவ்", "యాదవ్"),
]

# ---------- Places ----------
# key: (latin variants, deva variants, tamil, telugu, country/state)
PLACES = {
    "Rasuwa": (["Rasuwa", "Rasuva"], ["रसुवा"], "ரசுவா", "రసువా", "Nepal"),
    "Nuwakot": (["Nuwakot", "Nuakot"], ["नुवाकोट"], "நுவாகோட்", "నువాకోట్", "Nepal"),
    "Dhading": (["Dhading"], ["धादिङ", "धादिङ्ग"], "தாடிங்", "ధాదింగ్", "Nepal"),
    "Sindhupalchok": (["Sindhupalchok", "Sindhupalchowk"], ["सिन्धुपाल्चोक", "सिन्धुपाल्चोक"], "சிந்துபால்சோக்", "సింధుపాల్చోక్", "Nepal"),
    "Makwanpur": (["Makwanpur", "Makawanpur"], ["मकवानपुर"], "மக்வான்பூர்", "మక్వాన్‌పూర్", "Nepal"),
    "Gorkha": (["Gorkha", "Gorakha"], ["गोरखा"], "கோர்கா", "గోర్ఖా", "Nepal"),
    "Kaski": (["Kaski"], ["कास्की"], "காஸ்கி", "కాస్కీ", "Nepal"),
    "Kavre": (["Kavre", "Kabhre", "Kavrepalanchok"], ["काभ्रे", "काभ्रेपलाञ्चोक"], "காப்ரே", "కాభ్రే", "Nepal"),
    "Kathmandu": (["Kathmandu", "Ktm"], ["काठमाडौं", "काठमाण्डौ"], "காத்மாண்டு", "ఖాట్మండు", "Nepal"),
    "Chitwan": (["Chitwan", "Chitawan"], ["चितवन"], "சித்வன்", "చిత్వన్", "Nepal"),
    "Dang": (["Dang"], ["दाङ"], "டாங்", "దాంగ్", "Nepal"),
    "Rolpa": (["Rolpa"], ["रोल्पा"], "ரோல்பா", "రోల్పా", "Nepal"),
    "Sarlahi": (["Sarlahi"], ["सर्लाही"], "சர்லாஹி", "సర్లాహీ", "Nepal"),
    "Siraha": (["Siraha"], ["सिराहा"], "சிராஹா", "సిరాహా", "Nepal"),
    "Jhapa": (["Jhapa"], ["झापा"], "ஜாபா", "ఝాపా", "Nepal"),
    "Okhaldhunga": (["Okhaldhunga"], ["ओखलढुंगा", "ओखलढुङ्गा"], "ஒகல்துங்கா", "ఓఖల్‌ఢుంగా", "Nepal"),
    "Solukhumbu": (["Solukhumbu", "Solu"], ["सोलुखुम्बु"], "சோலுகும்பு", "సోలుఖుంబు", "Nepal"),
    # Tamil Nadu
    "Tiruchirappalli": (["Tiruchirappalli", "Trichy", "Tiruchi", "Trichi"], ["तिरुचिरापल्ली", "तिरुची", "त्रिची"], "திருச்சிராப்பள்ளி", "తిరుచిరాపల్లి", "India-TN"),
    "Madurai": (["Madurai", "Madura"], ["मदुरै", "मदुराई"], "மதுரை", "మదురై", "India-TN"),
    "Coimbatore": (["Coimbatore", "Kovai"], ["कोयम्बटूर", "कोइम्बतोर"], "கோயம்புத்தூர்", "కోయంబత్తూరు", "India-TN"),
    "Salem": (["Salem"], ["सेलम", "सालेम"], "சேலம்", "సేలం", "India-TN"),
    "Chennai": (["Chennai", "Madras"], ["चेन्नई", "चेन्नै"], "சென்னை", "చెన్నై", "India-TN"),
    # Telangana / Andhra Pradesh
    "Hyderabad": (["Hyderabad", "Hydrabad", "Hyd"], ["हैदराबाद"], "ஹைதராபாத்", "హైదరాబాద్", "India-TG"),
    "Vijayawada": (["Vijayawada", "Bezawada"], ["विजयवाडा", "बिजयवाडा"], "விஜயவாடா", "విజయవాడ", "India-AP"),
    "Guntur": (["Guntur", "Gunturu"], ["गुन्टुर", "गुंटूर"], "குண்டூர்", "గుంటూరు", "India-AP"),
    "Warangal": (["Warangal", "Varangal"], ["वारंगल", "वरङ्गल"], "வாரங்கல்", "వరంగల్", "India-TG"),
    "Nellore": (["Nellore", "Nelluru"], ["नेल्लोर", "नेल्लूर"], "நெல்லூர்", "నెల్లూరు", "India-AP"),
    # UP / Bihar
    "Gorakhpur": (["Gorakhpur"], ["गोरखपुर"], "கோரக்பூர்", "గోరఖ్‌పూర్", "India-UP"),
    "Varanasi": (["Varanasi", "Banaras", "Benares"], ["वाराणसी", "बनारस"], "வாரணாசி", "వారణాసి", "India-UP"),
    "Patna": (["Patna"], ["पटना"], "பாட்னா", "పాట్నా", "India-BR"),
}
STATE_LABEL = {
    "India-TN": (["Tamil Nadu", "TN"], ["तमिलनाडु"], "தமிழ்நாடு", "తమిళనాడు"),
    "India-TG": (["Telangana"], ["तेलंगाना"], "தெலங்கானா", "తెలంగాణ"),
    "India-AP": (["Andhra Pradesh", "AP"], ["आन्ध्र प्रदेश", "आंध्र"], "ஆந்திரா", "ఆంధ్రప్రదేశ్"),
    "India-UP": (["Uttar Pradesh", "UP"], ["उत्तर प्रदेश", "यू.पी."], "உத்தரப் பிரதேசம்", "ఉత్తర ప్రదేశ్"),
    "India-BR": (["Bihar"], ["बिहार"], "பீகார்", "బీహార్"),
}
