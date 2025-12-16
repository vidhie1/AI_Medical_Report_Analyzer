"""
Smart Test Recommendations Engine
Analyzes current report and recommends which tests should be done next,
with explanations and timeframes.
"""
from typing import Dict, List, Optional

# Test interdependencies and recommendations database
TEST_RECOMMENDATIONS = {
    "HEMOGLOBIN": {
        "low": [
            {
                "test": "Iron Profile (Serum Iron, TIBC, Ferritin)",
                "reason": "To determine if low hemoglobin is due to iron deficiency",
                "priority": "high",
                "timeframe": "1 week",
                "urgency": "Important"
            },
            {
                "test": "Vitamin B12",
                "reason": "To check for B12 deficiency which can cause anemia",
                "priority": "medium",
                "timeframe": "2 weeks",
                "urgency": "Important if B12 deficiency is suspected"
            },
            {
                "test": "Folate (Folic Acid)",
                "reason": "To check for folate deficiency anemia",
                "priority": "medium",
                "timeframe": "2 weeks",
                "urgency": "Important"
            },
            {
                "test": "Complete Blood Count with Reticulocyte Count",
                "reason": "To assess bone marrow response and determine anemia type",
                "priority": "medium",
                "timeframe": "2-3 weeks",
                "urgency": "Recommended for diagnosis"
            }
        ],
        "high": [
            {
                "test": "Serum Erythropoietin",
                "reason": "To check for polycythemia or excessive red blood cell production",
                "priority": "medium",
                "timeframe": "1-2 weeks",
                "urgency": "Important"
            },
            {
                "test": "JAK2 Mutation Test",
                "reason": "To rule out polycythemia vera if hemoglobin is very high",
                "priority": "low",
                "timeframe": "As advised by doctor",
                "urgency": "If polycythemia is suspected"
            }
        ]
    },
    "WBC": {
        "high": [
            {
                "test": "Complete Blood Count with Differential",
                "reason": "To determine if elevated WBC is due to neutrophils (bacterial) or lymphocytes (viral)",
                "priority": "high",
                "timeframe": "Immediate if symptomatic, otherwise 1 week",
                "urgency": "Urgent if symptomatic"
            },
            {
                "test": "C-Reactive Protein (CRP) and ESR",
                "reason": "To assess level of inflammation or infection",
                "priority": "medium",
                "timeframe": "1 week",
                "urgency": "Important"
            },
            {
                "test": "Blood Culture",
                "reason": "If severe infection suspected, to identify the organism",
                "priority": "high",
                "timeframe": "Immediate",
                "urgency": "Urgent if severe symptoms"
            },
            {
                "test": "Peripheral Blood Smear",
                "reason": "To check for abnormal white blood cell morphology",
                "priority": "medium",
                "timeframe": "1 week",
                "urgency": "Recommended"
            }
        ],
        "low": [
            {
                "test": "Complete Blood Count with Differential",
                "reason": "To determine which type of white blood cells are decreased",
                "priority": "high",
                "timeframe": "1 week",
                "urgency": "Important"
            },
            {
                "test": "Vitamin B12 and Folate",
                "reason": "Deficiencies can cause low WBC count",
                "priority": "medium",
                "timeframe": "2 weeks",
                "urgency": "Recommended"
            },
            {
                "test": "Bone Marrow Biopsy",
                "reason": "If WBC is very low (<2000), to check bone marrow function",
                "priority": "high",
                "timeframe": "As advised by doctor",
                "urgency": "Urgent if WBC < 2000"
            }
        ]
    },
    "PLATELET": {
        "low": [
            {
                "test": "Complete Blood Count with Peripheral Smear",
                "reason": "To check platelet morphology and rule out destruction",
                "priority": "high",
                "timeframe": "1 week",
                "urgency": "Important"
            },
            {
                "test": "PT/INR and PTT (Coagulation Panel)",
                "reason": "To assess bleeding risk",
                "priority": "high",
                "timeframe": "Immediate if platelet < 50,000",
                "urgency": "Urgent if very low"
            },
            {
                "test": "Antibody Tests (Anti-Platelet Antibodies)",
                "reason": "To check for immune-mediated platelet destruction",
                "priority": "medium",
                "timeframe": "1-2 weeks",
                "urgency": "If autoimmune cause suspected"
            },
            {
                "test": "Vitamin B12 and Folate",
                "reason": "Deficiencies can cause low platelets",
                "priority": "medium",
                "timeframe": "2 weeks",
                "urgency": "Recommended"
            }
        ],
        "high": [
            {
                "test": "Complete Blood Count with Peripheral Smear",
                "reason": "To check for abnormal platelet morphology",
                "priority": "medium",
                "timeframe": "1-2 weeks",
                "urgency": "Important"
            },
            {
                "test": "JAK2 Mutation Test",
                "reason": "To rule out essential thrombocythemia if platelets are very high",
                "priority": "low",
                "timeframe": "As advised by doctor",
                "urgency": "If very high platelets (>600,000)"
            }
        ]
    },
    "FBS": {
        "high": [
            {
                "test": "HbA1c (Glycated Hemoglobin)",
                "reason": "To assess average blood sugar over 2-3 months and diagnose diabetes",
                "priority": "high",
                "timeframe": "1 week",
                "urgency": "Urgent if FBS > 126 mg/dL"
            },
            {
                "test": "Oral Glucose Tolerance Test (OGTT)",
                "reason": "To confirm diabetes diagnosis and assess glucose metabolism",
                "priority": "high",
                "timeframe": "1-2 weeks",
                "urgency": "Important for diagnosis"
            },
            {
                "test": "Lipid Profile (Complete)",
                "reason": "Diabetes often associated with dyslipidemia",
                "priority": "medium",
                "timeframe": "2 weeks",
                "urgency": "Recommended"
            },
            {
                "test": "Kidney Function Tests (Creatinine, eGFR)",
                "reason": "To check for diabetic kidney disease",
                "priority": "medium",
                "timeframe": "2 weeks",
                "urgency": "Important"
            }
        ]
    },
    "CHOLESTEROL": {
        "high": [
            {
                "test": "Complete Lipid Profile (LDL, HDL, Triglycerides)",
                "reason": "To assess cardiovascular risk and determine treatment approach",
                "priority": "high",
                "timeframe": "1 week",
                "urgency": "Important"
            },
            {
                "test": "Lipoprotein(a) and ApoB",
                "reason": "Advanced markers for cardiovascular risk assessment",
                "priority": "low",
                "timeframe": "As advised by doctor",
                "urgency": "If high risk profile"
            },
            {
                "test": "Liver Function Tests",
                "reason": "To ensure liver is healthy before starting cholesterol-lowering medication",
                "priority": "medium",
                "timeframe": "1-2 weeks",
                "urgency": "Before medication"
            }
        ]
    },
    "RDW": {
        "high": [
            {
                "test": "Iron Profile (Serum Iron, TIBC, Ferritin)",
                "reason": "High RDW often indicates iron deficiency anemia",
                "priority": "high",
                "timeframe": "1 week",
                "urgency": "Important"
            },
            {
                "test": "Complete Blood Count with MCV and MCH",
                "reason": "To correlate with RDW and determine anemia type",
                "priority": "high",
                "timeframe": "1 week",
                "urgency": "Important"
            }
        ]
    },
    "SGOT": {
        "high": [
            {
                "test": "Complete Liver Function Panel (SGPT, Bilirubin, Albumin, Alkaline Phosphatase)",
                "reason": "To assess overall liver health",
                "priority": "high",
                "timeframe": "1 week",
                "urgency": "Important"
            },
            {
                "test": "Viral Hepatitis Panel (Hepatitis A, B, C)",
                "reason": "To rule out viral causes of liver damage",
                "priority": "medium",
                "timeframe": "1-2 weeks",
                "urgency": "Recommended"
            },
            {
                "test": "Abdominal Ultrasound",
                "reason": "To visualize liver structure and check for abnormalities",
                "priority": "medium",
                "timeframe": "2-4 weeks",
                "urgency": "If enzymes remain elevated"
            }
        ]
    },
    "SGPT": {
        "high": [
            {
                "test": "Complete Liver Function Panel (SGOT, Bilirubin, Albumin)",
                "reason": "To assess overall liver health",
                "priority": "high",
                "timeframe": "1 week",
                "urgency": "Important"
            },
            {
                "test": "Viral Hepatitis Panel",
                "reason": "To rule out viral causes of liver damage",
                "priority": "medium",
                "timeframe": "1-2 weeks",
                "urgency": "Recommended"
            },
            {
                "test": "Fatty Liver Assessment (if applicable)",
                "reason": "Elevated SGPT is common in fatty liver disease",
                "priority": "medium",
                "timeframe": "2 weeks",
                "urgency": "If risk factors present"
            }
        ]
    }
}

