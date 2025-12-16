"""
Emergency Action Plan Generator
When critical values are detected, generates step-by-step immediate action plans
with prioritized actions, urgency levels, and guidance.
"""
from typing import Dict, List, Optional

# Emergency action plan templates
EMERGENCY_PLANS = {
    "high_wbc": {
        "condition": "High White Blood Cell Count (WBC)",
        "severity": "medium_high",
        "do_now": [
            "Call your doctor's office immediately to report the elevated WBC",
            "Note your current symptoms (fever, pain, fatigue, any signs of infection)",
            "Have your complete report ready to share with healthcare provider"
        ],
        "do_today": [
            "Schedule an urgent appointment with your doctor (within 24 hours if symptomatic)",
            "Avoid crowded places to reduce risk of additional infections",
            "Get adequate rest and stay well-hydrated",
            "Monitor your temperature 2-3 times daily"
        ],
        "do_this_week": [
            "Follow up with your doctor as recommended",
            "Complete any additional tests your doctor recommends",
            "Track any new or worsening symptoms",
            "Prepare questions for your doctor about treatment options"
        ],
        "go_to_er_if": [
            "Temperature is above 101°F (38.3°C) and not responding to medication",
            "Severe pain, especially in chest or abdomen",
            "Difficulty breathing or shortness of breath",
            "Confusion, dizziness, or loss of consciousness",
            "Signs of severe infection (high fever with chills, rapid heart rate)"
        ],
        "what_to_tell_doctor": "I have an elevated WBC count of [VALUE]. [SYMPTOMS if any]. The report shows [ADDITIONAL_FINDINGS]. This has been going on for [DURATION if known].",
        "what_not_to_do": [
            "Do not ignore the elevated WBC, especially if you have symptoms",
            "Do not self-medicate with antibiotics without doctor's prescription",
            "Do not delay seeking medical attention if symptoms worsen"
        ],
        "additional_info": "Elevated WBC usually indicates infection or inflammation. The differential count (neutrophils vs lymphocytes) helps determine if it's bacterial or viral."
    },
    "low_wbc": {
        "condition": "Low White Blood Cell Count (WBC)",
        "severity": "high",
        "do_now": [
            "Contact your doctor immediately - low WBC increases infection risk",
            "Avoid contact with people who are sick",
            "Practice strict hand hygiene",
            "Have your complete report ready"
        ],
        "do_today": [
            "Schedule an urgent appointment with your doctor (within 24 hours)",
            "Avoid crowded places and public gatherings",
            "Monitor for any signs of infection (fever, sore throat, skin infections)",
            "Check your temperature twice daily"
        ],
        "do_this_week": [
            "Complete any tests your doctor recommends (bone marrow test may be needed if very low)",
            "Discuss potential causes with your doctor (medications, infections, nutritional deficiencies)",
            "Follow your doctor's recommendations for monitoring"
        ],
        "go_to_er_if": [
            "Fever above 100.4°F (38°C)",
            "Signs of infection (redness, warmth, swelling, pus)",
            "Severe fatigue or weakness",
            "Unexplained bruising or bleeding"
        ],
        "what_to_tell_doctor": "I have a low WBC count of [VALUE]. I'm currently [SYMPTOMS]. The count has been low for [DURATION if known]. I'm taking these medications: [LIST].",
        "what_not_to_do": [
            "Do not ignore fever or signs of infection - seek immediate care",
            "Do not stop any medications without doctor's advice",
            "Do not delay medical consultation"
        ],
        "additional_info": "Low WBC (leukopenia) makes you more susceptible to infections. It can be caused by medications, infections, nutritional deficiencies, or bone marrow issues."
    },
    "low_hemoglobin": {
        "condition": "Low Hemoglobin (Anemia)",
        "severity": "medium",
        "do_now": [
            "Contact your doctor to discuss the low hemoglobin level",
            "Note any symptoms: fatigue, weakness, shortness of breath, dizziness, pale skin",
            "Have your complete report ready"
        ],
        "do_today": [
            "Schedule an appointment with your doctor (within 1 week)",
            "Start eating iron-rich foods (spinach, lentils, lean meats if applicable)",
            "Avoid consuming tea/coffee with meals (reduces iron absorption)",
            "Ensure adequate rest"
        ],
        "do_this_week": [
            "Complete additional tests your doctor recommends (Iron Profile, B12, Folate)",
            "Discuss treatment options with your doctor",
            "Implement dietary changes as recommended",
            "Follow up as advised"
        ],
        "go_to_er_if": [
            "Severe shortness of breath or difficulty breathing",
            "Chest pain or rapid heart rate",
            "Extreme fatigue preventing normal activities",
            "Fainting or near-fainting episodes",
            "Severe dizziness when standing"
        ],
        "what_to_tell_doctor": "My hemoglobin is [VALUE] g/dL. I've been experiencing [SYMPTOMS] for [DURATION]. I have [DIETARY_RESTRICTIONS if any]. I'm taking [MEDICATIONS/SUPPLEMENTS].",
        "what_not_to_do": [
            "Do not start iron supplements without doctor's guidance (can be harmful if not needed)",
            "Do not ignore if symptoms are severe",
            "Do not delay medical consultation if symptoms worsen"
        ],
        "additional_info": "Low hemoglobin (anemia) has many causes. Iron deficiency is common, but B12 deficiency, bleeding, or chronic diseases can also cause it. The type of anemia determines treatment."
    },
    "low_platelet": {
        "condition": "Low Platelet Count",
        "severity": "high",
        "do_now": [
            "Contact your doctor immediately, especially if platelet count is below 50,000",
            "Avoid activities that could cause injury or bleeding",
            "Note any unusual bleeding or bruising",
            "Have your complete report ready"
        ],
        "do_today": [
            "Schedule an urgent appointment with your doctor (immediate if < 50,000, otherwise within 24-48 hours)",
            "Avoid aspirin, NSAIDs, and blood thinners unless prescribed",
            "Be careful with sharp objects and avoid contact sports",
            "Monitor for signs of bleeding (nosebleeds, gum bleeding, unusual bruising)"
        ],
        "do_this_week": [
            "Complete coagulation tests your doctor recommends",
            "Discuss potential causes with your doctor",
            "Follow treatment plan as prescribed",
            "Report any new bleeding episodes immediately"
        ],
        "go_to_er_if": [
            "Uncontrolled bleeding from any site",
            "Large bruises appearing without injury",
            "Blood in urine or stool",
            "Severe nosebleeds that don't stop",
            "Head injury (even minor) - increased bleeding risk",
            "Platelet count below 20,000 (severe risk)"
        ],
        "what_to_tell_doctor": "My platelet count is [VALUE]/cu.mm. I have [BLEEDING_SYMPTOMS if any]. This has been [DURATION]. I'm taking [MEDICATIONS].",
        "what_not_to_do": [
            "Do not take aspirin or NSAIDs without doctor's approval",
            "Do not engage in contact sports or risky activities",
            "Do not ignore signs of bleeding",
            "Do not delay medical consultation"
        ],
        "additional_info": "Low platelets (thrombocytopenia) can cause bleeding. Causes include medications, immune disorders, infections, or bone marrow issues. Severe cases require immediate medical attention."
    },
    "high_glucose": {
        "condition": "High Fasting Blood Sugar (FBS)",
        "severity": "medium",
        "do_now": [
            "Contact your doctor to discuss the elevated blood sugar",
            "Note any symptoms: increased thirst, frequent urination, fatigue, blurred vision",
            "Have your complete report ready"
        ],
        "do_today": [
            "Schedule an appointment with your doctor (within 1 week)",
            "Start monitoring your diet - reduce sugar and refined carbohydrates",
            "Begin light physical activity if not already active (with doctor's approval)",
            "Stay well-hydrated with water"
        ],
        "do_this_week": [
            "Complete HbA1c test as recommended by your doctor",
            "Meet with a nutritionist or diabetes educator if available",
            "Start a food diary to track meals and blood sugar patterns",
            "Discuss treatment plan with your doctor"
        ],
        "go_to_er_if": [
            "Blood sugar is above 300 mg/dL with symptoms",
            "Severe dehydration or inability to keep fluids down",
            "Confusion, fruity-smelling breath, or rapid breathing",
            "Signs of diabetic ketoacidosis (seek immediate care)"
        ],
        "what_to_tell_doctor": "My fasting blood sugar is [VALUE] mg/dL. I've been experiencing [SYMPTOMS]. My family history includes [DIABETES_HISTORY if any]. I'm currently [ACTIVE/SEDENTARY].",
        "what_not_to_do": [
            "Do not start diabetes medications without doctor's prescription",
            "Do not make extreme dietary changes without guidance",
            "Do not ignore if symptoms are severe",
            "Do not delay follow-up testing"
        ],
        "additional_info": "Elevated fasting blood sugar may indicate prediabetes or diabetes. HbA1c test confirms diagnosis. Early intervention with diet, exercise, and medication can prevent complications."
    },
    "high_cholesterol": {
        "condition": "High Total Cholesterol",
        "severity": "low_medium",
        "do_now": [
            "Contact your doctor to discuss cholesterol management",
            "Have your complete lipid profile ready (LDL, HDL, Triglycerides if available)",
            "Note your family history of heart disease"
        ],
        "do_today": [
            "Schedule an appointment with your doctor (within 2 weeks)",
            "Start reducing saturated and trans fats in your diet",
            "Begin or increase regular physical activity",
            "Review your current diet"
        ],
        "do_this_week": [
            "Get a complete lipid profile (LDL, HDL, Triglycerides) as recommended",
            "Meet with a nutritionist for dietary guidance",
            "Set realistic goals for cholesterol reduction",
            "Discuss treatment options with your doctor (lifestyle vs medication)"
        ],
        "go_to_er_if": [
            "Chest pain or pressure",
            "Severe shortness of breath",
            "Signs of heart attack or stroke",
            "These symptoms are NOT directly related to high cholesterol alone"
        ],
        "what_to_tell_doctor": "My total cholesterol is [VALUE] mg/dL. My complete lipid profile shows [LDL/HDL/TRIGLYCERIDES if available]. I have [FAMILY_HISTORY]. I'm currently [ACTIVE/SEDENTARY] and eat [DIET_TYPE].",
        "what_not_to_do": [
            "Do not panic - high cholesterol is manageable with lifestyle changes and/or medication",
            "Do not start cholesterol-lowering medications without doctor's prescription",
            "Do not make extreme dietary changes without guidance",
            "Do not ignore follow-up testing"
        ],
        "additional_info": "High cholesterol increases cardiovascular risk. Treatment depends on LDL levels, HDL levels, and overall cardiovascular risk. Lifestyle changes are first-line treatment, medications may be needed."
    },
    "high_liver_enzymes": {
        "condition": "High Liver Enzymes (SGOT/SGPT)",
        "severity": "medium",
        "do_now": [
            "Contact your doctor to discuss elevated liver enzymes",
            "Note any symptoms: abdominal pain, jaundice (yellowing), fatigue, nausea",
            "Have your complete liver function panel ready"
        ],
        "do_today": [
            "Schedule an appointment with your doctor (within 1 week)",
            "Avoid alcohol completely",
            "Review your medications and supplements with your doctor",
            "Avoid over-the-counter medications that can affect the liver (Tylenol, etc.)"
        ],
        "do_this_week": [
            "Complete additional liver function tests as recommended",
            "Discuss potential causes with your doctor (medications, viral hepatitis, fatty liver)",
            "Start implementing liver-friendly diet (reduce processed foods, increase vegetables)",
            "Follow up as recommended"
        ],
        "go_to_er_if": [
            "Severe abdominal pain",
            "Yellowing of skin or eyes (jaundice)",
            "Severe nausea or vomiting",
            "Confusion or altered mental state",
            "Dark urine and pale stools"
        ],
        "what_to_tell_doctor": "My liver enzymes are elevated: SGOT [VALUE] U/L, SGPT [VALUE] U/L. I'm experiencing [SYMPTOMS]. I'm taking [MEDICATIONS/SUPPLEMENTS]. I drink [ALCOHOL_CONSUMPTION].",
        "what_not_to_do": [
            "Do not consume alcohol",
            "Do not take medications like Tylenol without doctor's approval",
            "Do not ignore if enzymes are very high (>3x normal)",
            "Do not delay medical consultation"
        ],
        "additional_info": "Elevated liver enzymes can indicate liver inflammation or damage. Causes include medications, viral hepatitis, fatty liver disease, alcohol, or other conditions. Further testing determines the cause."
    }
}

