"""
Test script to analyze multiple sample medical reports.
Creates various report formats and tests the analysis system.
"""

import os
import json
from app import app, run_ocr, flag_signals, generate_layman_summary, run_therapy_recommendation, generate_health_insights
from models.model_loader import load_risk_model
from flask import Flask

def create_sample_report_texts():
    """Create sample report texts in different formats."""
    
    reports = {
        "report_1_standard": """
PATIENT REPORT
Date: 15-Oct-2024
Patient Name: Test Patient

COMPLETE BLOOD COUNT (CBC)
Hemoglobin (HB): 10.5 g/dL
WBC Count: 12500 cells/mcL
RBC Count: 4.2 mill/cumm
Platelet Count: 180000 per cu.mm
RDW CV: 16.5 %

BLOOD CHEMISTRY
FBS: 120 mg/dL
Cholesterol: 250 mg/dL
SGOT: 85 U/L
SGPT: 95 U/L
        """,
        
        "report_2_abbreviated": """
LAB REPORT
FBS: 95
CHOLESTEROL: 180
WBC: 6400
HEMOGLOBIN: 14.2 g/dL
SGOT: 35
SGPT: 42
        """,
        
        "report_3_with_flags": """
DIAGNOSTIC REPORT
Hemoglobin (HB) L 9.8 g/dL
Total W.B.C. Count: 8,500 cells/mcL
RBC H 5.8 mill/cumm
Platelet Count: 120000 per cu.mm
RDW CV H 15.2 %

FBS: 105 mg/dL
Total Cholesterol: 220 mg/dL
S.G.O.T: 55 U/L
S.G.P.T: 60 U/L
        """,
        
        "report_4_table_format": """
TEST NAME          RESULT    UNIT      REFERENCE RANGE
Hemoglobin         11.2      g/dL      11.5-16.5
WBC                9500      cells/mcL 4000-11000
RBC                4.0       mill/cumm 3.8-4.5
Platelet Count     200000    per cu.mm 150000-450000
FBS                88        mg/dL     70-100
Cholesterol        195       mg/dL     125-200
SGOT               38        U/L       0-40
SGPT               40        U/L       0-45
        """,
        
        "report_5_critical_values": """
CRITICAL VALUES REPORT
Hemoglobin: 8.5 g/dL (LOW)
WBC: 15000 cells/mcL (HIGH)
Platelet: 80000 per cu.mm (LOW)
FBS: 145 mg/dL (HIGH)
Cholesterol: 280 mg/dL (HIGH)
SGOT: 120 U/L (HIGH)
SGPT: 135 U/L (HIGH)
        """,
        
        "report_6_minimal": """
HB: 12.5
WBC: 7000
FBS: 92
        """,
        
        "report_7_indian_format": """
Dr. Lal PathLabs Report
Hemoglobin (HB), EDTA Blood: 10.8 g/dL
Total W.B.C. Count: 11500 cells/mcL
R.B.C. Count: 3.9 mill/cumm
Platelet Count: 225 150 - 450 10^3/ul
RDW CV: 14.8 %
F.B.S: 110 mg/dL
Total Cholesterol: 240 mg/dL
S.G.O.T: 75 U/L
S.G.P.T: 88 U/L
        """,
        
        "report_8_normal_values": """
NORMAL REPORT
Hemoglobin: 13.5 g/dL
WBC: 7500 cells/mcL
RBC: 4.3 mill/cumm
Platelet: 250000 per cu.mm
FBS: 85 mg/dL
Cholesterol: 170 mg/dL
SGOT: 30 U/L
SGPT: 35 U/L
        """
    }
    
    return reports

def test_report_analysis(report_name, report_text):
    """Test analysis on a single report."""
    print("\n" + "="*80)
    print(f"TESTING: {report_name}")
    print("="*80)
    
    # Save report to temporary file
    test_dir = "test_reports"
    os.makedirs(test_dir, exist_ok=True)
    test_file = os.path.join(test_dir, f"{report_name}.txt")
    
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(report_text)
    
    try:
        # Run OCR (will use text extraction)
        print("\n[1] Running OCR...")
        ocr_text, report_data = run_ocr(f"{report_name}.txt", test_file)
        
        print(f"\nOCR Text (first 200 chars): {ocr_text[:200]}...")
        print(f"\nExtracted Report Data: {json.dumps(report_data, indent=2)}")
        
        if not report_data or len(report_data) == 0:
            print("\n❌ FAILED: No lab values extracted!")
            return False
        
        # Flag signals
        print("\n[2] Flagging Critical Signals...")
        critical_signals = flag_signals(report_data)
        print(f"Critical Signals Found: {len(critical_signals)}")
        for signal in critical_signals:
            print(f"  - {signal.get('signal', 'Unknown')}: {signal.get('value', 'N/A')}")
        
        # Generate summary
        print("\n[3] Generating Summary...")
        summary = generate_layman_summary(critical_signals, report_data)
        print(f"Summary (first 300 chars): {summary[:300]}...")
        
        # Therapy recommendations
        print("\n[4] Generating Therapy Recommendations...")
        therapy = run_therapy_recommendation(critical_signals, report_data, 'en')
        if therapy:
            print(f"Therapy Condition: {therapy.get('condition', 'N/A')}")
            print(f"Yoga Poses: {len(therapy.get('natural_therapy', {}).get('yoga_poses', []))}")
        
        # Health insights
        print("\n[5] Generating Health Insights...")
        insights = generate_health_insights(report_data, critical_signals, 'en')
        print(f"Health Score: {insights.get('health_score', 'N/A')}")
        print(f"Overall Status: {insights.get('overall_status_label', 'N/A')}")
        
        # Risk prediction
        print("\n[6] Risk Prediction...")
        try:
            risk_model = load_risk_model()
            if risk_model:
                risk_preds = risk_model.predict(report_data)
                print(f"Diabetes Risk: {risk_preds.get('diabetes_risk', {}).get('score', 'N/A')}")
                print(f"ASCVD Risk: {risk_preds.get('ascvd_risk', {}).get('score', 'N/A')}")
                print(f"Liver Risk: {risk_preds.get('liver_risk', {}).get('score', 'N/A')}")
        except Exception as e:
            print(f"Risk prediction error: {e}")
        
        print("\n✅ SUCCESS: Analysis completed!")
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Cleanup
        if os.path.exists(test_file):
            os.remove(test_file)

def main():
    """Run tests on all sample reports."""
    print("\n" + "="*80)
    print("MEDICAL REPORT ANALYSIS - MULTIPLE REPORT TESTING")
    print("="*80)
    
    reports = create_sample_report_texts()
    results = {}
    
    for report_name, report_text in reports.items():
        success = test_report_analysis(report_name, report_text)
        results[report_name] = success
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    print(f"\nTotal Reports Tested: {total}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    
    print("\nDetailed Results:")
    for report_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {status}: {report_name}")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    main()


