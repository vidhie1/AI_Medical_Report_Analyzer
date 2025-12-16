"""
Lab Value Consistency Checker
Detects when lab values contradict each other or seem inconsistent.
This helps catch lab errors early and prevents unnecessary worry.
"""
from typing import Dict, List, Optional

def check_lab_consistency(report_data: Dict[str, str]) -> List[Dict]:
    """
    Checks lab values for consistency and contradictions.
    Returns a list of consistency warnings/issues found.
    
    Args:
        report_data: Dictionary of test_name -> value_with_unit
        
    Returns:
        List of dictionaries with:
        - type: 'warning' or 'info'
        - message: Description of the inconsistency
        - severity: 'high', 'medium', 'low'
        - affected_tests: List of test names involved
    """
    warnings = []
    
    if not report_data or len(report_data) == 0:
        return warnings
    
    # Helper to extract numeric value
    def get_numeric_value(value_str: str) -> Optional[float]:
        try:
            value_clean = value_str.split()[0].replace(',', '').strip()
            return float(value_clean)
        except (ValueError, IndexError):
            return None
    
    # Rule 1: Hemoglobin vs RBC/MCV consistency
    if "HEMOGLOBIN" in report_data:
        hgb_val = get_numeric_value(report_data["HEMOGLOBIN"])
        if hgb_val is not None:
            # Low HGB should correlate with low RBC or abnormal MCV (for anemia types)
            if hgb_val < 12:  # Low hemoglobin
                if "RBC" in report_data:
                    rbc_val = get_numeric_value(report_data["RBC"])
                    if rbc_val is not None:
                        # Low HGB but normal/high RBC is unusual
                        if rbc_val >= 4.0 and hgb_val < 11:
                            warnings.append({
                                "type": "warning",
                                "severity": "medium",
                                "message": "Your Hemoglobin is low ({:.1f} g/dL) but your RBC count is normal ({:.2f} million/cu.mm). This combination is unusual and may indicate a different type of anemia or requires further investigation.",
                                "affected_tests": ["HEMOGLOBIN", "RBC"],
                                "recommendation": "Please consult your doctor. Additional tests like MCV, MCH, and Iron Profile may help clarify the type of anemia."
                            })
                
                # Check MCV if available
                if "MCV" in report_data:
                    mcv_val = get_numeric_value(report_data.get("MCV", ""))
                    if mcv_val is not None:
                        # Low HGB with normal MCV (80-100) is unusual for typical anemia
                        if 80 <= mcv_val <= 100 and hgb_val < 11:
                            warnings.append({
                                "type": "warning",
                                "severity": "low",
                                "message": "Your Hemoglobin is low ({:.1f} g/dL) but your MCV is within normal range ({:.1f} fL). This pattern suggests normocytic anemia, which may have different causes than typical iron-deficiency anemia.",
                                "affected_tests": ["HEMOGLOBIN", "MCV"],
                                "recommendation": "Your doctor may recommend additional tests to determine the underlying cause."
                            })
                elif "RDW" in report_data and hgb_val < 11:
                    # Low HGB but no MCV - check RDW
                    rdw_val = get_numeric_value(report_data["RDW"])
                    if rdw_val is not None and rdw_val < 13:  # Normal RDW with low HGB
                        warnings.append({
                            "type": "info",
                            "severity": "low",
                            "message": "Your Hemoglobin is low ({:.1f} g/dL) and RDW is normal ({:.1f}%). MCV value would help better understand the type of anemia.",
                            "affected_tests": ["HEMOGLOBIN", "RDW"],
                            "recommendation": "Consider requesting MCV, MCH, and Iron Profile tests for better diagnosis."
                        })
    
    # Rule 2: WBC vs Differential Count consistency
    if "WBC" in report_data:
        wbc_val = get_numeric_value(report_data["WBC"])
        if wbc_val is not None:
            # High WBC should correlate with elevated neutrophils (for bacterial infection)
            if wbc_val > 11000:
                # Note: We don't have differential counts in our current extraction,
                # but we can flag that this would be important to check
                warnings.append({
                    "type": "info",
                    "severity": "low",
                    "message": "Your WBC is elevated ({:.0f} cells/mcL). Checking the differential count (neutrophils, lymphocytes) would help determine if this indicates bacterial or viral infection.",
                    "affected_tests": ["WBC"],
                    "recommendation": "If available in your report, please check the differential count. High neutrophils suggest bacterial infection; high lymphocytes suggest viral infection."
                })
    
    # Rule 3: Platelet count vs bleeding risk
    if "PLATELET" in report_data:
        plt_val = get_numeric_value(report_data["PLATELET"])
        if plt_val is not None:
            if plt_val < 150000:
                if "HEMOGLOBIN" in report_data:
                    hgb_val = get_numeric_value(report_data["HEMOGLOBIN"])
                    if hgb_val is not None and hgb_val < 11:
                        warnings.append({
                            "type": "warning",
                            "severity": "medium",
                            "message": "Both your Platelet count ({:.0f}/cu.mm) and Hemoglobin ({:.1f} g/dL) are low. This combination may indicate a systemic condition affecting blood cells and requires medical attention.",
                            "affected_tests": ["PLATELET", "HEMOGLOBIN"],
                            "recommendation": "Please consult your doctor promptly. This combination may require additional tests to determine the underlying cause."
                        })
    
    # Rule 4: Metabolic panel consistency (if available)
    if "FBS" in report_data and "CHOLESTEROL" in report_data:
        fbs_val = get_numeric_value(report_data["FBS"])
        chol_val = get_numeric_value(report_data["CHOLESTEROL"])
        if fbs_val is not None and chol_val is not None:
            # Both high suggests metabolic syndrome risk
            if fbs_val > 126 and chol_val > 200:
                warnings.append({
                    "type": "warning",
                    "severity": "medium",
                    "message": "Both your Fasting Blood Sugar ({:.1f} mg/dL) and Total Cholesterol ({:.1f} mg/dL) are elevated. This combination suggests increased risk of metabolic syndrome and cardiovascular disease.",
                    "affected_tests": ["FBS", "CHOLESTEROL"],
                    "recommendation": "Consult your doctor for comprehensive cardiovascular risk assessment. Lifestyle modifications and regular monitoring are recommended."
                })
    
    # Rule 5: Liver enzymes consistency
    if "SGOT" in report_data and "SGPT" in report_data:
        sgot_val = get_numeric_value(report_data["SGOT"])
        sgpt_val = get_numeric_value(report_data["SGPT"])
        if sgot_val is not None and sgpt_val is not None:
            # SGOT should be roughly similar to SGPT (within 2x range typically)
            if sgot_val > 0 and sgpt_val > 0:
                ratio = sgot_val / sgpt_val
                # Very high ratio (>2.5) or very low ratio (<0.5) can indicate specific conditions
                if ratio > 2.5 and sgot_val > 100:
                    warnings.append({
                        "type": "warning",
                        "severity": "medium",
                        "message": "Your SGOT/AST ({:.0f} U/L) is significantly higher than SGPT/ALT ({:.0f} U/L), with a ratio of {:.2f}. This pattern may indicate specific liver conditions and should be discussed with your doctor.",
                        "affected_tests": ["SGOT", "SGPT"],
                        "recommendation": "Further investigation may be needed to determine the cause of this enzyme pattern."
                    })
    
    # Rule 6: Extreme values that might be errors
    extreme_checks = {
        "HEMOGLOBIN": (6, 20, "Hemoglobin values outside this range are extremely rare and may indicate a lab error."),
        "WBC": (1000, 50000, "WBC values outside this range are extremely rare and may need verification."),
        "RBC": (2.0, 7.0, "RBC values outside this range are unusual and may need verification."),
        "PLATELET": (20000, 1000000, "Platelet counts outside this range are very rare and may indicate a lab error or require immediate medical attention."),
        "FBS": (50, 400, "Fasting blood sugar values outside this range are extreme and may need verification."),
        "CHOLESTEROL": (100, 400, "Cholesterol values outside this range are unusual and may need verification."),
    }
    
    for test_name, (min_val, max_val, message) in extreme_checks.items():
        if test_name in report_data:
            test_val = get_numeric_value(report_data[test_name])
            if test_val is not None:
                if test_val < min_val or test_val > max_val:
                    warnings.append({
                        "type": "warning",
                        "severity": "high",
                        "message": f"Your {test_name} value ({test_val:.2f}) is extremely outside the typical range ({min_val}-{max_val}). {message}",
                        "affected_tests": [test_name],
                        "recommendation": "Please verify this value with your lab or doctor. If confirmed, immediate medical consultation is recommended."
                    })
    
    return warnings

