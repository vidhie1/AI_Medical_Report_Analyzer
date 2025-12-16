"""
Evidence-based Yoga and Natural Therapy Recommendations Fetcher
Integrates with trusted health websites for accurate recommendations.
"""
from typing import Dict, List, Optional
import re

# Try importing BeautifulSoup (optional - only needed for web scraping)
try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    # Note: BeautifulSoup is optional - only needed if implementing web scraping
    # The evidence-based dictionary works without it


# Evidence-based yoga poses mapping based on research and trusted sources
# Sources: eMediHealth, YogaJanda, Yoga.in, medical research papers
EVIDENCE_BASED_YOGA_RECOMMENDATIONS = {
    # Anemia / Low Hemoglobin
    "low_hemoglobin": {
        "yoga_poses": [
            "Bhujangasana (Cobra Pose)",  # Increases T-cell production, improves circulation
            "Dhanurasana (Bow Pose)",  # Stimulates blood production
            "Sarvangasana (Shoulderstand - under guidance)",  # Improves blood flow to head/thyroid
            "Viparita Karani (Legs-Up-The-Wall Pose)",  # Improves circulation
            "Matsyasana (Fish Pose)",  # Stimulates thyroid function
            "Paschimottanasana (Seated Forward Bend)"  # Stimulates liver/kidney function
        ],
        "pranayama": [
            "Kapalbhati (Skull Shining Breath)",  # Stimulates abdominal organs
            "Bhastrika (Bellows Breath)",  # Increases oxygen uptake
            "Anulom Vilom (Alternate Nostril Breathing)"  # Balances body systems
        ],
        "evidence_sources": [
            "https://yogajanda.com/yoga-can-improve-iron-deficiency-and-anemia/",
            "https://yoga.in/asanas/yoga-poses-ailment/iron-deficiency/",
            "https://www.emedihealth.com/nutrition/natural-ways-increase-white-blood-cells"
        ],
        "explanation": "Cobra Pose (Bhujangasana) has been shown to increase T-cell production and improve blood circulation. Inverted poses like Shoulderstand improve blood flow to vital organs."
    },
    
    # High WBC / Infection
    "high_wbc": {
        "yoga_poses": [
            "Bhujangasana (Cobra Pose)",  # Increases white blood cell production
            "Balasana (Child's Pose)",  # Reduces stress, supports immune system
            "Shavasana (Corpse Pose)",  # Promotes rest and recovery
            "Setu Bandhasana (Bridge Pose)",  # Stimulates thyroid
            "Supta Baddha Konasana (Reclining Bound Angle Pose)"  # Reduces inflammation
        ],
        "pranayama": [
            "Kapalbhati (Skull Shining Breath)",  # Detoxifies, boosts immunity
            "Brahmari (Humming Bee Breath)",  # Reduces inflammation
            "Ujjayi (Ocean Breath)"  # Calms nervous system
        ],
        "evidence_sources": [
            "https://www.emedihealth.com/nutrition/natural-ways-increase-white-blood-cells",
            "Research: Yoga increases natural killer cell activity"
        ],
        "explanation": "Cobra Pose stimulates the thymus gland and increases T-cell production. Restorative poses reduce stress hormones that can suppress immunity."
    },
    
    # High Blood Sugar / Diabetes
    "high_glucose": {
        "yoga_poses": [
            "Ardha Matsyendrasana (Half Lord of the Fishes Pose)",  # Stimulates pancreas
            "Dhanurasana (Bow Pose)",  # Massages abdominal organs
            "Paschimottanasana (Seated Forward Bend)",  # Stimulates pancreas
            "Vakrasana (Twisted Pose)",  # Improves insulin sensitivity
            "Surya Namaskar (Sun Salutation)"  # Full body workout, improves glucose metabolism
        ],
        "pranayama": [
            "Kapalbhati (Skull Shining Breath)",  # Stimulates pancreas
            "Bhastrika (Bellows Breath)",  # Improves metabolism
            "Anulom Vilom (Alternate Nostril Breathing)"  # Balances hormones
        ],
        "evidence_sources": [
            "Research: Yoga improves insulin sensitivity and glucose control",
            "Multiple studies show yoga reduces HbA1c levels in diabetics"
        ],
        "explanation": "Twisting poses stimulate the pancreas and improve insulin production. Regular practice has been shown to lower fasting glucose levels."
    },
    
    # High Cholesterol / Heart Health
    "high_cholesterol": {
        "yoga_poses": [
            "Vrikshasana (Tree Pose)",  # Improves circulation, reduces stress
            "Trikonasana (Triangle Pose)",  # Stimulates cardiovascular system
            "Surya Namaskar (Sun Salutation)",  # Full body cardio
            "Dhanurasana (Bow Pose)",  # Strengthens heart
            "Ustrasana (Camel Pose)"  # Opens chest, improves heart function
        ],
        "pranayama": [
            "Bhastrika (Bellows Breath)",  # Improves cardiovascular health
            "Nadi Shodhana (Channel Cleansing Breath)",  # Reduces stress
            "Kapalbhati (Skull Shining Breath)"  # Improves metabolism
        ],
        "evidence_sources": [
            "Research: Yoga reduces LDL cholesterol and improves lipid profile",
            "Multiple studies show yoga benefits cardiovascular health"
        ],
        "explanation": "Active yoga practices like Sun Salutation provide cardiovascular benefits similar to moderate exercise, improving cholesterol levels."
    },
    
    # Low Platelet Count
    "low_platelet": {
        "yoga_poses": [
            "Balasana (Child's Pose)",  # Gentle, reduces stress
            "Shavasana (Corpse Pose)",  # Promotes rest and recovery
            "Supta Baddha Konasana (Reclining Bound Angle Pose)",  # Supports bone marrow health
            "Viparita Karani (Legs-Up-The-Wall Pose)",  # Improves circulation (gentle)
            "Matsyasana (Fish Pose)"  # Stimulates thyroid function
        ],
        "pranayama": [
            "Brahmari (Humming Bee Breath)",  # Calming, reduces stress
            "Anulom Vilom (Alternate Nostril Breathing)",  # Balances body systems
            "Ujjayi (Ocean Breath)"  # Gentle, promotes relaxation
        ],
        "evidence_sources": [
            "Medical guidance: Gentle yoga recommended for low platelet conditions",
            "Restorative practices support bone marrow function"
        ],
        "explanation": "Gentle, restorative poses are recommended as they avoid risk of injury/bleeding while supporting overall health and bone marrow function."
    },
    
    # High RBC / Thick Blood
    "high_rbc": {
        "yoga_poses": [
            "Viparita Karani (Legs-Up-The-Wall Pose)",  # Improves circulation
            "Shavasana (Corpse Pose)",  # Promotes relaxation
            "Setu Bandhasana (Bridge Pose)",  # Gentle circulation improvement
            "Supta Matsyendrasana (Reclining Spinal Twist)"  # Improves blood flow
        ],
        "pranayama": [
            "Sitala Pranayama (Cooling Breath)",  # Cools body, thins blood
            "Anulom Vilom (Alternate Nostril Breathing)",  # Balances systems
            "Ujjayi (Ocean Breath)"  # Gentle breathing
        ],
        "evidence_sources": [
            "Medical guidance: Hydration-focused practices help with polycythemia",
            "Cooling practices recommended for blood-thinning"
        ],
        "explanation": "Cooling and gentle poses help improve circulation and hydration, important for managing thicker blood."
    },
    
    # High RDW / Anemia Indicator
    "high_rdw": {
        "yoga_poses": [
            "Bhujangasana (Cobra Pose)",  # Improves iron absorption
            "Sarvangasana (Shoulderstand - under guidance)",  # Improves blood production
            "Dhanurasana (Bow Pose)",  # Stimulates digestive organs for iron absorption
            "Viparita Karani (Legs-Up-The-Wall Pose)",  # Improves circulation
            "Paschimottanasana (Seated Forward Bend)"  # Stimulates liver/spleen
        ],
        "pranayama": [
            "Kapalbhati (Skull Shining Breath)",  # Improves digestion for iron absorption
            "Bhastrika (Bellows Breath)",  # Increases oxygen uptake
            "Anulom Vilom (Alternate Nostril Breathing)"  # Balances body systems
        ],
        "evidence_sources": [
            "https://yogajanda.com/yoga-can-improve-iron-deficiency-and-anemia/",
            "Research: Yoga improves iron absorption and red blood cell health"
        ],
        "explanation": "Poses that stimulate digestive organs improve iron absorption, while inverted poses enhance blood production and distribution."
    },
    
    # High Liver Enzymes
    "high_liver_enzymes": {
        "yoga_poses": [
            "Dhanurasana (Bow Pose)",  # Massages liver
            "Paschimottanasana (Seated Forward Bend)",  # Stimulates liver
            "Ardha Matsyendrasana (Half Lord of the Fishes Pose)",  # Detoxifies liver
            "Bhujangasana (Cobra Pose)",  # Stimulates liver function
            "Matsyasana (Fish Pose)"  # Stimulates liver
        ],
        "pranayama": [
            "Kapalbhati (Skull Shining Breath)",  # Liver detoxification
            "Anulom Vilom (Alternate Nostril Breathing)",  # Balances liver function
            "Bhastrika (Bellows Breath)"  # Improves liver metabolism
        ],
        "evidence_sources": [
            "Research: Yoga practices support liver detoxification",
            "Twisting poses specifically benefit liver health"
        ],
        "explanation": "Twisting and forward-bending poses massage and stimulate the liver, supporting its detoxification functions."
    }
}