def generate_emergency_action_plan(critical_signals: List[Dict], report_data: Dict[str, str], lang_code: str = 'en') -> Optional[Dict]:
    """
    Generates an emergency action plan for the most critical signal.
    Returns the plan in the specified language.
    
    Args:
        critical_signals: List of critical signal dictionaries
        report_data: Dictionary of test_name -> value_with_unit
        lang_code: Language code for translation
        
    Returns:
        Dictionary with action plan details, or None if no critical signals
    """
    if not critical_signals or len(critical_signals) == 0:
        return None
    
    # Get the most critical signal (prioritize high severity)
    # Priority: low_platelet > low_wbc > high_wbc > low_hemoglobin > high_glucose > high_cholesterol > high_liver
    severity_order = {
        "low_platelet": 0,
        "low_wbc": 1,
        "high_wbc": 2,
        "low_hemoglobin": 3,
        "high_glucose": 4,
        "high_cholesterol": 5,
        "high_liver_enzymes": 6
    }
    
    # Map signal keys to plan keys
    signal_to_plan = {
        "low_wbc": "low_wbc",
        "high_wbc": "high_wbc",
        "low_hemoglobin": "low_hemoglobin",
        "low_platelet": "low_platelet",
        "high_glucose": "high_glucose",
        "high_cholesterol": "high_cholesterol",
        "high_liver_enzymes": "high_liver_enzymes"
    }
    
    # Find the most critical signal
    selected_signal = None
    selected_plan_key = None
    lowest_severity = 100
    
    for signal in critical_signals:
        signal_key = signal.get('key', '')
        plan_key = signal_to_plan.get(signal_key)
        if plan_key and plan_key in EMERGENCY_PLANS:
            severity = severity_order.get(plan_key, 100)
            if severity < lowest_severity:
                lowest_severity = severity
                selected_signal = signal
                selected_plan_key = plan_key
    
    if not selected_plan_key or selected_plan_key not in EMERGENCY_PLANS:
        return None
    
    plan_template = EMERGENCY_PLANS[selected_plan_key]
    
    # Replace placeholders in the template
    signal_value = selected_signal.get('value', '[VALUE]')
    
    # Translate the plan if language is not English
    if lang_code != 'en':
        plan_template = translate_emergency_plan(plan_template, lang_code)
    
    # Build the action plan
    action_plan = {
        "condition": plan_template["condition"],
        "severity": plan_template["severity"],
        "triggered_by": selected_signal.get('signal', ''),
        "triggered_value": signal_value,
        "do_now": plan_template["do_now"],
        "do_today": plan_template["do_today"],
        "do_this_week": plan_template["do_this_week"],
        "go_to_er_if": plan_template["go_to_er_if"],
        "what_to_tell_doctor": plan_template["what_to_tell_doctor"].replace('[VALUE]', signal_value),
        "what_not_to_do": plan_template["what_not_to_do"],
        "additional_info": plan_template["additional_info"]
    }
    
    return action_plan

