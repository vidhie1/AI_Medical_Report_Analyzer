"""
Generate PNG flowcharts from software code flowcharts.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
import matplotlib.patches as mpatches
from matplotlib import font_manager
import numpy as np

# Set non-interactive backend
import matplotlib
matplotlib.use('Agg')

# Set style
plt.rcParams['figure.figsize'] = (16, 12)
plt.rcParams['font.size'] = 12
plt.rcParams['font.weight'] = 'bold'

def create_flowchart_1_main_application():
    """Main Application Flow"""
    fig, ax = plt.subplots(figsize=(16, 20))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 22)
    ax.axis('off')
    
    # Title
    ax.text(5, 21, 'Main Application Flow\n(analyze_report Endpoint)', 
            ha='center', va='top', fontsize=18, fontweight='bold')
    
    # Boxes with lighter colors for better text readability
    boxes = [
        (5, 19.5, 'POST /analyze\n(analyze_report function)', '#F5F5F5'),
        (5, 18, 'Validate File Upload\n- Check file exists\n- Get language code', '#E8F5E9'),
        (5, 16.5, 'Save Uploaded File\n- Create uploads/ dir\n- Secure filename', '#FFF3E0'),
        (5, 15, '1. OCR Processing\nrun_ocr()', '#E1F5FE'),
        (5, 13.5, '2. NER Processing\nrun_ner()', '#F3E5F5'),
        (5, 12, '3. Signal Flagging\nflag_signals()', '#E8EAF6'),
        (5, 10.5, '4. Layman Summary\ngenerate_layman_summary()', '#FCE4EC'),
        (5, 9, '5. Therapy Recommendations\nrun_therapy_recommendation()', '#E0F2F1'),
        (5, 7.5, '6. Health Insights\ngenerate_health_insights()', '#FFF8E1'),
        (5, 6, '7. Risk Predictions\nRisk Model Prediction', '#E3F2FD'),
        (5, 4.5, '8. Cleanup & Return\n- Delete temp file\n- Return JSON response', '#F1F8E9'),
    ]
    
    for x, y, text, color in boxes:
        box = FancyBboxPatch((x-2, y-0.4), 4, 0.8, 
                             boxstyle="round,pad=0.1", 
                             facecolor=color, 
                             edgecolor='#424242', 
                             linewidth=2)
        ax.add_patch(box)
        ax.text(x, y, text, ha='center', va='center', fontsize=11, fontweight='bold', color='#212121')
    
    # Arrows
    for i in range(len(boxes)-1):
        ax.arrow(5, boxes[i][1]-0.4, 0, -0.7, 
                head_width=0.2, head_length=0.1, 
                fc='black', ec='black', linewidth=1.5)
    
    plt.tight_layout()
    plt.savefig('evaluation_results/flowchart_1_main_application.png', 
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print("✓ Generated flowchart_1_main_application.png")

def create_flowchart_2_ocr():
    """OCR Processing Flow"""
    fig, ax = plt.subplots(figsize=(18, 16))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 18)
    ax.axis('off')
    
    ax.text(6, 17, 'OCR Processing Flow\n(run_ocr function)', 
            ha='center', va='top', fontsize=18, fontweight='bold')
    
    # Main flow with lighter colors
    start_box = (6, 15.5, 'run_ocr(filename, file_path)', '#F5F5F5')
    check_model = (6, 14, 'Check MODELS_AVAILABLE\n(Priority 1: Trained Model)', '#FFF9C4')
    load_model = (3, 12.5, 'Load OCR Model\nocr_model.predict()', '#E8F5E9')
    check_utils = (6, 11, 'Check OCR_UTILS_AVAILABLE\n(Priority 2: OCR Utils)', '#FFF9C4')
    process_file = (3, 9.5, 'process_uploaded_file()\n- pytesseract\n- EasyOCR\n- pdf2image', '#E8F5E9')
    fallback = (6, 8, 'Fallback: File-based\ngenerate_varied_report()', '#FFEBEE')
    return_box = (6, 6.5, 'Return:\n- raw_ocr_text\n- report_data (dict)', '#F3E5F5')
    
    boxes = [start_box, check_model, load_model, check_utils, process_file, fallback, return_box]
    
    for x, y, text, color in boxes:
        box = FancyBboxPatch((x-2.5, y-0.4), 5, 0.8, 
                             boxstyle="round,pad=0.1", 
                             facecolor=color, edgecolor='#424242', linewidth=2)
        ax.add_patch(box)
        ax.text(x, y, text, ha='center', va='center', fontsize=11, fontweight='bold', color='#212121')
    
    # Decision diamonds with lighter colors
    diamond1 = mpatches.RegularPolygon((6, 13), 4, radius=0.6, 
                                       orientation=np.pi/4, 
                                       facecolor='#FFF9C4', 
                                       edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond1)
    ax.text(6, 13, 'YES', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond2 = mpatches.RegularPolygon((9, 13), 4, radius=0.6, 
                                       orientation=np.pi/4, 
                                       facecolor='#FFCDD2', 
                                       edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond2)
    ax.text(9, 13, 'FAIL', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond3 = mpatches.RegularPolygon((6, 10), 4, radius=0.6, 
                                       orientation=np.pi/4, 
                                       facecolor='#FFF9C4', 
                                       edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond3)
    ax.text(6, 10, 'YES', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond4 = mpatches.RegularPolygon((9, 10), 4, radius=0.6, 
                                       orientation=np.pi/4, 
                                       facecolor='#FFCDD2', 
                                       edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond4)
    ax.text(9, 10, 'FAIL', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    # Arrows
    ax.arrow(6, 15.1, 0, -0.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(6, 13.6, 0, -0.4, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(6, 13, -2.5, -0.2, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(9, 13, -2, -2.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(6, 10.6, 0, -0.4, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(6, 10, -2.5, -0.2, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(9, 10, -2, -1.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(6, 8.4, 0, -0.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    
    plt.tight_layout()
    plt.savefig('evaluation_results/flowchart_2_ocr_processing.png', 
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print("✓ Generated flowchart_2_ocr_processing.png")

def create_flowchart_3_signal_flagging():
    """Signal Flagging Flow"""
    fig, ax = plt.subplots(figsize=(16, 18))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 20)
    ax.axis('off')
    
    ax.text(5, 19, 'Signal Flagging Flow\n(flag_signals function)', 
            ha='center', va='top', fontsize=18, fontweight='bold')
    
    boxes = [
        (5, 17.5, 'flag_signals(report_data)', '#F5F5F5'),
        (5, 16, 'Initialize:\n- critical_signals = []\n- Iterate through report_data', '#E8F5E9'),
        (5, 14.5, 'For each test in report:\n- Extract test name (key)\n- Extract value string', '#E1F5FE'),
        (5, 13, 'Check if test in LAB_RANGES', '#FFF9C4'),
        (5, 11.5, 'Parse value:\n- Extract numeric value\n- Handle units', '#E8F5E9'),
        (5, 10, 'Get normal range:\n- low_threshold\n- high_threshold', '#E8F5E9'),
        (5, 8.5, 'Check if value is:\n- Below low threshold?\n- Above high threshold?', '#FFF9C4'),
        (5, 7, 'Determine severity:\n- Moderate\n- Severe', '#FFF9C4'),
        (5, 5.5, 'Add to critical_signals:\n- test_name\n- value\n- status (high/low)\n- severity\n- normal_range', '#FFEBEE'),
        (5, 4, 'Continue to next test\n(loop)', '#E8F5E9'),
        (5, 2.5, 'Return critical_signals', '#F3E5F5'),
    ]
    
    for x, y, text, color in boxes:
        box = FancyBboxPatch((x-2.5, y-0.5), 5, 1, 
                             boxstyle="round,pad=0.1", 
                             facecolor=color, edgecolor='#424242', linewidth=2)
        ax.add_patch(box)
        ax.text(x, y, text, ha='center', va='center', fontsize=11, fontweight='bold', color='#212121')
    
    # Decision diamonds with lighter colors
    diamond1 = mpatches.RegularPolygon((2, 13), 4, radius=0.5, 
                                       orientation=np.pi/4, 
                                       facecolor='#FFCDD2', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond1)
    ax.text(2, 13, 'NO', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond2 = mpatches.RegularPolygon((8, 13), 4, radius=0.5, 
                                       orientation=np.pi/4, 
                                       facecolor='#C8E6C9', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond2)
    ax.text(8, 13, 'YES', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond3 = mpatches.RegularPolygon((2, 8.5), 4, radius=0.5, 
                                       orientation=np.pi/4, 
                                       facecolor='#C8E6C9', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond3)
    ax.text(2, 8.5, 'NORMAL', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond4 = mpatches.RegularPolygon((8, 8.5), 4, radius=0.5, 
                                       orientation=np.pi/4, 
                                       facecolor='#FFCDD2', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond4)
    ax.text(8, 8.5, 'ABNORMAL', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    # Arrows
    for i in range(len(boxes)-1):
        if i == 2:  # Skip arrow after "For each test"
            continue
        ax.arrow(5, boxes[i][1]-0.5, 0, -0.7, 
                head_width=0.15, head_length=0.08, fc='black', ec='black')
    
    # Side arrows for decisions
    ax.arrow(5, 13, -2.5, 0, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 13, 2.5, 0, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 8.5, -2.5, 0, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 8.5, 2.5, 0, head_width=0.15, head_length=0.08, fc='black', ec='black')
    
    # Loop arrow
    ax.arrow(5, 4.5, 0, 1.5, head_width=0.15, head_length=0.08, 
             fc='black', ec='black', linestyle='--', linewidth=1)
    
    plt.tight_layout()
    plt.savefig('evaluation_results/flowchart_3_signal_flagging.png', 
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print("✓ Generated flowchart_3_signal_flagging.png")

def create_flowchart_4_risk_prediction():
    """Risk Prediction Flow"""
    fig, ax = plt.subplots(figsize=(16, 20))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 22)
    ax.axis('off')
    
    ax.text(5, 21, 'Risk Prediction Flow\n(RiskPredictionModel)', 
            ha='center', va='top', fontsize=18, fontweight='bold')
    
    boxes = [
        (5, 19.5, 'Risk Prediction\n(RiskPredictionModel)', '#F5F5F5'),
        (5, 18, 'extract_features(report_data)\n- Extract 6 features:\n  * FBS, CHOLESTEROL, WBC\n  * HEMOGLOBIN, SGOT, SGPT', '#E8F5E9'),
        (5, 16, 'Check if models loaded:\n- nn_model exists?\n- xgb_model exists?', '#FFF9C4'),
        (5, 14, 'Neural Network Prediction\n- Forward pass\n- Sigmoid activation\n- Output: [diabetes, ascvd, liver]', '#E8F5E9'),
        (5, 12, 'XGBoost Prediction\n- predict_proba()\n- Output: probabilities', '#E8F5E9'),
        (5, 10, 'Ensemble (Weighted Avg)\n- NN weight: 0.6\n- XGBoost weight: 0.4\n- Final predictions', '#E1F5FE'),
        (5, 8, 'Triage Classification:\n- score >= 0.7 → urgent\n- score >= 0.4 → book_48h\n- else → monitor', '#FFF9C4'),
        (5, 5.5, 'Fallback Prediction\n(if models not loaded)\n- Simple threshold-based\n- Formula-based scoring', '#FFEBEE'),
        (5, 3.5, 'Return:\n- diabetes_risk {score, triage}\n- ascvd_risk {score, triage}\n- liver_risk {score, triage}', '#F3E5F5'),
    ]
    
    for x, y, text, color in boxes:
        box = FancyBboxPatch((x-2.5, y-0.6), 5, 1.2, 
                             boxstyle="round,pad=0.1", 
                             facecolor=color, edgecolor='#424242', linewidth=2)
        ax.add_patch(box)
        ax.text(x, y, text, ha='center', va='center', fontsize=11, fontweight='bold', color='#212121')
    
    # Decision diamond with lighter colors
    diamond = mpatches.RegularPolygon((2, 16), 4, radius=0.5, 
                                      orientation=np.pi/4, 
                                      facecolor='#FFCDD2', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond)
    ax.text(2, 16, 'NO', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond2 = mpatches.RegularPolygon((8, 16), 4, radius=0.5, 
                                       orientation=np.pi/4, 
                                       facecolor='#C8E6C9', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond2)
    ax.text(8, 16, 'YES', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    # Arrows
    ax.arrow(5, 19.1, 0, -0.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 17.6, 0, -0.4, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 16, -2.5, -1.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 16, 2.5, -0.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 13.6, 0, -0.4, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 11.6, 0, -0.4, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 9.6, 0, -0.4, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 7.6, 0, -1.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 5.1, 0, -0.4, head_width=0.15, head_length=0.08, fc='black', ec='black')
    
    plt.tight_layout()
    plt.savefig('evaluation_results/flowchart_4_risk_prediction.png', 
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print("✓ Generated flowchart_4_risk_prediction.png")

def create_flowchart_5_therapy_recommendation():
    """Therapy Recommendation Flow"""
    fig, ax = plt.subplots(figsize=(16, 18))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 20)
    ax.axis('off')
    
    ax.text(5, 19, 'Therapy Recommendation Flow\n(run_therapy_recommendation)', 
            ha='center', va='top', fontsize=18, fontweight='bold')
    
    boxes = [
        (5, 17.5, 'run_therapy_recommendation\n(critical_signals, report_data, lang_code)', '#F5F5F5'),
        (5, 16, 'Check if critical_signals\nexists and not empty', '#FFF9C4'),
        (5, 14.5, 'For each signal:\n- Extract signal key\n- Get therapy data', '#E8F5E9'),
        (5, 13, 'Check evidence_therapy:\nget_evidence_based_yoga()', '#FFF9C4'),
        (5, 11.5, 'Use evidence-based:\n- yoga_poses (limit 3)\n- pranayama\n- lifestyle tips\n- evidence_sources', '#E8F5E9'),
        (5, 10, 'Check CULTURAL_GUIDELINES\n- condition\n- layman_tip\n- natural_therapy', '#E8F5E9'),
        (5, 8.5, 'Combine therapies:\n- Merge yoga poses\n- Merge pranayama\n- Merge lifestyle tips\n- Limit: 3 yoga, 4 pranayama', '#E1F5FE'),
        (5, 7, 'If multiple signals:\n- Create combined therapy\n- Aggregate all poses', '#E1F5FE'),
        (5, 5.5, 'Translate therapy:\ntranslate_therapy_recommendation()', '#FFF9C4'),
        (5, 4, 'General Wellness:\n- Default yoga poses (3)\n- Basic pranayama\n- Lifestyle tips', '#FFEBEE'),
        (5, 2.5, 'Return therapy object:\n- condition\n- layman_tip\n- natural_therapy\n- evidence_sources', '#F3E5F5'),
    ]
    
    for x, y, text, color in boxes:
        box = FancyBboxPatch((x-2.5, y-0.5), 5, 1, 
                             boxstyle="round,pad=0.1", 
                             facecolor=color, edgecolor='#424242', linewidth=2)
        ax.add_patch(box)
        ax.text(x, y, text, ha='center', va='center', fontsize=11, fontweight='bold', color='#212121')
    
    # Decision diamonds with lighter colors
    diamond1 = mpatches.RegularPolygon((2, 16), 4, radius=0.5, 
                                       orientation=np.pi/4, 
                                       facecolor='#FFCDD2', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond1)
    ax.text(2, 16, 'NO', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond2 = mpatches.RegularPolygon((8, 16), 4, radius=0.5, 
                                       orientation=np.pi/4, 
                                       facecolor='#C8E6C9', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond2)
    ax.text(8, 16, 'YES', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond3 = mpatches.RegularPolygon((2, 13), 4, radius=0.5, 
                                       orientation=np.pi/4, 
                                       facecolor='#FFCDD2', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond3)
    ax.text(2, 13, 'NOT EXISTS', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    diamond4 = mpatches.RegularPolygon((8, 13), 4, radius=0.5, 
                                       orientation=np.pi/4, 
                                       facecolor='#C8E6C9', edgecolor='#424242', linewidth=2)
    ax.add_patch(diamond4)
    ax.text(8, 13, 'EXISTS', ha='center', va='center', fontsize=10, fontweight='bold', color='#212121')
    
    # Arrows
    for i in range(len(boxes)-1):
        if i == 1 or i == 2:
            continue
        ax.arrow(5, boxes[i][1]-0.5, 0, -0.7, 
                head_width=0.15, head_length=0.08, fc='black', ec='black')
    
    # Side arrows
    ax.arrow(5, 16, -2.5, -1.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 16, 2.5, -0.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 13, -2.5, -0.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    ax.arrow(5, 13, 2.5, -0.5, head_width=0.15, head_length=0.08, fc='black', ec='black')
    
    plt.tight_layout()
    plt.savefig('evaluation_results/flowchart_5_therapy_recommendation.png', 
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print("✓ Generated flowchart_5_therapy_recommendation.png")

def main():
    """Generate all flowcharts"""
    import os
    os.makedirs('evaluation_results', exist_ok=True)
    
    print("Generating PNG flowcharts...")
    print("=" * 60)
    
    create_flowchart_1_main_application()
    create_flowchart_2_ocr()
    create_flowchart_3_signal_flagging()
    create_flowchart_4_risk_prediction()
    create_flowchart_5_therapy_recommendation()
    
    print("=" * 60)
    print("\nAll flowcharts generated successfully!")
    print("Location: evaluation_results/")
    print("\nGenerated files:")
    print("  - flowchart_1_main_application.png")
    print("  - flowchart_2_ocr_processing.png")
    print("  - flowchart_3_signal_flagging.png")
    print("  - flowchart_4_risk_prediction.png")
    print("  - flowchart_5_therapy_recommendation.png")

if __name__ == "__main__":
    main()