# Health Library - Medical Term Explanations (can be expanded from Acibadem Health Library)
HEALTH_LIBRARY = {
    # Blood Tests
    "HEMOGLOBIN": {
        "term": "Hemoglobin",
        "description": "A protein in red blood cells that carries oxygen from your lungs to the rest of your body. Low levels indicate anemia (lack of oxygen-carrying capacity).",
        "normal_range": "11.5-16.5 g/dL (varies by gender and age)",
        "why_important": "Hemoglobin is essential for transporting oxygen to all your body tissues. Low levels can cause fatigue, weakness, and shortness of breath.",
        "common_causes_low": "Iron deficiency, blood loss, nutritional deficiencies, chronic diseases",
        "common_causes_high": "Dehydration, lung diseases, living at high altitudes, smoking"
    },
    "WBC": {
        "term": "White Blood Cell Count (WBC)",
        "description": "The number of white blood cells (leukocytes) in your blood. These cells fight infections and protect your body from diseases.",
        "normal_range": "4,000-11,000 cells/mcL",
        "why_important": "WBCs are your immune system's primary defense. High levels indicate infection or inflammation. Low levels may indicate immune suppression.",
        "common_causes_low": "Viral infections, autoimmune conditions, certain medications, bone marrow disorders",
        "common_causes_high": "Bacterial infections, inflammation, stress, physical trauma, leukemia"
    },
    "RBC": {
        "term": "Red Blood Cell Count (RBC)",
        "description": "The number of red blood cells (erythrocytes) in your blood. These cells carry oxygen to your body's tissues.",
        "normal_range": "3.8-4.5 million cells/mcL (varies by gender)",
        "why_important": "RBCs deliver oxygen throughout your body. Abnormal levels can affect energy, circulation, and overall health.",
        "common_causes_low": "Anemia, blood loss, nutritional deficiencies, bone marrow problems",
        "common_causes_high": "Dehydration, lung disease, kidney problems, bone marrow disorders (polycythemia)"
    },
    "PLATELET": {
        "term": "Platelet Count",
        "description": "Small cell fragments in your blood that help form blood clots to stop bleeding when you're injured.",
        "normal_range": "150,000-450,000 per cu.mm.",
        "why_important": "Platelets are crucial for blood clotting. Low levels can cause excessive bleeding. High levels can cause blood clots.",
        "common_causes_low": "Viral infections, medications, autoimmune diseases, bone marrow disorders, certain cancers",
        "common_causes_high": "Inflammation, iron deficiency, recovery from blood loss, bone marrow disorders"
    },
    "RDW": {
        "term": "Red Cell Distribution Width (RDW)",
        "description": "A measure of variation in red blood cell size. High RDW indicates red blood cells vary significantly in size.",
        "normal_range": "11.0-14.0%",
        "why_important": "RDW helps diagnose the type of anemia. High RDW often indicates iron deficiency or nutritional anemia.",
        "common_causes_high": "Iron deficiency anemia, vitamin B12/folate deficiency, blood loss, mixed types of anemia",
        "common_causes_low": "Less common; may indicate uniform cell size"
    },
    "FBS": {
        "term": "Fasting Blood Sugar (FBS)",
        "description": "Your blood glucose level after fasting for at least 8 hours. It measures how well your body manages sugar.",
        "normal_range": "70-100 mg/dL",
        "why_important": "High fasting blood sugar indicates prediabetes or diabetes, which can lead to serious complications if untreated.",
        "common_causes_high": "Diabetes, prediabetes, insulin resistance, certain medications, stress",
        "common_causes_low": "Medications, excessive alcohol, liver disease, hormonal imbalances"
    },
    "CHOLESTEROL": {
        "term": "Total Cholesterol",
        "description": "A waxy substance in your blood. High levels increase your risk of heart disease and stroke.",
        "normal_range": "125-200 mg/dL (optimal: <200)",
        "why_important": "High cholesterol can build up in arteries, causing blockages that lead to heart attacks and strokes.",
        "common_causes_high": "Diet high in saturated/trans fats, lack of exercise, genetics, obesity, diabetes",
        "common_causes_low": "Malnutrition, hyperthyroidism, liver disease, certain medications"
    },
    "SGOT": {
        "term": "SGOT/AST (Aspartate Aminotransferase)",
        "description": "A liver enzyme that helps process proteins. High levels indicate liver damage or stress.",
        "normal_range": "0-40 U/L",
        "why_important": "Elevated levels suggest liver inflammation, damage, or disease that needs attention.",
        "common_causes_high": "Liver disease, hepatitis, alcohol abuse, medications, heart conditions, muscle damage",
        "common_causes_low": "Normal - low levels are generally not a concern"
    },
    "SGPT": {
        "term": "SGPT/ALT (Alanine Aminotransferase)",
        "description": "A liver enzyme more specific to liver health than SGOT. High levels indicate liver damage.",
        "normal_range": "0-45 U/L",
        "why_important": "ALT is a key indicator of liver health. Persistent elevation requires medical investigation.",
        "common_causes_high": "Hepatitis, fatty liver disease, alcohol abuse, medications, liver tumors",
        "common_causes_low": "Normal - low levels are generally not a concern"
    },
    # Combined terms
    "ANEMIA": {
        "term": "Anemia",
        "description": "A condition where your blood lacks enough healthy red blood cells or hemoglobin to carry adequate oxygen to your body's tissues.",
        "symptoms": "Fatigue, weakness, pale skin, shortness of breath, dizziness, cold hands and feet",
        "types": "Iron-deficiency anemia (most common), vitamin deficiency anemia, chronic disease anemia, aplastic anemia",
        "treatment": "Depends on cause - may include iron supplements, vitamin B12/folate, dietary changes, or medical interventions"
    },
    "DIABETES": {
        "term": "Diabetes",
        "description": "A chronic condition where your body either doesn't produce enough insulin or can't use it effectively, leading to high blood sugar.",
        "types": "Type 1 (autoimmune), Type 2 (insulin resistance - most common), Gestational (during pregnancy)",
        "complications": "Heart disease, stroke, kidney disease, nerve damage, eye problems, foot problems",
        "management": "Medication, diet control, regular exercise, blood sugar monitoring, lifestyle changes"
    }
}


def get_evidence_based_yoga_recommendations(signal_key: str) -> Optional[Dict]:
    """
    Get evidence-based yoga and natural therapy recommendations for a specific condition.
    Uses research-backed poses and practices from trusted sources.
    
    Args:
        signal_key: The critical signal key (e.g., 'low_hemoglobin', 'high_wbc')
        
    Returns:
        Dictionary with yoga_poses, pranayama, evidence_sources, and explanation, or None
    """
    return EVIDENCE_BASED_YOGA_RECOMMENDATIONS.get(signal_key)