def translate_emergency_plan(plan: Dict, lang_code: str) -> Dict:
    """
    Translates emergency plan content to the specified language.
    
    Args:
        plan: Emergency plan dictionary with English content
        lang_code: Target language code (hi, mr, ta, te)
        
    Returns:
        Translated emergency plan dictionary
    """
    if lang_code == 'en':
        return plan
    
    # Translation dictionaries for emergency plans
    translations = {
        "hi": {
            # Conditions
            "High White Blood Cell Count (WBC)": "उच्च श्वेत रक्त कोशिका गणना (WBC)",
            "Low White Blood Cell Count (WBC)": "कम श्वेत रक्त कोशिका गणना (WBC)",
            "Low Hemoglobin (Anemia)": "कम हीमोग्लोबिन (एनीमिया)",
            "Low Platelet Count": "कम प्लेटलेट गणना",
            "High Fasting Blood Sugar (FBS)": "उच्च उपवास रक्त शर्करा (FBS)",
            "High Total Cholesterol": "उच्च कुल कोलेस्ट्रॉल",
            "High Liver Enzymes (SGOT/SGPT)": "उच्च यकृत एंजाइम (SGOT/SGPT)",
            
            # Low Hemoglobin plan
            "Contact your doctor to discuss the low hemoglobin level": "कम हीमोग्लोबिन स्तर पर चर्चा करने के लिए अपने डॉक्टर से संपर्क करें",
            "Note any symptoms: fatigue, weakness, shortness of breath, dizziness, pale skin": "किसी भी लक्षण को नोट करें: थकान, कमजोरी, सांस की तकलीफ, चक्कर आना, पीली त्वचा",
            "Have your complete report ready": "अपनी पूरी रिपोर्ट तैयार रखें",
            "Schedule an appointment with your doctor (within 1 week)": "अपने डॉक्टर से एक सप्ताह के भीतर अपॉइंटमेंट लें",
            "Start eating iron-rich foods (spinach, lentils, lean meats if applicable)": "आयरन से भरपूर खाद्य पदार्थ खाना शुरू करें (पालक, दालें, दुबला मांस यदि लागू हो)",
            "Avoid consuming tea/coffee with meals (reduces iron absorption)": "भोजन के साथ चाय/कॉफी के सेवन से बचें (आयरन अवशोषण कम करता है)",
            "Ensure adequate rest": "पर्याप्त आराम सुनिश्चित करें",
            "Complete additional tests your doctor recommends (Iron Profile, B12, Folate)": "अपने डॉक्टर द्वारा सुझाए गए अतिरिक्त टेस्ट पूरे करें (आयरन प्रोफाइल, B12, फोलेट)",
            "Discuss treatment options with your doctor": "अपने डॉक्टर से उपचार के विकल्पों पर चर्चा करें",
            "Implement dietary changes as recommended": "सुझाव के अनुसार आहार संबंधी परिवर्तन लागू करें",
            "Follow up as advised": "सलाह के अनुसार फॉलो-अप करें",
            "Severe shortness of breath or difficulty breathing": "सांस लेने में गंभीर तकलीफ या सांस की कमी",
            "Chest pain or rapid heart rate": "सीने में दर्द या तेज़ दिल की धड़कन",
            "Extreme fatigue preventing normal activities": "सामान्य गतिविधियों को रोकने वाली चरम थकान",
            "Fainting or near-fainting episodes": "बेहोशी या लगभग बेहोशी के एपिसोड",
            "Severe dizziness when standing": "खड़े होने पर गंभीर चक्कर आना",
            "My hemoglobin is [VALUE] g/dL. I've been experiencing [SYMPTOMS] for [DURATION]. I have [DIETARY_RESTRICTIONS if any]. I'm taking [MEDICATIONS/SUPPLEMENTS].": "मेरा हीमोग्लोबिन [VALUE] g/dL है। मुझे [DURATION] से [SYMPTOMS] का अनुभव हो रहा है। मेरे पास [DIETARY_RESTRICTIONS यदि कोई] हैं। मैं [MEDICATIONS/SUPPLEMENTS] ले रहा हूं।",
            "Do not start iron supplements without doctor's guidance (can be harmful if not needed)": "डॉक्टर के मार्गदर्शन के बिना आयरन सप्लीमेंट शुरू न करें (यदि आवश्यक न हो तो हानिकारक हो सकता है)",
            "Do not ignore if symptoms are severe": "यदि लक्षण गंभीर हैं तो इन्हें नज़रअंदाज़ न करें",
            "Do not delay medical consultation if symptoms worsen": "यदि लक्षण बिगड़ते हैं तो चिकित्सा परामर्श में देरी न करें",
            "Low hemoglobin (anemia) has many causes. Iron deficiency is common, but B12 deficiency, bleeding, or chronic diseases can also cause it. The type of anemia determines treatment.": "कम हीमोग्लोबिन (एनीमिया) के कई कारण होते हैं। आयरन की कमी आम है, लेकिन B12 की कमी, रक्तस्राव, या पुरानी बीमारियां भी इसका कारण बन सकती हैं। एनीमिया का प्रकार उपचार निर्धारित करता है।",
            
            # High WBC plan
            "Call your doctor's office immediately to report the elevated WBC": "उच्च WBC की रिपोर्ट करने के लिए तुरंत अपने डॉक्टर के कार्यालय को कॉल करें",
            "Note your current symptoms (fever, pain, fatigue, any signs of infection)": "अपने वर्तमान लक्षणों को नोट करें (बुखार, दर्द, थकान, संक्रमण के कोई संकेत)",
            "Have your complete report ready to share with healthcare provider": "अपनी पूरी रिपोर्ट स्वास्थ्य सेवा प्रदाता के साथ साझा करने के लिए तैयार रखें",
            "Schedule an urgent appointment with your doctor (within 24 hours if symptomatic)": "अपने डॉक्टर के साथ एक तत्काल अपॉइंटमेंट निर्धारित करें (लक्षण वाले मामलों में 24 घंटे के भीतर)",
            "Avoid crowded places to reduce risk of additional infections": "अतिरिक्त संक्रमण के जोखिम को कम करने के लिए भीड़-भाड़ वाली जगहों से बचें",
            "Get adequate rest and stay well-hydrated": "पर्याप्त आराम करें और अच्छी तरह हाइड्रेटेड रहें",
            "Monitor your temperature 2-3 times daily": "अपने तापमान की दैनिक 2-3 बार निगरानी करें",
            "Follow up with your doctor as recommended": "अपने डॉक्टर की सलाह के अनुसार फॉलो-अप करें",
            "Complete any additional tests your doctor recommends": "अपने डॉक्टर द्वारा सुझाए गए किसी भी अतिरिक्त परीक्षणों को पूरा करें",
            "Track any new or worsening symptoms": "किसी भी नए या बिगड़ते लक्षणों को ट्रैक करें",
            "Prepare questions for your doctor about treatment options": "उपचार के विकल्पों के बारे में अपने डॉक्टर के लिए प्रश्न तैयार करें",
            "Temperature is above 101°F (38.3°C) and not responding to medication": "तापमान 101°F (38.3°C) से ऊपर है और दवा पर प्रतिक्रिया नहीं कर रहा",
            "Severe pain, especially in chest or abdomen": "गंभीर दर्द, विशेष रूप से छाती या पेट में",
            "Difficulty breathing or shortness of breath": "सांस लेने में कठिनाई या सांस की तकलीफ",
            "Confusion, dizziness, or loss of consciousness": "भ्रम, चक्कर आना, या चेतना की हानि",
            "Signs of severe infection (high fever with chills, rapid heart rate)": "गंभीर संक्रमण के संकेत (ठंड के साथ तेज बुखार, तेज दिल की धड़कन)",
            "I have an elevated WBC count of [VALUE]. [SYMPTOMS if any]. The report shows [ADDITIONAL_FINDINGS]. This has been going on for [DURATION if known].": "मेरा WBC काउंट [VALUE] बढ़ा हुआ है। [SYMPTOMS यदि कोई]। रिपोर्ट [ADDITIONAL_FINDINGS] दिखाती है। यह [DURATION यदि ज्ञात] से चल रहा है।",
            "Do not ignore the elevated WBC, especially if you have symptoms": "उच्च WBC को नज़रअंदाज़ न करें, खासकर यदि आपके पास लक्षण हैं",
            "Do not self-medicate with antibiotics without doctor's prescription": "डॉक्टर के नुस्खे के बिना एंटीबायोटिक्स से स्व-दवा न करें",
            "Do not delay seeking medical attention if symptoms worsen": "यदि लक्षण बिगड़ते हैं तो चिकित्सा ध्यान देने में देरी न करें",
            "Elevated WBC usually indicates infection or inflammation. The differential count (neutrophils vs lymphocytes) helps determine if it's bacterial or viral.": "उच्च WBC आमतौर पर संक्रमण या सूजन को दर्शाता है। विभेदक गणना (न्यूट्रोफिल बनाम लिम्फोसाइट्स) यह निर्धारित करने में मदद करती है कि यह बैक्टीरियल है या वायरल।",
            
            # Low Platelet plan
            "Contact your doctor immediately, especially if platelet count is below 50,000": "अपने डॉक्टर से तुरंत संपर्क करें, खासकर यदि प्लेटलेट काउंट 50,000 से नीचे है",
            "Avoid activities that could cause injury or bleeding": "उन गतिविधियों से बचें जो चोट या रक्तस्राव का कारण बन सकती हैं",
            "Note any unusual bleeding or bruising": "किसी भी असामान्य रक्तस्राव या चोट लगने को नोट करें",
            "Schedule an urgent appointment with your doctor (immediate if < 50,000, otherwise within 24-48 hours)": "अपने डॉक्टर के साथ एक तत्काल अपॉइंटमेंट निर्धारित करें (< 50,000 होने पर तुरंत, अन्यथा 24-48 घंटे के भीतर)",
            "Avoid aspirin, NSAIDs, and blood thinners unless prescribed": "एस्पिरिन, NSAIDs, और खून पतला करने वाली दवाओं से बचें जब तक कि निर्धारित न हो",
            "Be careful with sharp objects and avoid contact sports": "तीक्ष्ण वस्तुओं से सावधान रहें और संपर्क खेलों से बचें",
            "Monitor for signs of bleeding (nosebleeds, gum bleeding, unusual bruising)": "रक्तस्राव के संकेतों की निगरानी करें (नाक से खून बहना, मसूड़ों से खून बहना, असामान्य चोट लगना)",
            "Complete coagulation tests your doctor recommends": "अपने डॉक्टर द्वारा सुझाए गए जमावट परीक्षण पूरे करें",
            "Discuss potential causes with your doctor": "अपने डॉक्टर के साथ संभावित कारणों पर चर्चा करें",
            "Follow treatment plan as prescribed": "निर्धारित उपचार योजना का पालन करें",
            "Report any new bleeding episodes immediately": "किसी भी नए रक्तस्राव एपिसोड की तुरंत रिपोर्ट करें",
            "Uncontrolled bleeding from any site": "किसी भी साइट से अनियंत्रित रक्तस्राव",
            "Large bruises appearing without injury": "चोट के बिना बड़े घाव दिखना",
            "Blood in urine or stool": "मूत्र या मल में खून",
            "Severe nosebleeds that don't stop": "गंभीर नकसीर जो रुकती नहीं",
            "Head injury (even minor) - increased bleeding risk": "सिर की चोट (यहां तक कि मामूली) - रक्तस्राव का बढ़ा जोखिम",
            "Platelet count below 20,000 (severe risk)": "प्लेटलेट काउंट 20,000 से नीचे (गंभीर जोखिम)",
            "My platelet count is [VALUE]/cu.mm. I have [BLEEDING_SYMPTOMS if any]. This has been [DURATION]. I'm taking [MEDICATIONS].": "मेरा प्लेटलेट काउंट [VALUE]/cu.mm है। मेरे पास [BLEEDING_SYMPTOMS यदि कोई] हैं। यह [DURATION] से है। मैं [MEDICATIONS] ले रहा हूं।",
            "Do not take aspirin or NSAIDs without doctor's approval": "डॉक्टर की अनुमति के बिना एस्पिरिन या NSAIDs न लें",
            "Do not engage in contact sports or risky activities": "संपर्क खेलों या जोखिम भरी गतिविधियों में शामिल न हों",
            "Do not ignore signs of bleeding": "रक्तस्राव के संकेतों को नज़रअंदाज़ न करें",
            "Low platelets (thrombocytopenia) can cause bleeding. Causes include medications, immune disorders, infections, or bone marrow issues. Severe cases require immediate medical attention.": "कम प्लेटलेट (थ्रोम्बोसाइटोपेनिया) रक्तस्राव का कारण बन सकता है। कारणों में दवाएं, प्रतिरक्षा विकार, संक्रमण, या अस्थि मज्जा के मुद्दे शामिल हैं। गंभीर मामलों में तत्काल चिकित्सा ध्यान देने की आवश्यकता होती है।",
            
            # High Glucose plan
            "Contact your doctor to discuss the elevated blood sugar": "उच्च रक्त शर्करा पर चर्चा करने के लिए अपने डॉक्टर से संपर्क करें",
            "Note any symptoms: increased thirst, frequent urination, fatigue, blurred vision": "किसी भी लक्षण को नोट करें: प्यास बढ़ना, बार-बार पेशाब आना, थकान, धुंधली दृष्टि",
            "Start monitoring your diet - reduce sugar and refined carbohydrates": "अपने आहार की निगरानी शुरू करें - चीनी और परिष्कृत कार्बोहाइड्रेट कम करें",
            "Begin light physical activity if not already active (with doctor's approval)": "यदि पहले से सक्रिय नहीं हैं तो हल्की शारीरिक गतिविधि शुरू करें (डॉक्टर की अनुमति के साथ)",
            "Stay well-hydrated with water": "पानी के साथ अच्छी तरह हाइड्रेटेड रहें",
            "Complete HbA1c test as recommended by your doctor": "अपने डॉक्टर द्वारा सुझाए गए अनुसार HbA1c परीक्षण पूरा करें",
            "Meet with a nutritionist or diabetes educator if available": "यदि उपलब्ध हो तो पोषण विशेषज्ञ या मधुमेह शिक्षक से मिलें",
            "Start a food diary to track meals and blood sugar patterns": "भोजन और रक्त शर्करा पैटर्न को ट्रैक करने के लिए एक भोजन डायरी शुरू करें",
            "Blood sugar is above 300 mg/dL with symptoms": "लक्षणों के साथ रक्त शर्करा 300 mg/dL से ऊपर",
            "Severe dehydration or inability to keep fluids down": "गंभीर निर्जलीकरण या तरल पदार्थ को नीचे रखने में असमर्थता",
            "Confusion, fruity-smelling breath, or rapid breathing": "भ्रम, फलों की गंध वाली सांस, या तेज सांस लेना",
            "Signs of diabetic ketoacidosis (seek immediate care)": "मधुमेह कीटोएसिडोसिस के संकेत (तुरंत देखभाल लें)",
            "My fasting blood sugar is [VALUE] mg/dL. I've been experiencing [SYMPTOMS]. My family history includes [DIABETES_HISTORY if any]. I'm currently [ACTIVE/SEDENTARY].": "मेरी उपवास रक्त शर्करा [VALUE] mg/dL है। मैं [SYMPTOMS] का अनुभव कर रहा हूं। मेरे पारिवारिक इतिहास में [DIABETES_HISTORY यदि कोई] शामिल है। मैं वर्तमान में [ACTIVE/SEDENTARY] हूं।",
            "Do not start diabetes medications without doctor's prescription": "डॉक्टर के नुस्खे के बिना मधुमेह की दवाएं शुरू न करें",
            "Do not make extreme dietary changes without guidance": "मार्गदर्शन के बिना चरम आहार परिवर्तन न करें",
            "Do not delay follow-up testing": "फॉलो-अप परीक्षण में देरी न करें",
            "Elevated fasting blood sugar may indicate prediabetes or diabetes. HbA1c test confirms diagnosis. Early intervention with diet, exercise, and medication can prevent complications.": "उच्च उपवास रक्त शर्करा प्रीडायबिटीज या मधुमेह का संकेत दे सकता है। HbA1c परीक्षण निदान की पुष्टि करता है। आहार, व्यायाम और दवा के साथ शीघ्र हस्तक्षेप जटिलताओं को रोक सकता है।",
        },
        "mr": {
            # Conditions
            "High White Blood Cell Count (WBC)": "उच्च पांढर्या रक्तपेशी मोजणी (WBC)",
            "Low White Blood Cell Count (WBC)": "कमी पांढर्या रक्तपेशी मोजणी (WBC)",
            "Low Hemoglobin (Anemia)": "कमी हेमोग्लोबिन (रक्तक्षय)",
            "Low Platelet Count": "कमी प्लेटलेट मोजणी",
            "High Fasting Blood Sugar (FBS)": "उच्च उपवास रक्त शर्करा (FBS)",
            "High Total Cholesterol": "उच्च एकूण कोलेस्टेरॉल",
            "High Liver Enzymes (SGOT/SGPT)": "उच्च यकृत एंजाइम (SGOT/SGPT)",
            
            # Low Hemoglobin plan
            "Contact your doctor to discuss the low hemoglobin level": "कमी हेमोग्लोबिन पातळीवर चर्चा करण्यासाठी तुमच्या डॉक्टरांशी संपर्क साधा",
            "Note any symptoms: fatigue, weakness, shortness of breath, dizziness, pale skin": "कोणतीही लक्षणे लक्षात घ्या: थकवा, कमकुवतपणा, श्वासक्रियेची त्रासदायकता, चक्कर येणे, फिकट त्वचा",
            "Have your complete report ready": "तुमची पूर्ण अहवाल तयार ठेवा",
            "Schedule an appointment with your doctor (within 1 week)": "तुमच्या डॉक्टरांकडून एका आठवड्यात अपॉइंटमेंट घ्या",
            "Start eating iron-rich foods (spinach, lentils, lean meats if applicable)": "लोहामय अन्न खाणे सुरू करा (पालक, मसूर, दुबळे मांस योग्य असल्यास)",
            "Avoid consuming tea/coffee with meals (reduces iron absorption)": "जेवणासोबत चहा/कॉफी घेणे टाळा (लोह शोषण कमी करते)",
            "Ensure adequate rest": "पुरेसे आराम सुनिश्चित करा",
            "Complete additional tests your doctor recommends (Iron Profile, B12, Folate)": "तुमच्या डॉक्टरांनी सुचवलेले अतिरिक्त चाचण्या पूर्ण करा (लोह प्रोफाइल, B12, फोलेट)",
            "Discuss treatment options with your doctor": "तुमच्या डॉक्टरांशी उपचार पर्यायांवर चर्चा करा",
            "Implement dietary changes as recommended": "शिफारस केल्याप्रमाणे आहार बदल लागू करा",
            "Follow up as advised": "सल्ल्यानुसार फॉलो-अप करा",
            "Severe shortness of breath or difficulty breathing": "श्वासोच्छ्वासाची तीव्र त्रासदायकता किंवा श्वास घेण्यात अडचण",
            "Chest pain or rapid heart rate": "छातीत दुखणे किंवा वेगवान हृदयाची गती",
            "Extreme fatigue preventing normal activities": "सामान्य क्रियाकलापांना प्रतिबंध करणारी अत्यंत थकवा",
            "Fainting or near-fainting episodes": "बेहोशी किंवा जवळजवळ बेहोशीचे प्रसंग",
            "Severe dizziness when standing": "उभे राहताना तीव्र चक्कर",
            "My hemoglobin is [VALUE] g/dL. I've been experiencing [SYMPTOMS] for [DURATION]. I have [DIETARY_RESTRICTIONS if any]. I'm taking [MEDICATIONS/SUPPLEMENTS].": "माझे हेमोग्लोबिन [VALUE] g/dL आहे. मला [DURATION] पासून [SYMPTOMS] येत आहेत. माझ्याकडे [DIETARY_RESTRICTIONS असल्यास] आहेत. मी [MEDICATIONS/SUPPLEMENTS] घेत आहे.",
            "Do not start iron supplements without doctor's guidance (can be harmful if not needed)": "डॉक्टरांच्या मार्गदर्शनाशिवाय लोह पूरक सुरू करू नका (आवश्यक नसल्यास हानिकारक होऊ शकते)",
            "Do not ignore if symptoms are severe": "लक्षणे गंभीर असल्यास नजीकून नको",
            "Do not delay medical consultation if symptoms worsen": "लक्षणे बिघडल्यास वैद्यकीय सल्ला घेण्यात विलंब करू नका",
            "Low hemoglobin (anemia) has many causes. Iron deficiency is common, but B12 deficiency, bleeding, or chronic diseases can also cause it. The type of anemia determines treatment.": "कमी हेमोग्लोबिन (रक्तक्षय) ची अनेक कारणे असतात. लोहाची कमतरता सामान्य आहे, परंतु B12 कमतरता, रक्तस्राव किंवा जुनाट रोग देखील याचे कारण असू शकतात. रक्तक्षयाचा प्रकार उपचार निश्चित करतो.",
        },
        "ta": {
            # Conditions
            "High White Blood Cell Count (WBC)": "அதிக வெள்ளை இரத்த அணுக்கள் (WBC)",
            "Low White Blood Cell Count (WBC)": "குறைந்த வெள்ளை இரத்த அணுக்கள் (WBC)",
            "Low Hemoglobin (Anemia)": "குறைந்த ஹீமோகுளோபின் (இரத்தசோகை)",
            "Low Platelet Count": "குறைந்த தட்டு எண்ணிக்கை",
            "High Fasting Blood Sugar (FBS)": "அதிக நோன்பு இரத்த சர்க்கரை (FBS)",
            "High Total Cholesterol": "அதிக மொத்த கொலஸ்ட்ரால்",
            "High Liver Enzymes (SGOT/SGPT)": "அதிக கல்லீரல் என்சைம் (SGOT/SGPT)",
            
            # Low Hemoglobin plan
            "Contact your doctor to discuss the low hemoglobin level": "குறைந்த ஹீமோகுளோபின் அளவைப் பற்றி விவாதிக்க உங்கள் மருத்துவரைத் தொடர்பு கொள்ளவும்",
            "Note any symptoms: fatigue, weakness, shortness of breath, dizziness, pale skin": "எந்த அறிகுறிகளையும் கவனியுங்கள்: சோர்வு, பலவீனம், மூச்சுத் திணறல், தலைச்சுற்றல், வெளிறிய தோல்",
            "Have your complete report ready": "உங்கள் முழு அறிக்கையையும் தயாராக வைத்திருங்கள்",
            "Schedule an appointment with your doctor (within 1 week)": "உங்கள் மருத்துவருடன் ஒரு வாரத்திற்குள் பதிவு செய்யுங்கள்",
            "Start eating iron-rich foods (spinach, lentils, lean meats if applicable)": "இரும்பு நிறைந்த உணவுகளை சாப்பிட ஆரம்பிக்கவும் (கீரை, பருப்பு, மெல்லிய இறைச்சி பயன்படுத்தக்கூடியது)",
            "Avoid consuming tea/coffee with meals (reduces iron absorption)": "உணவுடன் தேநீர்/காபி உட்கொள்வதைத் தவிர்க்கவும் (இரும்பு உறிஞ்சுதலைக் குறைக்கிறது)",
            "Ensure adequate rest": "போதுமான ஓய்வை உறுதிசெய்யவும்",
            "Complete additional tests your doctor recommends (Iron Profile, B12, Folate)": "உங்கள் மருத்துவர் பரிந்துரைக்கும் கூடுதல் சோதனைகளை முடிக்கவும் (இரும்பு சுயவிவரம், B12, ஃபோலேட்)",
            "Discuss treatment options with your doctor": "உங்கள் மருத்துவருடன் சிகிச்சை விருப்பங்களைப் பற்றி விவாதிக்கவும்",
            "Implement dietary changes as recommended": "பரிந்துரைக்கப்பட்டபடி உணவு மாற்றங்களை செயல்படுத்தவும்",
            "Follow up as advised": "ஆலோசனைப்படி பின்தொடரவும்",
            "Severe shortness of breath or difficulty breathing": "கடுமையான மூச்சுத் திணறல் அல்லது சுவாசிக்க சிரமம்",
            "Chest pain or rapid heart rate": "நெஞ்சு வலி அல்லது விரைவான இதயத் துடிப்பு",
            "Extreme fatigue preventing normal activities": "இயல்பான நடவடிக்கைகளைத் தடுக்கும் தீவிர சோர்வு",
            "Fainting or near-fainting episodes": "மயக்கம் அல்லது மயக்கத்திற்கு அருகிலுள்ள நிகழ்வுகள்",
            "Severe dizziness when standing": "நின்றபோது கடுமையான தலைச்சுற்றல்",
            "My hemoglobin is [VALUE] g/dL. I've been experiencing [SYMPTOMS] for [DURATION]. I have [DIETARY_RESTRICTIONS if any]. I'm taking [MEDICATIONS/SUPPLEMENTS].": "எனது ஹீமோகுளோபின் [VALUE] g/dL ஆகும். [DURATION] முதல் [SYMPTOMS] அனுபவிக்கிறேன். [DIETARY_RESTRICTIONS ஏதேனும் இருந்தால்] உள்ளன. [MEDICATIONS/SUPPLEMENTS] எடுத்துக்கொண்டிருக்கிறேன்.",
            "Do not start iron supplements without doctor's guidance (can be harmful if not needed)": "மருத்துவரின் வழிகாட்டுதல் இல்லாமல் இரும்பு பூர்த்திகளைத் தொடங்க வேண்டாம் (தேவையில்லை என்றால் தீங்கு விளைவிக்கும்)",
            "Do not ignore if symptoms are severe": "அறிகுறிகள் கடுமையாக இருந்தால் புறக்கணிக்க வேண்டாம்",
            "Do not delay medical consultation if symptoms worsen": "அறிகுறிகள் மோசமடைந்தால் மருத்துவ ஆலோசனையை தாமதப்படுத்த வேண்டாம்",
            "Low hemoglobin (anemia) has many causes. Iron deficiency is common, but B12 deficiency, bleeding, or chronic diseases can also cause it. The type of anemia determines treatment.": "குறைந்த ஹீமோகுளோபின் (இரத்தசோகை) பல காரணங்களைக் கொண்டுள்ளது. இரும்பு பற்றாக்குறை பொதுவானது, ஆனால் B12 பற்றாக்குறை, இரத்தப்போக்கு அல்லது நாள்பட்ட நோய்களும் இதை ஏற்படுத்தலாம். இரத்தசோகையின் வகை சிகிச்சையை தீர்மானிக்கிறது.",
        },
        "te": {
            # Conditions
            "High White Blood Cell Count (WBC)": "అధిక తెల్ల రక్త కణములు (WBC)",
            "Low White Blood Cell Count (WBC)": "తక్కువ తెల్ల రక్త కణములు (WBC)",
            "Low Hemoglobin (Anemia)": "తక్కువ హీమోగ్లోబిన్ (రక్తహీనత)",
            "Low Platelet Count": "తక్కువ ప్లేట్లెట్ లెక్క",
            "High Fasting Blood Sugar (FBS)": "అధిక ఉపవాస రక్త చక్కెర (FBS)",
            "High Total Cholesterol": "అధిక మొత్తం కొలెస్ట్రాల్",
            "High Liver Enzymes (SGOT/SGPT)": "అధిక కాలేయ ఎంజైమ్ (SGOT/SGPT)",
            
            # Low Hemoglobin plan
            "Contact your doctor to discuss the low hemoglobin level": "తక్కువ హీమోగ్లోబిన్ స్థాయి గురించి చర్చించడానికి మీ వైద్యుడిని సంప్రదించండి",
            "Note any symptoms: fatigue, weakness, shortness of breath, dizziness, pale skin": "ఏదైనా లక్షణాలను గమనించండి: అలసట, బలహీనత, శ్వాస కష్టత, తల తిరుగుడు, లేత చర్మం",
            "Have your complete report ready": "మీ పూర్తి నివేదిక సిద్ధంగా ఉంచండి",
            "Schedule an appointment with your doctor (within 1 week)": "మీ వైద్యుడితో ఒక వారంలో కలుసుకోండి",
            "Start eating iron-rich foods (spinach, lentils, lean meats if applicable)": "ఇనుము ఎక్కువగా ఉన్న ఆహారాలను తినడం మొదలుపెట్టండి (కూర, కంది, మెత్తని మాంసం వర్తించినట్లయితే)",
            "Avoid consuming tea/coffee with meals (reduces iron absorption)": "భోజనంతో తేనీటు/కాఫీ తాగడం తప్పించుకోండి (ఇనుము శోషణను తగ్గిస్తుంది)",
            "Ensure adequate rest": "తగినంత విశ్రాంతి పొందండి",
            "Complete additional tests your doctor recommends (Iron Profile, B12, Folate)": "మీ వైద్యుడు సిఫార్సు చేసిన అదనపు పరీక్షలను పూర్తి చేయండి (ఇనుము ప్రొఫైల్, B12, ఫోలేట్)",
            "Discuss treatment options with your doctor": "మీ వైద్యుడితో చికిత్సా ఎంపికల గురించి చర్చించండి",
            "Implement dietary changes as recommended": "సిఫార్సు చేసినట్లుగా ఆహార మార్పులను అమలు చేయండి",
            "Follow up as advised": "సలహా ఇచ్చినట్లుగా ఫాలో-అప్ చేయండి",
            "Severe shortness of breath or difficulty breathing": "తీవ్రమైన శ్వాస కష్టత లేదా శ్వాస తీసుకోవడంలో కష్టం",
            "Chest pain or rapid heart rate": "ఛాతీ నొప్పి లేదా వేగవంతమైన గుండె మాదిరి",
            "Extreme fatigue preventing normal activities": "సాధారణ కార్యకలాపాలను నిరోధించే తీవ్ర అలసట",
            "Fainting or near-fainting episodes": "మూర్ఛ లేదా దగ్గరగా మూర్ఛ రావడం",
            "Severe dizziness when standing": "నిలబడి ఉన్నప్పుడు తీవ్ర తల తిరుగుడు",
            "My hemoglobin is [VALUE] g/dL. I've been experiencing [SYMPTOMS] for [DURATION]. I have [DIETARY_RESTRICTIONS if any]. I'm taking [MEDICATIONS/SUPPLEMENTS].": "నా హీమోగ్లోబిన్ [VALUE] g/dL. నేను [DURATION] నుండి [SYMPTOMS] అనుభవిస్తున్నాను. నా దగ్గర [DIETARY_RESTRICTIONS ఏదైనా ఉంటే] ఉన్నాయి. నేను [MEDICATIONS/SUPPLEMENTS] తీసుకుంటున్నాను.",
            "Do not start iron supplements without doctor's guidance (can be harmful if not needed)": "వైద్యుని మార్గదర్శకత్వం లేకుండా ఇనుము సప్లిమెంట్లను మొదలుపెట్టవద్దు (అవసరం లేకుంటే హానికరం కావచ్చు)",
            "Do not ignore if symptoms are severe": "లక్షణాలు తీవ్రంగా ఉంటే పట్టించుకోకుండా వదిలివేయవద్దు",
            "Do not delay medical consultation if symptoms worsen": "లక్షణాలు బాగా చెడిపోతే వైద్య సంప్రదింపును ఆలస్యం చేయవద్దు",
            "Low hemoglobin (anemia) has many causes. Iron deficiency is common, but B12 deficiency, bleeding, or chronic diseases can also cause it. The type of anemia determines treatment.": "తక్కువ హీమోగ్లోబిన్ (రక్తహీనత) అనేక కారణాలను కలిగి ఉంటుంది. ఇనుము లోపం సాధారణం, కానీ B12 లోపం, రక్తస్రావం లేదా దీర్ఘకాలిక వ్యాధులు కూడా దీనికి కారణమవుతాయి. రక్తహీనత రకం చికిత్సను నిర్ణయిస్తుంది.",
        }
    }
    
    # Get translation map or use fallback
    trans_map = translations.get(lang_code, {})
    if not trans_map:
        # Fallback: use simple translation helper (basic word mapping)
        return plan  # Return English if no translation map
    
    # Helper function to translate individual items
    def translate_item(text):
        # First check exact match (most reliable)
        if text in trans_map:
            return trans_map[text]
        # Try case-insensitive exact match
        for key, value in trans_map.items():
            if key.lower() == text.lower():
                return value
        # If no exact match found, return original text
        # (Note: We could add fuzzy matching or use run_translation from app.py here,
        # but for now we rely on comprehensive translation dictionaries)
        return text
    
    # Translate all fields
    translated_plan = {
        "condition": translate_item(plan["condition"]),
        "severity": plan["severity"],
        "do_now": [translate_item(item) for item in plan["do_now"]],
        "do_today": [translate_item(item) for item in plan["do_today"]],
        "do_this_week": [translate_item(item) for item in plan["do_this_week"]],
        "go_to_er_if": [translate_item(item) for item in plan["go_to_er_if"]],
        "what_to_tell_doctor": translate_item(plan["what_to_tell_doctor"]),
        "what_not_to_do": [translate_item(item) for item in plan["what_not_to_do"]],
        "additional_info": translate_item(plan["additional_info"])
    }
    
    return translated_plan