def get_test_recommendations(report_data: Dict[str, str], critical_signals: List[Dict]) -> List[Dict]:
    """
    Analyzes the report and critical signals to recommend next tests.
    
    Args:
        report_data: Dictionary of test_name -> value_with_unit
        critical_signals: List of critical signal dictionaries
        
    Returns:
        List of recommendation dictionaries with test, reason, priority, timeframe
    """
    recommendations = []
    seen_tests = set()  # Avoid duplicates
    
    # Helper to extract numeric value
    def get_numeric_value(value_str: str) -> Optional[float]:
        try:
            value_clean = value_str.split()[0].replace(',', '').strip()
            return float(value_clean)
        except (ValueError, IndexError):
            return None
    
    # Get recommendations based on critical signals
    for signal in critical_signals:
        test_key = signal.get('key', '').upper()
        signal_type = signal.get('signal', '').lower()
        
        # Map signal to condition (low/high)
        condition = None
        if 'low' in signal_type:
            condition = "low"
        elif 'high' in signal_type:
            condition = "high"
        
        if condition and test_key in TEST_RECOMMENDATIONS:
            test_recs = TEST_RECOMMENDATIONS[test_key].get(condition, [])
            for rec in test_recs:
                rec_key = f"{test_key}_{rec['test']}"
                if rec_key not in seen_tests:
                    seen_tests.add(rec_key)
                    recommendations.append({
                        "test": rec["test"],
                        "reason": rec["reason"],
                        "priority": rec["priority"],
                        "timeframe": rec["timeframe"],
                        "urgency": rec["urgency"],
                        "triggered_by": test_key
                    })
    
    # Also check for missing but important tests based on available values
    # If HEMOGLOBIN is low but no RBC/MCV data, recommend those
    if "HEMOGLOBIN" in report_data:
        hgb_val = get_numeric_value(report_data["HEMOGLOBIN"])
        if hgb_val is not None and hgb_val < 12:
            if "RBC" not in report_data and "RBC" not in seen_tests:
                recommendations.append({
                    "test": "Red Blood Cell Count (RBC)",
                    "reason": "RBC count helps correlate with hemoglobin to determine anemia type",
                    "priority": "medium",
                    "timeframe": "1 week",
                    "urgency": "Important",
                    "triggered_by": "HEMOGLOBIN"
                })
            if "MCV" not in report_data and "MCV" not in seen_tests:
                recommendations.append({
                    "test": "Mean Corpuscular Volume (MCV)",
                    "reason": "MCV helps classify anemia as microcytic, normocytic, or macrocytic",
                    "priority": "medium",
                    "timeframe": "1 week",
                    "urgency": "Important",
                    "triggered_by": "HEMOGLOBIN"
                })
    
    # Sort by priority (high first) and timeframe (immediate first)
    priority_order = {"high": 0, "medium": 1, "low": 2}
    recommendations.sort(key=lambda x: (priority_order.get(x["priority"], 3), x["timeframe"]))
    
    return recommendations