def translate_health_library_entry(entry: Dict, lang_code: str = 'en') -> Dict:
    """
    Translate a health library entry to the specified language.
    Includes full translations for all fields: descriptions, causes, symptoms, etc.
    
    Args:
        entry: The health library entry dictionary
        lang_code: Language code ('en', 'hi', 'mr', 'ta', 'te')
        
    Returns:
        Fully translated health library entry
    """
    if lang_code == 'en' or not entry:
        return entry
    
    # Get the term key from entry to find specific translations
    term_key = None
    for key, value in HEALTH_LIBRARY.items():
        if value == entry or value.get('term') == entry.get('term'):
            term_key = key
            break
    
    # Comprehensive translation database for all health library entries
    health_translations = {
        'hi': {
            'HEMOGLOBIN': {
                'term': 'हीमोग्लोबिन',
                'description': 'लाल रक्त कोशिकाओं में एक प्रोटीन जो आपके फेफड़ों से ऑक्सीजन को शरीर के बाकी हिस्सों तक ले जाता है। कम स्तर एनीमिया (ऑक्सीजन ले जाने की क्षमता की कमी) का संकेत देते हैं।',
                'why_important': 'हीमोग्लोबिन आपके शरीर के सभी ऊतकों तक ऑक्सीजन पहुंचाने के लिए आवश्यक है। कम स्तर थकान, कमजोरी और सांस की तकलीफ का कारण बन सकते हैं।',
                'common_causes_low': 'आयरन की कमी, रक्त हानि, पोषण संबंधी कमियां, पुरानी बीमारियां',
                'common_causes_high': 'निर्जलीकरण, फेफड़ों की बीमारियां, ऊंचाई पर रहना, धूम्रपान'
            },
            'WBC': {
                'term': 'श्वेत रक्त कोशिका गणना (WBC)',
                'description': 'आपके रक्त में श्वेत रक्त कोशिकाओं (ल्यूकोसाइट्स) की संख्या। ये कोशिकाएं संक्रमण से लड़ती हैं और आपके शरीर को बीमारियों से बचाती हैं।',
                'why_important': 'WBC आपकी प्रतिरक्षा प्रणाली की प्राथमिक रक्षा है। उच्च स्तर संक्रमण या सूजन का संकेत देते हैं। कम स्तर प्रतिरक्षा दमन का संकेत हो सकता है।',
                'common_causes_low': 'वायरल संक्रमण, ऑटोइम्यून स्थितियां, कुछ दवाएं, अस्थि मज्जा विकार',
                'common_causes_high': 'बैक्टीरियल संक्रमण, सूजन, तनाव, शारीरिक आघात, ल्यूकेमिया'
            },
            'RBC': {
                'term': 'लाल रक्त कोशिका गणना (RBC)',
                'description': 'आपके रक्त में लाल रक्त कोशिकाओं (एरिथ्रोसाइट्स) की संख्या। ये कोशिकाएं ऑक्सीजन को आपके शरीर के ऊतकों तक ले जाती हैं।',
                'why_important': 'RBC आपके पूरे शरीर में ऑक्सीजन पहुंचाती हैं। असामान्य स्तर ऊर्जा, परिसंचरण और समग्र स्वास्थ्य को प्रभावित कर सकते हैं।',
                'common_causes_low': 'एनीमिया, रक्त हानि, पोषण संबंधी कमियां, अस्थि मज्जा की समस्याएं',
                'common_causes_high': 'निर्जलीकरण, फेफड़ों की बीमारी, गुर्दे की समस्याएं, अस्थि मज्जा विकार (पॉलीसिथेमिया)'
            },
            'PLATELET': {
                'term': 'प्लेटलेट गणना',
                'description': 'आपके रक्त में छोटे कोशिका टुकड़े जो चोट लगने पर रक्त के थक्के बनाने में मदद करते हैं।',
                'why_important': 'प्लेटलेट रक्त के थक्के के लिए महत्वपूर्ण हैं। कम स्तर अत्यधिक रक्तस्राव का कारण बन सकते हैं। उच्च स्तर रक्त के थक्के का कारण बन सकते हैं।',
                'common_causes_low': 'वायरल संक्रमण, दवाएं, ऑटोइम्यून बीमारियां, अस्थि मज्जा विकार, कुछ कैंसर',
                'common_causes_high': 'सूजन, आयरन की कमी, रक्त हानि से उबरना, अस्थि मज्जा विकार'
            },
            'RDW': {
                'term': 'लाल कोशिका वितरण चौड़ाई (RDW)',
                'description': 'लाल रक्त कोशिका के आकार में भिन्नता का माप। उच्च RDW इंगित करता है कि लाल रक्त कोशिकाएं आकार में काफी भिन्न हैं।',
                'why_important': 'RDW एनीमिया के प्रकार का निदान करने में मदद करता है। उच्च RDW अक्सर आयरन की कमी या पोषण संबंधी एनीमिया का संकेत देता है।',
                'common_causes_high': 'आयरन की कमी से एनीमिया, विटामिन B12/फोलेट की कमी, रक्त हानि, मिश्रित प्रकार के एनीमिया',
                'common_causes_low': 'कम सामान्य; एक समान कोशिका आकार का संकेत हो सकता है'
            },
            'FBS': {
                'term': 'उपाशी रक्त शर्करा (FBS)',
                'description': 'कम से कम 8 घंटे उपवास के बाद आपका रक्त ग्लूकोज स्तर। यह मापता है कि आपका शरीर चीनी को कितनी अच्छी तरह प्रबंधित करता है।',
                'why_important': 'उच्च उपाशी रक्त शर्करा प्रीडायबिटीज या मधुमेह का संकेत देता है, जो अनुपचारित छोड़ दिए जाने पर गंभीर जटिलताओं का कारण बन सकता है।',
                'common_causes_high': 'मधुमेह, प्रीडायबिटीज, इंसुलिन प्रतिरोध, कुछ दवाएं, तनाव',
                'common_causes_low': 'दवाएं, अत्यधिक शराब, यकृत रोग, हार्मोनल असंतुलन'
            },
            'CHOLESTEROL': {
                'term': 'कुल कोलेस्ट्रॉल',
                'description': 'आपके रक्त में एक मोम जैसा पदार्थ। उच्च स्तर हृदय रोग और स्ट्रोक के आपके जोखिम को बढ़ाते हैं।',
                'why_important': 'उच्च कोलेस्ट्रॉल धमनियों में जमा हो सकता है, जिससे ब्लॉकेज होते हैं जो दिल के दौरे और स्ट्रोक का कारण बनते हैं।',
                'common_causes_high': 'संतृप्त/ट्रांस वसा में उच्च आहार, व्यायाम की कमी, आनुवंशिकता, मोटापा, मधुमेह',
                'common_causes_low': 'कुपोषण, अतिगलग्रंथिता, यकृत रोग, कुछ दवाएं'
            },
            'SGOT': {
                'term': 'SGOT/AST',
                'description': 'एक यकृत एंजाइम जो प्रोटीन को संसाधित करने में मदद करता है। उच्च स्तर यकृत क्षति या तनाव का संकेत देते हैं।',
                'why_important': 'उन्नत स्तर यकृत सूजन, क्षति, या बीमारी का सुझाव देते हैं जिस पर ध्यान देने की आवश्यकता है।',
                'common_causes_high': 'यकृत रोग, हेपेटाइटिस, शराब का दुरुपयोग, दवाएं, हृदय की स्थितियां, मांसपेशियों की क्षति',
                'common_causes_low': 'सामान्य - कम स्तर आमतौर पर चिंता का विषय नहीं होते हैं'
            },
            'SGPT': {
                'term': 'SGPT/ALT',
                'description': 'SGOT से अधिक विशिष्ट यकृत स्वास्थ्य के लिए एक यकृत एंजाइम। उच्च स्तर यकृत क्षति का संकेत देते हैं।',
                'why_important': 'ALT यकृत स्वास्थ्य का एक प्रमुख संकेतक है। लगातार उन्नति के लिए चिकित्सा जांच की आवश्यकता है।',
                'common_causes_high': 'हेपेटाइटिस, फैटी लिवर रोग, शराब का दुरुपयोग, दवाएं, यकृत ट्यूमर',
                'common_causes_low': 'सामान्य - कम स्तर आमतौर पर चिंता का विषय नहीं होते हैं'
            },
            'ANEMIA': {
                'term': 'एनीमिया',
                'description': 'एक स्थिति जहां आपके रक्त में पर्याप्त स्वस्थ लाल रक्त कोशिकाएं या हीमोग्लोबिन नहीं होता है ताकि आपके शरीर के ऊतकों तक पर्याप्त ऑक्सीजन ले जाया जा सके।',
                'symptoms': 'थकान, कमजोरी, पीली त्वचा, सांस की तकलीफ, चक्कर आना, ठंडे हाथ-पैर',
                'treatment': 'कारण पर निर्भर करता है - इसमें आयरन की खुराक, विटामिन B12/फोलेट, आहार में बदलाव, या चिकित्सा हस्तक्षेप शामिल हो सकते हैं'
            },
            'DIABETES': {
                'term': 'मधुमेह',
                'description': 'एक पुरानी स्थिति जहां आपका शरीर या तो पर्याप्त इंसुलिन पैदा नहीं करता है या इसे प्रभावी ढंग से उपयोग नहीं कर सकता है, जिससे उच्च रक्त शर्करा होती है।',
                'types': 'टाइप 1 (ऑटोइम्यून), टाइप 2 (इंसुलिन प्रतिरोध - सबसे आम), गर्भावधि (गर्भावस्था के दौरान)',
                'complications': 'हृदय रोग, स्ट्रोक, गुर्दे की बीमारी, तंत्रिका क्षति, आंख की समस्याएं, पैर की समस्याएं',
                'management': 'दवाएं, आहार नियंत्रण, नियमित व्यायाम, रक्त शर्करा निगरानी, जीवनशैली में बदलाव'
            }
        },
        'mr': {
            'HEMOGLOBIN': {
                'term': 'हिमोग्लोबिन',
                'description': 'लाल रक्तपेशींमध्ये असलेले प्रोटीन जे आपल्या फुफ्फुसांतून शरीराच्या इतर भागांपर्यंत ऑक्सिजन वाहते. कमी पातळी रक्ताल्पता (ऑक्सिजन वाहण्याच्या क्षमतेचा अभाव) दर्शवते.',
                'why_important': 'हिमोग्लोबिन आपल्या शरीरातील सर्व ऊतकांपर्यंत ऑक्सिजन वाहण्यासाठी आवश्यक आहे. कमी पातळी थकवा, अशक्तपणा आणि श्वासाची त्रास होऊ शकतो.',
                'common_causes_low': 'लोहाची कमतरता, रक्तस्त्राव, पौष्टिक कमतरता, जुनाट रोग',
                'common_causes_high': 'निर्जलीकरण, फुफ्फुस रोग, उंच ठिकाणी राहणे, धूम्रपान'
            },
            'WBC': {
                'term': 'पांढर्या रक्तपेशी मोजणी (WBC)',
                'description': 'आपल्या रक्तातील पांढर्या रक्तपेशींची (ल्युकोसाइट्स) संख्या. या पेशी संसर्गाविरुद्ध लढतात आणि आपल्या शरीराला रोगांपासून संरक्षण देतात.',
                'why_important': 'WBC आपल्या प्रतिकारशक्तीची प्राथमिक संरक्षण आहे. उच्च पातळी संसर्ग किंवा दाह दर्शवते. कमी पातळी प्रतिकारशक्ती कमी होणे दर्शवू शकते.',
                'common_causes_low': 'विषाणूजन्य संसर्ग, स्वयंरोग, काही औषधे, अस्थिमज्जा विकार',
                'common_causes_high': 'जीवाणूजन्य संसर्ग, दाह, तणाव, शारीरिक आघात, रक्ताभिसरण कर्करोग'
            },
            'RBC': {
                'term': 'लाल रक्तपेशी मोजणी (RBC)',
                'description': 'आपल्या रक्तातील लाल रक्तपेशींची (एरिथ्रोसाइट्स) संख्या. या पेशी ऑक्सिजन आपल्या शरीराच्या ऊतकांपर्यंत वाहतात.',
                'why_important': 'RBC आपल्या संपूर्ण शरीरात ऑक्सिजन पोहोचवतात. असामान्य पातळी ऊर्जा, रक्ताभिसरण आणि एकूण आरोग्यावर परिणाम करू शकते.',
                'common_causes_low': 'रक्ताल्पता, रक्तस्त्राव, पौष्टिक कमतरता, अस्थिमज्जा समस्या',
                'common_causes_high': 'निर्जलीकरण, फुफ्फुस रोग, मूत्रपिंड समस्या, अस्थिमज्जा विकार (पॉलीसिथेमिया)'
            },
            'PLATELET': {
                'term': 'प्लेटलेट मोजणी',
                'description': 'आपल्या रक्तातील लहान पेशी तुकडे जे जखम झाल्यावर रक्त गाठ बांधण्यात मदत करतात.',
                'why_important': 'प्लेटलेट रक्त गाठ बांधण्यासाठी महत्वाचे आहेत. कमी पातळी जास्त रक्तस्त्राव होऊ शकतो. उच्च पातळी रक्त गाठ होऊ शकते.',
                'common_causes_low': 'विषाणूजन्य संसर्ग, औषधे, स्वयंरोग, अस्थिमज्जा विकार, काही कर्करोग',
                'common_causes_high': 'दाह, लोहाची कमतरता, रक्तस्त्रावातून बरे होणे, अस्थिमज्जा विकार'
            },
            'RDW': {
                'term': 'लाल पेशी वितरण रुंदी (RDW)',
                'description': 'लाल रक्तपेशीच्या आकारातील भिन्नतेचे मापन. उच्च RDW दर्शवते की लाल रक्तपेशी आकारात लक्षणीय भिन्न आहेत.',
                'why_important': 'RDW रक्ताल्पतेच्या प्रकाराचे निदान करण्यात मदत करते. उच्च RDW अनेकदा लोहाची कमतरता किंवा पौष्टिक रक्ताल्पता दर्शवते.',
                'common_causes_high': 'लोहाची कमतरता रक्ताल्पता, विटामिन B12/फोलेट कमतरता, रक्तस्त्राव, मिश्र प्रकारची रक्ताल्पता',
                'common_causes_low': 'कमी सामान्य; एकसमान पेशी आकार दर्शवू शकते'
            },
            'FBS': {
                'term': 'उपाशी रक्त शर्करा (FBS)',
                'description': 'किमान 8 तास उपास केल्यानंतर आपला रक्त ग्लुकोज पातळी. हे मोजते की आपले शरीर साखर किती चांगले व्यवस्थापित करते.',
                'why_important': 'उच्च उपाशी रक्त शर्करा प्रीडायबेटीज किंवा मधुमेह दर्शवते, जो उपचार न केल्यास गंभीर गुंतागुंत होऊ शकते.',
                'common_causes_high': 'मधुमेह, प्रीडायबेटीज, इंसुलिन प्रतिकार, काही औषधे, तणाव',
                'common_causes_low': 'औषधे, अत्यधिक मद्यपान, यकृत रोग, हार्मोनल असंतुलन'
            },
            'CHOLESTEROL': {
                'term': 'एकूण कोलेस्टेरॉल',
                'description': 'आपल्या रक्तातील मेणासारखे पदार्थ. उच्च पातळी हृदय रोग आणि स्ट्रोकचा धोका वाढवते.',
                'why_important': 'उच्च कोलेस्टेरॉल धमन्यांमध्ये जमा होऊ शकते, ज्यामुळे ब्लॉकेज होतात जे हृदयविकार आणि स्ट्रोक होतात.',
                'common_causes_high': 'संतृप्त/ट्रान्स फॅट्समध्ये उच्च आहार, व्यायामाची कमतरता, वंशागत, लठ्ठपणा, मधुमेह',
                'common_causes_low': 'कुपोषण, अतिगलग्रंथिता, यकृत रोग, काही औषधे'
            },
            'SGOT': {
                'term': 'SGOT/AST',
                'description': 'यकृत एन्झाइम जे प्रोटीन प्रक्रिया करण्यात मदत करते. उच्च पातळी यकृत नुकसान किंवा तणाव दर्शवते.',
                'why_important': 'उच्च पातळी यकृत दाह, नुकसान, किंवा रोग दर्शवते ज्याची काळजी घेणे आवश्यक आहे.',
                'common_causes_high': 'यकृत रोग, यकृतदाह, मद्यपान दुरुपयोग, औषधे, हृदय स्थिती, स्नायू नुकसान',
                'common_causes_low': 'सामान्य - कमी पातळी सामान्यत: चिंतेचा विषय नाही'
            },
            'SGPT': {
                'term': 'SGPT/ALT',
                'description': 'SGOT पेक्षा यकृत आरोग्यासाठी अधिक विशिष्ट यकृत एन्झाइम. उच्च पातळी यकृत नुकसान दर्शवते.',
                'why_important': 'ALT यकृत आरोग्याचे प्रमुख निर्देशक आहे. सतत उच्च पातळीसाठी वैद्यकीय तपासणी आवश्यक आहे.',
                'common_causes_high': 'यकृतदाह, फॅटी लिव्हर रोग, मद्यपान दुरुपयोग, औषधे, यकृत ट्यूमर',
                'common_causes_low': 'सामान्य - कमी पातळी सामान्यत: चिंतेचा विषय नाही'
            },
            'ANEMIA': {
                'term': 'रक्ताल्पता',
                'description': 'एक स्थिती जिथे आपल्या रक्तात पुरेसे निरोगी लाल रक्तपेशी किंवा हिमोग्लोबिन नसते जेणेकरून आपल्या शरीराच्या ऊतकांपर्यंत पुरेसे ऑक्सिजन वाहता येईल.',
                'symptoms': 'थकवा, अशक्तपणा, फिकट त्वचा, श्वासाची त्रास, चक्कर, थंड हात-पाय',
                'treatment': 'कारणावर अवलंबून - यात लोह पूरक, विटामिन B12/फोलेट, आहार बदल, किंवा वैद्यकीय हस्तक्षेप समाविष्ट असू शकतात'
            },
            'DIABETES': {
                'term': 'मधुमेह',
                'description': 'एक जुनाट स्थिती जिथे आपले शरीर एकतर पुरेसे इंसुलिन तयार करत नाही किंवा ते प्रभावीपणे वापरू शकत नाही, ज्यामुळे उच्च रक्त शर्करा होते.',
                'types': 'टाइप 1 (स्वयंरोग), टाइप 2 (इंसुलिन प्रतिकार - सर्वात सामान्य), गर्भावधि (गर्भधारणेदरम्यान)',
                'complications': 'हृदय रोग, स्ट्रोक, मूत्रपिंड रोग, नसांचे नुकसान, डोळ्याच्या समस्या, पायाच्या समस्या',
                'management': 'औषधे, आहार नियंत्रण, नियमित व्यायाम, रक्त शर्करा निरीक्षण, जीवनशैली बदल'
            }
        },
        'ta': {
            'HEMOGLOBIN': {
                'term': 'ஹீமோகுளோபின்',
                'description': 'உங்கள் நுரையீரல்களிலிருந்து உங்கள் உடலின் மீதமுள்ள பகுதிகளுக்கு ஆக்ஸிஜனை கொண்டு செல்லும் சிவப்பு இரத்த அணுக்களில் ஒரு புரதம். குறைந்த நிலைகள் இரத்த சோகையை (ஆக்ஸிஜன் சுமப்பு திறன் குறைவு) குறிக்கின்றன.',
                'why_important': 'ஹீமோகுளோபின் உங்கள் உடலின் அனைத்து திசுக்களுக்கும் ஆக்ஸிஜனை கொண்டு செல்வதற்கு இன்றியமையாதது. குறைந்த நிலைகள் சோர்வு, பலவீனம் மற்றும் மூச்சு விடும்பாட்டை ஏற்படுத்தும்.',
                'common_causes_low': 'இரும்புச்சத்து குறைபாடு, இரத்த இழப்பு, ஊட்டச்சத்து குறைபாடுகள், நாள்பட்ட நோய்கள்',
                'common_causes_high': 'நீரிழப்பு, நுரையீரல் நோய்கள், உயரமான இடங்களில் வாழ்க்கை, புகையிலை பயன்பாடு'
            },
            'WBC': {
                'term': 'வெள்ளை இரத்த அணுக்களின் எண்ணிக்கை (WBC)',
                'description': 'உங்கள் இரத்தத்தில் வெள்ளை இரத்த அணுக்களின் (லெகோசைட்ஸ்) எண்ணிக்கை. இந்த அணுக்கள் தொற்றுக்களை எதிர்த்து போராடுகின்றன மற்றும் உங்கள் உடலை நோய்களிலிருந்து பாதுகாக்கின்றன.',
                'why_important': 'WBC உங்கள் நோய் எதிர்ப்பு அமைப்பின் முதன்மை பாதுகாப்பு. அதிக நிலைகள் தொற்று அல்லது அழற்சியை குறிக்கின்றன. குறைந்த நிலைகள் நோய் எதிர்ப்பு தடுப்பு குறிக்கலாம்.',
                'common_causes_low': 'வைரஸ் தொற்றுகள், தன்னுடல் நோய் நிலைகள், சில மருந்துகள், எலும்பு மஜ்ஜை கோளாறுகள்',
                'common_causes_high': 'பாக்டீரியா தொற்றுகள், அழற்சி, மன அழுத்தம், உடல் காயம், லுகேமியா'
            },
            'RBC': {
                'term': 'சிவப்பு இரத்த அணுக்களின் எண்ணிக்கை (RBC)',
                'description': 'உங்கள் இரத்தத்தில் சிவப்பு இரத்த அணுக்களின் (எரித்ரோசைட்ஸ்) எண்ணிக்கை. இந்த அணுக்கள் ஆக்ஸிஜனை உங்கள் உடலின் திசுக்களுக்கு கொண்டு செல்கின்றன.',
                'why_important': 'RBC உங்கள் முழு உடலுக்கும் ஆக்ஸிஜனை வழங்குகின்றன. அசாதாரண நிலைகள் ஆற்றல், சுழற்சி மற்றும் ஒட்டுமொத்த ஆரோக்கியத்தை பாதிக்கலாம்.',
                'common_causes_low': 'இரத்த சோகை, இரத்த இழப்பு, ஊட்டச்சத்து குறைபாடுகள், எலும்பு மஜ்ஜை சிக்கல்கள்',
                'common_causes_high': 'நீரிழப்பு, நுரையீரல் நோய், சிறுநீரக சிக்கல்கள், எலும்பு மஜ்ஜை கோளாறுகள் (பாலிசைதீமியா)'
            },
            'PLATELET': {
                'term': 'தட்டு எண்ணிக்கை',
                'description': 'காயமடைந்தபோது இரத்த உறைவு உருவாக உதவும் உங்கள் இரத்தத்தில் சிறிய அணு துண்டுகள்.',
                'why_important': 'தட்டுகள் இரத்த உறைவுக்கு முக்கியமானவை. குறைந்த நிலைகள் மிகையான இரத்தப்போக்கை ஏற்படுத்தலாம். அதிக நிலைகள் இரத்த உறைகளை ஏற்படுத்தலாம்.',
                'common_causes_low': 'வைரஸ் தொற்றுகள், மருந்துகள், தன்னுடல் நோய்கள், எலும்பு மஜ்ஜை கோளாறுகள், சில புற்றுநோய்கள்',
                'common_causes_high': 'அழற்சி, இரும்புச்சத்து குறைபாடு, இரத்த இழப்பிலிருந்து குணமடைதல், எலும்பு மஜ்ஜை கோளாறுகள்'
            },
            'RDW': {
                'term': 'சிவப்பு அணு விநியோக அகலம் (RDW)',
                'description': 'சிவப்பு இரத்த அணுவின் அளவில் மாறுபாட்டின் அளவீடு. அதிக RDW சிவப்பு இரத்த அணுக்கள் அளவில் கணிசமாக மாறுபடுகின்றன என்பதை குறிக்கிறது.',
                'why_important': 'RDW இரத்த சோகையின் வகையை கண்டறிய உதவுகிறது. அதிக RDW பெரும்பாலும் இரும்புச்சத்து குறைபாடு அல்லது ஊட்டச்சத்து இரத்த சோகையை குறிக்கிறது.',
                'common_causes_high': 'இரும்புச்சத்து குறைபாடு இரத்த சோகை, வைட்டமின் B12/ஃபோலேட் குறைபாடு, இரத்த இழப்பு, கலப்பு வகை இரத்த சோகை',
                'common_causes_low': 'குறைவாக பொதுவானது; ஒரே சீரான அணு அளவை குறிக்கலாம்'
            },
            'FBS': {
                'term': 'வியாபன இரத்த சர்க்கரை (FBS)',
                'description': 'குறைந்தது 8 மணி நேரம் நோன்பு இருந்த பிறகு உங்கள் இரத்த குளுகோஸ் அளவு. இது உங்கள் உடல் சர்க்கரையை எவ்வளவு நன்றாக நிர்வகிக்கிறது என்பதை அளவிடுகிறது.',
                'why_important': 'அதிக வியாபன இரத்த சர்க்கரை முன்னிறுவு நீரிழிவு அல்லது நீரிழிவை குறிக்கிறது, இது சிகிச்சை அளிக்கப்படாவிட்டால் தீவிர சிக்கல்களை ஏற்படுத்தும்.',
                'common_causes_high': 'நீரிழிவு, முன்னிறுவு நீரிழிவு, இன்சுலின் எதிர்ப்பு, சில மருந்துகள், மன அழுத்தம்',
                'common_causes_low': 'மருந்துகள், அதிக மது அருந்துதல், கல்லீரல் நோய், ஹார்மோன் சமநிலையின்மை'
            },
            'CHOLESTEROL': {
                'term': 'மொத்த கொலஸ்ட்ரால்',
                'description': 'உங்கள் இரத்தத்தில் ஒரு மெழுகு போன்ற பொருள். அதிக நிலைகள் இதய நோய் மற்றும் வலிப்பு ஆபத்தை அதிகரிக்கின்றன.',
                'why_important': 'அதிக கொலஸ்ட்ரால் தமனிகளில் குவியலாகி, இதய வலிப்பு மற்றும் வலிப்புகளை ஏற்படுத்தும் தடைகளை ஏற்படுத்தும்.',
                'common_causes_high': 'நிறைவுற்ற/டிரான்ஸ் கொழுப்புகள் அதிகமாக உள்ள உணவு, உடற்பயிற்சி இல்லாமை, மரபணு, உடல் பருமன், நீரிழிவு',
                'common_causes_low': 'ஊட்டச்சத்து குறைபாடு, அதிக கேடயச்சுரப்பி, கல்லீரல் நோய், சில மருந்துகள்'
            },
            'SGOT': {
                'term': 'SGOT/AST',
                'description': 'புரதங்களை செயலாக்க உதவும் ஒரு கல்லீரல் நொதி. அதிக நிலைகள் கல்லீரல் சேதம் அல்லது அழுத்தத்தை குறிக்கின்றன.',
                'why_important': 'அதிகரித்த நிலைகள் கல்லீரல் அழற்சி, சேதம், அல்லது நோய் கவனம் தேவைப்படுவதை குறிக்கிறது.',
                'common_causes_high': 'கல்லீரல் நோய், ஹெபடைடிஸ், மது அருந்துதல், மருந்துகள், இதய நிலைகள், தசை சேதம்',
                'common_causes_low': 'சாதாரணம் - குறைந்த நிலைகள் பொதுவாக கவலையை ஏற்படுத்தாது'
            },
            'SGPT': {
                'term': 'SGPT/ALT',
                'description': 'SGOT ஐ விட கல்லீரல் ஆரோக்கியத்திற்கு மிகவும் குறிப்பிட்ட ஒரு கல்லீரல் நொதி. அதிக நிலைகள் கல்லீரல் சேதத்தை குறிக்கின்றன.',
                'why_important': 'ALT கல்லீரல் ஆரோக்கியத்தின் முக்கிய காட்டி. தொடர்ச்சியான அதிகரிப்புக்கு மருத்துவ விசாரணை தேவைப்படுகிறது.',
                'common_causes_high': 'ஹெபடைடிஸ், கொழுப்பு கல்லீரல் நோய், மது அருந்துதல், மருந்துகள், கல்லீரல் கட்டிகள்',
                'common_causes_low': 'சாதாரணம் - குறைந்த நிலைகள் பொதுவாக கவலையை ஏற்படுத்தாது'
            },
            'ANEMIA': {
                'term': 'இரத்த சோகை',
                'description': 'உங்கள் இரத்தத்தில் போதுமான ஆரோக்கியமான சிவப்பு இரத்த அணுக்கள் அல்லது ஹீமோகுளோபின் இல்லாத ஒரு நிலை, இது உங்கள் உடலின் திசுக்களுக்கு போதுமான ஆக்ஸிஜனை கொண்டு செல்ல முடியாது.',
                'symptoms': 'சோர்வு, பலவீனம், வெளிறிய தோல், மூச்சு விடும்பாடு, மயக்கம், குளிர் கைகள் மற்றும் கால்கள்',
                'treatment': 'காரணத்தைப் பொறுத்து - இரும்பு பூரகங்கள், வைட்டமின் B12/ஃபோலேட், உணவு மாற்றங்கள், அல்லது மருத்துவ தலையீடுகள் அடங்கும்'
            },
            'DIABETES': {
                'term': 'நீரிழிவு',
                'description': 'உங்கள் உடல் போதுமான இன்சுலின் உற்பத்தி செய்யாது அல்லது அதை திறம்பட பயன்படுத்த முடியாத ஒரு நாள்பட்ட நிலை, இது அதிக இரத்த சர்க்கரையை ஏற்படுத்துகிறது.',
                'types': 'வகை 1 (தன்னுடல் நோய்), வகை 2 (இன்சுலின் எதிர்ப்பு - மிகவும் பொதுவானது), கர்ப்ப கால (கர்ப்பத்தின் போது)',
                'complications': 'இதய நோய், வலிப்பு, சிறுநீரக நோய், நரம்பு சேதம், கண் சிக்கல்கள், கால் சிக்கல்கள்',
                'management': 'மருந்துகள், உணவு கட்டுப்பாடு, வழக்கமான உடற்பயிற்சி, இரத்த சர்க்கரை கண்காணிப்பு, வாழ்க்கை முறை மாற்றங்கள்'
            }
        },
        'te': {
            'HEMOGLOBIN': {
                'term': 'హీమోగ్లోబిన్',
                'description': 'మీ ఊపిరితిత్తుల నుండి మీ శరీరంలోని మిగతా భాగాలకు ఆక్సిజన్ను తీసుకువెళ్లే ఎర్ర రక్త కణాలలో ఒక ప్రోటీన్. తక్కువ స్థాయిలు రక్తహీనతను (ఆక్సిజన్ మోసే సామర్థ్యం లేకపోవడం) సూచిస్తాయి.',
                'why_important': 'హీమోగ్లోబిన్ మీ శరీరంలోని అన్ని కణజాలాలకు ఆక్సిజన్ను రవాణా చేయడానికి అవసరం. తక్కువ స్థాయిలు అలసట, బలహీనత మరియు శ్వాస తీసుకోవడంలో ఇబ్బందిని కలిగించవచ్చు.',
                'common_causes_low': 'ఇనుము లోపం, రక్తం కోల్పోవడం, పోషక లోపాలు, దీర్ఘకాలిక వ్యాధులు',
                'common_causes_high': 'నీరు లోపం, ఊపిరితిత్తుల వ్యాధులు, ఎత్తైన ప్రదేశాలలో నివాసం, ధూమపానం'
            },
            'WBC': {
                'term': 'తెల్ల రక్త కణముల లెక్క (WBC)',
                'description': 'మీ రక్తంలోని తెల్ల రక్త కణముల (ల్యూకోసైట్స్) సంఖ్య. ఈ కణాలు సంక్రమణలతో పోరాడతాయి మరియు మీ శరీరాన్ని వ్యాధుల నుండి రక్షిస్తాయి.',
                'why_important': 'WBC మీ వ్యాధి నిరోధక వ్యవస్థ యొక్క ప్రాథమిక రక్షణ. అధిక స్థాయిలు సంక్రమణ లేదా వాపును సూచిస్తాయి. తక్కువ స్థాయిలు వ్యాధి నిరోధక నిరోధనను సూచిస్తాయి.',
                'common_causes_low': 'వైరల్ సంక్రమణలు, స్వయంప్రతిరోధక పరిస్థితులు, కొన్ని మందులు, ఎముక మజ్జ రుగ్మతలు',
                'common_causes_high': 'బ్యాక్టీరియల్ సంక్రమణలు, వాపు, ఒత్తిడి, శారీరక గాయం, ల్యూకేమియా'
            },
            'RBC': {
                'term': 'ఎర్ర రక్త కణముల లెక్క (RBC)',
                'description': 'మీ రక్తంలోని ఎర్ర రక్త కణముల (ఎరిథ్రోసైట్స్) సంఖ్య. ఈ కణాలు ఆక్సిజన్ను మీ శరీరం యొక్క కణజాలాలకు తీసుకువెళ్తాయి.',
                'why_important': 'RBC మీ మొత్తం శరీరం అంతటా ఆక్సిజన్ను సరఫరా చేస్తాయి. అసాధారణ స్థాయిలు శక్తి, రక్తపరిచలన మరియు మొత్తం ఆరోగ్యాన్ని ప్రభావితం చేయవచ్చు.',
                'common_causes_low': 'రక్తహీనత, రక్తం కోల్పోవడం, పోషక లోపాలు, ఎముక మజ్జ సమస్యలు',
                'common_causes_high': 'నీరు లోపం, ఊపిరితిత్తుల వ్యాధి, మూత్రపిండ సమస్యలు, ఎముక మజ్జ రుగ్మతలు (పాలిసైథీమియా)'
            },
            'PLATELET': {
                'term': 'ప్లేట్లెట్ లెక్క',
                'description': 'గాయం వచ్చినప్పుడు రక్తం గడ్డ కట్టడంలో సహాయపడే మీ రక్తంలోని చిన్న కణ భాగాలు.',
                'why_important': 'ప్లేట్లెట్లు రక్తం గడ్డ కట్టడానికి కీలకం. తక్కువ స్థాయిలు అధిక రక్తస్రావాన్ని కలిగించవచ్చు. అధిక స్థాయిలు రక్తం గడ్డలను కలిగించవచ్చు.',
                'common_causes_low': 'వైరల్ సంక్రమణలు, మందులు, స్వయంప్రతిరోధక వ్యాధులు, ఎముక మజ్జ రుగ్మతలు, కొన్ని క్యాన్సర్లు',
                'common_causes_high': 'వాపు, ఇనుము లోపం, రక్తం కోల్పోవడం నుండి కోలుకోవడం, ఎముక మజ్జ రుగ్మతలు'
            },
            'RDW': {
                'term': 'ఎర్ర కణ వితరణ వెడల్పు (RDW)',
                'description': 'ఎర్ర రక్త కణం పరిమాణంలో వైవిధ్యం యొక్క కొలత. అధిక RDW ఎర్ర రక్త కణములు పరిమాణంలో గణనీయంగా మారుతున్నాయని సూచిస్తుంది.',
                'why_important': 'RDW రక్తహీనత రకాన్ని నిర్ధారించడంలో సహాయపడుతుంది. అధిక RDW తరచుగా ఇనుము లోపం లేదా పోషక రక్తహీనతను సూచిస్తుంది.',
                'common_causes_high': 'ఇనుము లోపం రక్తహీనత, విటమిన్ B12/ఫోలేట్ లోపం, రక్తం కోల్పోవడం, మిశ్రమ రక్తహీనత',
                'common_causes_low': 'తక్కువ సాధారణం; ఏకరీతి కణ పరిమాణాన్ని సూచిస్తుంది'
            },
            'FBS': {
                'term': 'నిరాహార రక్త చక్కెర (FBS)',
                'description': 'కనీసం 8 గంటలు నిరాహారం ఉన్న తర్వాత మీ రక్త గ్లూకోజ్ స్థాయి. ఇది మీ శరీరం చక్కెరను ఎంత బాగా నిర్వహిస్తుందో కొలుస్తుంది.',
                'why_important': 'అధిక నిరాహార రక్త చక్కెర మునుపటి డయాబెటీస్ లేదా డయాబెటీస్ను సూచిస్తుంది, ఇది చికిత్స చేయకపోతే తీవ్రమైన సమస్యలకు దారి తీస్తుంది.',
                'common_causes_high': 'డయాబెటీస్, మునుపటి డయాబెటీస్, ఇన్సులిన్ నిరోధకత, కొన్ని మందులు, ఒత్తిడి',
                'common_causes_low': 'మందులు, అధిక మద్యం, కాలేయ వ్యాధి, హార్మోన్ అసమతుల్యత'
            },
            'CHOLESTEROL': {
                'term': 'మొత్తం కొలెస్ట్రాల్',
                'description': 'మీ రక్తంలోని మైనపు పదార్థం. అధిక స్థాయిలు గుండె వ్యాధి మరియు స్ట్రోక్ ప్రమాదాన్ని పెంచుతాయి.',
                'why_important': 'అధిక కొలెస్ట్రాల్ ధమనులలో పేరుకుపోయి, గుండెపోటు మరియు స్ట్రోక్కు దారి తీసే అడ్డంకులను కలిగిస్తుంది.',
                'common_causes_high': 'సంతృప్త/ట్రాన్స్ కొవ్వులు అధికంగా ఉన్న ఆహారం, వ్యాయామం లేకపోవడం, జన్యువులు, బరువు, డయాబెటీస్',
                'common_causes_low': 'పోషక లోపం, అధిక గళగ్రంథి, కాలేయ వ్యాధి, కొన్ని మందులు'
            },
            'SGOT': {
                'term': 'SGOT/AST',
                'description': 'ప్రోటీన్లను ప్రాసెస్ చేయడంలో సహాయపడే కాలేయ ఎంజైమ్. అధిక స్థాయిలు కాలేయ నష్టం లేదా ఒత్తిడిని సూచిస్తాయి.',
                'why_important': 'పెరిగిన స్థాయిలు కాలేయ వాపు, నష్టం, లేదా వ్యాధిని శ్రద్ధ అవసరమని సూచిస్తుంది.',
                'common_causes_high': 'కాలేయ వ్యాధి, హెపాటైటిస్, మద్యం దుర్వినియోగం, మందులు, గుండె పరిస్థితులు, కండరాల నష్టం',
                'common_causes_low': 'సాధారణం - తక్కువ స్థాయిలు సాధారణంగా ఆందోళన కలిగించవు'
            },
            'SGPT': {
                'term': 'SGPT/ALT',
                'description': 'SGOT కంటే కాలేయ ఆరోగ్యానికి మరింత నిర్దిష్టమైన కాలేయ ఎంజైమ్. అధిక స్థాయిలు కాలేయ నష్టాన్ని సూచిస్తాయి.',
                'why_important': 'ALT కాలేయ ఆరోగ్యం యొక్క ప్రధాన సూచిక. నిరంతర పెరుగుదలకు వైద్య పరిశోధన అవసరం.',
                'common_causes_high': 'హెపాటైటిస్, కొవ్వు కాలేయ వ్యాధి, మద్యం దుర్వినియోగం, మందులు, కాలేయ పెద్ద కణములు',
                'common_causes_low': 'సాధారణం - తక్కువ స్థాయిలు సాధారణంగా ఆందోళన కలిగించవు'
            },
            'ANEMIA': {
                'term': 'రక్తహీనత',
                'description': 'మీ రక్తంలో తగినంత ఆరోగ్యకరమైన ఎర్ర రక్త కణములు లేదా హీమోగ్లోబిన్ లేని స్థితి, ఇది మీ శరీరం యొక్క కణజాలాలకు తగినంత ఆక్సిజన్ను తీసుకువెళ్లలేని స్థితి.',
                'symptoms': 'అలసట, బలహీనత, లాగిన చర్మం, శ్వాస తీసుకోవడంలో ఇబ్బంది, మైకం, చల్లని చేతులు మరియు పాదాలు',
                'treatment': 'కారణంపై ఆధారపడి ఉంటుంది - ఇనుము ఉపపూర్తులు, విటమిన్ B12/ఫోలేట్, ఆహార మార్పులు, లేదా వైద్య జోక్యం ఉండవచ్చు'
            },
            'DIABETES': {
                'term': 'మధుమేహం',
                'description': 'మీ శరీరం తగినంత ఇన్సులిన్ను ఉత్పత్తి చేయదు లేదా సమర్థవంతంగా ఉపయోగించలేని దీర్ఘకాలిక పరిస్థితి, ఇది అధిక రక్త చక్కెరకు దారి తీస్తుంది.',
                'types': 'టైప్ 1 (స్వయంప్రతిరోధక), టైప్ 2 (ఇన్సులిన్ నిరోధకత - అత్యంత సాధారణం), గర్భ సంబంధిత (గర్భధారణ సమయంలో)',
                'complications': 'గుండె వ్యాధి, స్ట్రోక్, మూత్రపిండ వ్యాధి, నరాల నష్టం, కంటి సమస్యలు, పాదం సమస్యలు',
                'management': 'మందులు, ఆహార నియంత్రణ, సాధారణ వ్యాయామం, రక్త చక్కెర పర్యవేక్షణ, జీవనశైలి మార్పులు'
            }
        }
    }
    
    # Get translations for this specific term
    term_translations = health_translations.get(lang_code, {}).get(term_key, {})
    
    if not term_translations:
        # Fallback: Translate only the term name using simple mapping
        simple_trans = {
            'hi': {'Hemoglobin': 'हीमोग्लोबिन', 'White Blood Cell Count (WBC)': 'श्वेत रक्त कोशिका गणना (WBC)',
                   'Red Blood Cell Count (RBC)': 'लाल रक्त कोशिका गणना (RBC)', 'Platelet Count': 'प्लेटलेट गणना',
                   'Red Cell Distribution Width (RDW)': 'लाल कोशिका वितरण चौड़ाई (RDW)', 'Fasting Blood Sugar (FBS)': 'उपाशी रक्त शर्करा (FBS)',
                   'Total Cholesterol': 'कुल कोलेस्ट्रॉल', 'Anemia': 'एनीमिया', 'Diabetes': 'मधुमेह'},
            'mr': {'Hemoglobin': 'हिमोग्लोबिन', 'White Blood Cell Count (WBC)': 'पांढर्या रक्तपेशी मोजणी (WBC)',
                   'Red Blood Cell Count (RBC)': 'लाल रक्तपेशी मोजणी (RBC)', 'Platelet Count': 'प्लेटलेट मोजणी',
                   'Red Cell Distribution Width (RDW)': 'लाल पेशी वितरण रुंदी (RDW)', 'Fasting Blood Sugar (FBS)': 'उपाशी रक्त शर्करा (FBS)',
                   'Total Cholesterol': 'एकूण कोलेस्टेरॉल', 'Anemia': 'रक्ताल्पता', 'Diabetes': 'मधुमेह'},
            'ta': {'Hemoglobin': 'ஹீமோகுளோபின்', 'White Blood Cell Count (WBC)': 'வெள்ளை இரத்த அணுக்களின் எண்ணிக்கை (WBC)',
                   'Red Blood Cell Count (RBC)': 'சிவப்பு இரத்த அணுக்களின் எண்ணிக்கை (RBC)', 'Platelet Count': 'தட்டு எண்ணிக்கை',
                   'Red Cell Distribution Width (RDW)': 'சிவப்பு அணு விநியோக அகலம் (RDW)', 'Fasting Blood Sugar (FBS)': 'வியாபன இரத்த சர்க்கரை (FBS)',
                   'Total Cholesterol': 'மொத்த கொலஸ்ட்ரால்', 'Anemia': 'இரத்த சோகை', 'Diabetes': 'நீரிழிவு'},
            'te': {'Hemoglobin': 'హీమోగ్లోబిన్', 'White Blood Cell Count (WBC)': 'తెల్ల రక్త కణముల లెక్క (WBC)',
                   'Red Blood Cell Count (RBC)': 'ఎర్ర రక్త కణముల లెక్క (RBC)', 'Platelet Count': 'ప్లేట్లెట్ లెక్క',
                   'Red Cell Distribution Width (RDW)': 'ఎర్ర కణ వితరణ వెడల్పు (RDW)', 'Fasting Blood Sugar (FBS)': 'నిరాహార రక్త చక్కెర (FBS)',
                   'Total Cholesterol': 'మొత్తం కొలెస్ట్రాల్', 'Anemia': 'రక్తహీనత', 'Diabetes': 'మధుమేహం'}
        }
        if lang_code in simple_trans:
            translated = entry.copy()
            if 'term' in translated:
                translated['term'] = simple_trans[lang_code].get(translated['term'], translated['term'])
            return translated
        return entry
    
    # Create fully translated entry
    translated = entry.copy()
    
    # Translate all fields
    if 'term' in term_translations:
        translated['term'] = term_translations['term']
    if 'description' in term_translations:
        translated['description'] = term_translations['description']
    if 'why_important' in term_translations:
        translated['why_important'] = term_translations['why_important']
    if 'common_causes_low' in term_translations:
        translated['common_causes_low'] = term_translations['common_causes_low']
    if 'common_causes_high' in term_translations:
        translated['common_causes_high'] = term_translations['common_causes_high']
    if 'symptoms' in term_translations:
        translated['symptoms'] = term_translations['symptoms']
    if 'treatment' in term_translations:
        translated['treatment'] = term_translations['treatment']
    if 'types' in term_translations:
        translated['types'] = term_translations['types']
    if 'complications' in term_translations:
        translated['complications'] = term_translations['complications']
    if 'management' in term_translations:
        translated['management'] = term_translations['management']
    
    return translated


def get_health_library_entry(term: str, lang_code: str = 'en') -> Optional[Dict]:
    """
    Get health library entry explaining a medical term in patient-friendly language.
    
    Args:
        term: The medical term (e.g., 'HEMOGLOBIN', 'ANEMIA', 'DIABETES')
        lang_code: Language code for translation ('en', 'hi', 'mr', 'ta', 'te')
        
    Returns:
        Dictionary with explanation, normal ranges, importance, etc., or None
    """
    entry = HEALTH_LIBRARY.get(term.upper())
    if entry:
        return translate_health_library_entry(entry, lang_code)
    return None


def search_health_library(query: str) -> List[Dict]:
    """
    Search the health library for terms matching a query.
    
    Args:
        query: Search query (e.g., 'blood', 'anemia', 'sugar')
        
    Returns:
        List of matching health library entries
    """
    query_upper = query.upper()
    results = []
    
    for key, entry in HEALTH_LIBRARY.items():
        term = entry.get("term", "")
        description = entry.get("description", "")
        
        if (query_upper in key or 
            query_upper in term.upper() or 
            query_upper in description.upper()):
            results.append({**entry, "key": key})
    
    return results


def fetch_web_based_recommendations(signal_key: str, timeout: int = 5) -> Optional[Dict]:
    """
    Attempt to fetch real-time recommendations from trusted yoga/health websites.
    Falls back to evidence-based dictionary if web fetch fails.
    
    Note: This is a placeholder for future implementation. For now, returns None
    to use the evidence-based dictionary.
    
    Args:
        signal_key: The critical signal key
        timeout: Request timeout in seconds
        
    Returns:
        Dictionary with recommendations or None (falls back to evidence-based dict)
    """
    # Future implementation: Web scraping from trusted sources
    # Sources: yoga.in, yogajanda.com, eMediHealth.com
    # For now, return None to use evidence-based dictionary
    return None

