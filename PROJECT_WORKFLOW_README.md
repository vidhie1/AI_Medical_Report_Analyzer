# AI Medical Report Analyzer - Complete Workflow Documentation (A-Z)

## Table of Contents
1. [Overview](#overview)
2. [Complete Workflow (A-Z)](#complete-workflow-a-z)
3. [File Structure & Code Locations](#file-structure--code-locations)
4. [Technical Details](#technical-details)

---

## Overview

This document provides a complete A-Z walkthrough of the AI Medical Report Analyzer project, from file upload to PDF generation, including all intermediate steps and the exact file locations where each logic is implemented.

---

## Complete Workflow (A-Z)

### **A. File Upload & Validation**

**Location:** `templates/index.html` (Lines 1150-1210), `app.py` (Lines 1744-1757)

**Process:**
1. User selects a medical report file (PDF or image) via HTML file input
2. User selects language preference (EN, HI, MR, TA, TE)
3. Frontend JavaScript validates file selection
4. FormData is created with file and language code
5. POST request sent to `/analyze` endpoint

**Code Files:**
- **Frontend:** `templates/index.html` - File input handling, form submission
- **Backend:** `app.py` - `@app.route('/analyze', methods=['POST'])` function validates file upload

---

### **B. File Saving & Security**

**Location:** `app.py` (Lines 1763-1769)

**Process:**
1. Server receives file via Flask `request.files`
2. Filename is sanitized using `secure_filename()` to prevent path traversal
3. `uploads/` directory is created if it doesn't exist
4. File is saved temporarily to `uploads/{filename}`
5. File path is stored for OCR processing

**Code Files:**
- **Backend:** `app.py` - File saving logic in `analyze_report()` function

---

### **C. OCR (Optical Character Recognition) Processing**

**Location:** `app.py` (Lines 310-400), `utils/ocr_utils.py` (Lines 685-727), `models/ocr/ocr_model.py`

**Process:**
1. **Priority 1:** Deep Learning OCR Model (`models/ocr/ocr_model.py`)
   - Uses trained medical OCR model if available
   - Extracts text from medical report images/PDFs
   
2. **Priority 2:** OCR Utilities (`utils/ocr_utils.py`)
   - `process_uploaded_file()` function handles file processing
   - For PDFs: Uses `pdf2image` + `pytesseract` or `EasyOCR`
   - For Images: Uses `pytesseract` or `EasyOCR`
   - Extracts raw text from document
   
3. **Priority 3:** Filename-based extraction (fallback)
   - If OCR fails, tries to extract values from filename
   - Uses `extract_from_filename()` function

**Code Files:**
- **Main OCR Logic:** `app.py` - `run_ocr()` function (Lines 310-400)
- **OCR Utilities:** `utils/ocr_utils.py` - `process_uploaded_file()`, `extract_text_from_pdf()`, `extract_text_from_image()`
- **OCR Model:** `models/ocr/ocr_model.py` - `MedicalOCRModel` class
- **Model Loader:** `models/model_loader.py` - `load_ocr_model()` function

**Key Functions:**
- `process_uploaded_file(file_path, lab_ranges)` - Main OCR processing
- `extract_text_from_pdf(file_path)` - PDF text extraction
- `extract_text_from_image(file_path)` - Image text extraction
- `extract_from_filename(file_path, lab_ranges)` - Filename fallback

---

### **D. Lab Value Extraction**

**Location:** `utils/ocr_utils.py` (Lines 266-627)

**Process:**
1. Raw OCR text is passed to `extract_lab_values_from_text()`
2. Enhanced regex patterns match lab test names and values
3. Patterns handle multiple formats:
   - "Hemoglobin: 15.6 g/dL"
   - "WBC Count: 8.26 10³/μL"
   - "Red cell count: 5.9 - H"
   - "Platelet Count: 402 10³/μL"
   - "RDW-CV: 13.2"
4. Unit conversion is performed:
   - 10³/μL → cells/mcL (multiply by 1000)
   - 10⁶/μL → mill/cumm (multiply by 1,000,000)
5. Extracted values are validated against reasonable ranges
6. Returns dictionary: `{"HEMOGLOBIN": "15.6 g/dL", "WBC": "8260 cells/mcL", ...}`

**Code Files:**
- **Extraction Logic:** `utils/ocr_utils.py` - `extract_lab_values_from_text()` function (Lines 266-627)
- **Pattern Definitions:** `utils/ocr_utils.py` - Patterns dictionary (Lines 279-405)
- **Unit Conversion:** `utils/ocr_utils.py` - Unit conversion logic (Lines 569-621)

**Supported Tests:**
- FBS (Fasting Blood Sugar)
- CHOLESTEROL
- WBC (White Blood Cell Count)
- HEMOGLOBIN
- SGOT (AST)
- SGPT (ALT)
- RBC (Red Blood Cell Count)
- RDW (Red Cell Distribution Width)
- PLATELET
- MCV, MCH, MCHC (CBC parameters)

---

### **E. Named Entity Recognition (NER)**

**Location:** `app.py` (Lines 402-428), `models/ner/ner_model.py`

**Process:**
1. OCR text and extracted lab values are passed to `run_ner()`
2. **Priority 1:** BioClinicalBERT NER Model (`models/ner/ner_model.py`)
   - Uses trained medical NER model to identify entities
   - Extracts: Patient names, dates, test names, values, units
   
3. **Priority 2:** Simulation/Pattern-based NER (fallback)
   - Uses regex patterns to identify medical entities
   - Extracts basic entities from text

**Code Files:**
- **NER Logic:** `app.py` - `run_ner()` function (Lines 402-428)
- **NER Model:** `models/ner/ner_model.py` - `MedicalNERModel` class
- **Model Loader:** `models/model_loader.py` - `load_ner_model()` function

**Extracted Entities:**
- Patient names
- Test dates
- Test names
- Lab values
- Units
- Medical conditions

---

### **F. Signal Flagging (Critical Value Detection)**

**Location:** `app.py` (Lines 430-502)

**Process:**
1. Extracted lab values are passed to `flag_signals()`
2. Each value is compared against `LAB_RANGES` dictionary
3. Critical signals are identified:
   - **High values:** Above normal range
   - **Low values:** Below normal range
4. Unit conversions are handled for different formats
5. Returns list of critical signals: `[{"signal": "High RBC", "value": "5.9 mill/cumm", "key": "high_rbc"}, ...]`

**Code Files:**
- **Signal Logic:** `app.py` - `flag_signals()` function (Lines 430-502)
- **Lab Ranges:** `app.py` - `LAB_RANGES` dictionary (Lines 95-110)

**Signal Types:**
- `high_glucose` - High Fasting Blood Sugar
- `high_cholesterol` - High Total Cholesterol
- `high_wbc` / `low_wbc` - White Blood Cell abnormalities
- `low_hemoglobin` / `high_hemoglobin` - Hemoglobin abnormalities
- `high_liver_enzymes` - SGOT/SGPT elevation
- `high_rbc` / `low_rbc` - Red Blood Cell abnormalities
- `high_rdw` / `low_rdw` - RDW abnormalities
- `low_platelet` / `high_platelet` - Platelet abnormalities

---

### **G. Layman Summary Generation (English)**

**Location:** `app.py` (Lines 504-600), `models/summarization/summarizer_model.py`

**Process:**
1. Critical signals and lab values are passed to `generate_layman_summary()`
2. **Priority 1:** Summarization Model (`models/summarization/summarizer_model.py`)
   - Uses trained summarization model to generate plain-language summary
   
3. **Priority 2:** Template-based Summary (fallback)
   - Uses predefined templates to create summary
   - Explains each critical signal in simple terms
   - Provides context about what each test means

**Code Files:**
- **Summary Logic:** `app.py` - `generate_layman_summary()` function (Lines 504-600)
- **Summarization Model:** `models/summarization/summarizer_model.py` - `MedicalSummarizerModel` class
- **Model Loader:** `models/model_loader.py` - `load_summarization_model()` function

**Summary Components:**
- Overview of report findings
- Explanation of critical signals
- Normal vs. abnormal values
- Simple health implications

---

### **H. Therapy Recommendations (Natural Therapy)**

**Location:** `app.py` (Lines 602-900), `utils/yoga_recommendations.py`

**Process:**
1. Critical signals are passed to `run_therapy_recommendation()`
2. For each signal, therapy recommendations are generated:
   - **Yoga Poses:** Evidence-based yoga poses (max 3 per signal)
   - **Pranayama:** Breathing exercises
   - **Lifestyle Tips:** Dietary and lifestyle modifications
3. Recommendations are fetched from `CULTURAL_GUIDELINES` dictionary
4. Yoga pose images are fetched via Pexels API (with Unsplash fallback)
5. Recommendations are translated to selected language

**Code Files:**
- **Therapy Logic:** `app.py` - `run_therapy_recommendation()` function (Lines 602-900)
- **Yoga Recommendations:** `utils/yoga_recommendations.py` - `get_evidence_based_yoga_recommendations()` function
- **Cultural Guidelines:** `app.py` - `CULTURAL_GUIDELINES` dictionary (Lines 112-700)
- **Pose Image Fetching:** `app.py` - `fetch_pose_image()` function (Lines 2645-2720)

**Recommendation Structure:**
```json
{
  "signal_key": {
    "condition": "Condition name",
    "layman_tip": "Simple explanation",
    "natural_therapy": {
      "yoga_poses": ["Pose 1", "Pose 2", "Pose 3"],
      "pranayama": ["Breathing exercise 1"],
      "lifestyle": ["Tip 1", "Tip 2"]
    },
    "pose_images": ["url1", "url2", "url3"]
  }
}
```

---

### **I. Translation (Multi-language Support)**

**Location:** `app.py` (Lines 768-1012, 1359-1730)

**Process:**
1. **UI Translations:** `get_translations(lang_code)` function
   - Returns dictionary of UI element translations
   - Supports: EN, HI, MR, TA, TE
   
2. **Content Translation:** `run_translation()` function
   - Translates summary text to selected language
   - Uses Google Translate API (simulated in development)
   
3. **Signal Translation:** `localize_signals()` function
   - Translates critical signal names to selected language
   
4. **Therapy Translation:** `translate_therapy_recommendation()` function
   - Translates yoga poses, pranayama, lifestyle tips

**Code Files:**
- **Translation Logic:** `app.py` - `run_translation()` function (Lines 1013-1112)
- **UI Translations:** `app.py` - `get_translations()` function (Lines 1359-1730)
- **Signal Localization:** `app.py` - `localize_signals()` function (Lines 1903-1980)
- **Therapy Translation:** `app.py` - `translate_therapy_recommendation()` function (Lines 768-900)
- **Translation API:** `app.py` - `@app.route('/translations/<lang>')` endpoint (Lines 1889-1891)

**Supported Languages:**
- **EN** - English
- **HI** - Hindi (हिंदी)
- **MR** - Marathi (मराठी)
- **TA** - Tamil (தமிழ்)
- **TE** - Telugu (తెలుగు)

---

### **J. Text-to-Speech (TTS) Generation**

**Location:** `app.py` (Lines 1113-1200)

**Process:**
1. Summary text is passed to `run_tts()` function
2. **Priority 1:** Google Text-to-Speech (gTTS)
   - Uses `gtts` library to generate audio
   - Supports multiple languages
   - Generates MP3 audio file
   
3. **Priority 2:** Simulation (fallback)
   - Returns base64-encoded placeholder audio
   - Indicates TTS is not available

**Code Files:**
- **TTS Logic:** `app.py` - `run_tts()` function (Lines 1141-1200)
- **Text Cleaning:** `app.py` - `clean_text_for_tts()` function (Lines 1113-1140)

**TTS Features:**
- Generates audio for translated summary
- Generates audio for English summary
- Returns base64-encoded audio data
- Frontend plays audio via HTML5 audio element

---

### **K. Risk Prediction (Health Insights)**

**Location:** `app.py` (Lines 2189-2387), `models/risk/risk_model.py`

**Process:**
1. Lab values and critical signals are passed to `generate_health_insights()`
2. **Priority 1:** Risk Prediction Model (`models/risk/risk_model.py`)
   - Uses ensemble model (Neural Network + XGBoost)
   - Predicts risks: Diabetes, ASCVD, Liver Disease
   - Returns probability scores and risk levels
   
3. **Priority 2:** Deterministic Rules (fallback)
   - Uses predefined rules based on lab values
   - Calculates risk scores based on thresholds

**Code Files:**
- **Risk Logic:** `app.py` - `generate_health_insights()` function (Lines 2189-2387)
- **Risk Model:** `models/risk/risk_model.py` - `RiskPredictionModel` class
- **Model Loader:** `models/model_loader.py` - `load_risk_model()` function
- **Risk API:** `app.py` - `@app.route('/health_insights', methods=['POST'])` endpoint (Lines 2189-2387)

**Risk Types:**
- **Diabetes Risk:** Based on FBS, HbA1c
- **ASCVD Risk:** Based on Cholesterol, Blood Pressure
- **Liver Disease Risk:** Based on SGOT, SGPT

**Output Format:**
```json
{
  "diabetes_risk": {
    "score": 0.65,
    "level": "moderate",
    "recommendations": [...]
  },
  "ascvd_risk": {...},
  "liver_risk": {...}
}
```

---

### **L. Lab Value Consistency Checker**

**Location:** `utils/consistency_checker.py`, `app.py` (Lines 1818-1830)

**Process:**
1. Extracted lab values are passed to `check_lab_consistency()`
2. System checks for logical inconsistencies:
   - Hemoglobin vs. Hematocrit consistency
   - MCV, MCH, MCHC relationships
   - Platelet count vs. bleeding risk
   - WBC vs. infection markers
3. Warnings are generated for inconsistencies
4. Recommendations are provided to resolve issues

**Code Files:**
- **Consistency Logic:** `utils/consistency_checker.py` - `check_lab_consistency()` function
- **Integration:** `app.py` - Consistency check in `analyze_report()` (Lines 1818-1830)

**Consistency Checks:**
- Hemoglobin/Hematocrit ratio
- MCV/MCH/MCHC relationships
- Platelet count validation
- WBC differential consistency

---

### **M. Test Recommendations**

**Location:** `utils/test_recommendations.py`, `app.py` (Lines 1832-1844)

**Process:**
1. Lab values and critical signals are passed to `get_test_recommendations()`
2. System analyzes missing tests and recommends:
   - Follow-up tests based on abnormal values
   - Complementary tests for diagnosis
   - Monitoring tests for chronic conditions
3. Recommendations include:
   - Test name
   - Reason for recommendation
   - Timeframe (immediate, 1 week, 1 month)
   - Priority (high, medium, low)

**Code Files:**
- **Test Recommendations:** `utils/test_recommendations.py` - `get_test_recommendations()` function
- **Integration:** `app.py` - Test recommendations in `analyze_report()` (Lines 1832-1844)

**Recommendation Types:**
- Follow-up tests for abnormal values
- Complementary diagnostic tests
- Monitoring tests for chronic conditions
- Preventive screening tests

---

### **N. Emergency Action Plan Generation**

**Location:** `utils/emergency_plans.py`, `app.py` (Lines 1846-1858)

**Process:**
1. Critical signals are analyzed for emergency conditions
2. `generate_emergency_action_plan()` creates structured plan:
   - **Do Now:** Immediate actions
   - **Do Today:** Actions within 24 hours
   - **Do This Week:** Actions within 7 days
   - **Go to ER If:** Emergency warning signs
   - **What to Tell Doctor:** Key information
   - **What Not to Do:** Avoidable actions
   - **Additional Info:** Context and notes

**Code Files:**
- **Emergency Plans:** `utils/emergency_plans.py` - `generate_emergency_action_plan()` function
- **Integration:** `app.py` - Emergency plan in `analyze_report()` (Lines 1846-1858)

**Emergency Conditions:**
- Severe anemia (low hemoglobin)
- Critical platelet count
- Severe liver enzyme elevation
- Critical blood sugar levels

---

### **O. Response Assembly & JSON Formatting**

**Location:** `app.py` (Lines 1860-1882)

**Process:**
1. All analysis results are assembled into response dictionary
2. Response includes:
   - `success`: Boolean status
   - `ui_translations`: UI element translations
   - `input_ocr_text`: Raw OCR text
   - `ner_entities`: Extracted entities
   - `critical_signals`: Flagged critical values
   - `layman_summary_en`: English summary
   - `summary_translated`: Translated summary
   - `therapy_recommendations`: Natural therapy recommendations
   - `health_insights`: Risk predictions
   - `tts_audio_translated`: TTS audio (base64)
   - `tts_audio_en`: English TTS audio (base64)
   - `consistency_warnings`: Lab consistency warnings
   - `test_recommendations`: Recommended tests
   - `emergency_plan`: Emergency action plan
3. Response is converted to JSON and sent to frontend

**Code Files:**
- **Response Assembly:** `app.py` - Response dictionary in `analyze_report()` (Lines 1860-1882)

---

### **P. Frontend Display & Rendering**

**Location:** `templates/index.html` (Lines 1200-1600)

**Process:**
1. Frontend receives JSON response from `/analyze` endpoint
2. JavaScript processes response and updates UI:
   - **OCR Text:** Displayed in `#ocr-text` element
   - **Summary (Translated):** Displayed in `#summary-translated` with markdown formatting
   - **Summary (English):** Displayed in `#summary-english` with markdown formatting
   - **Critical Signals:** Rendered as list in `#critical-signals-list`
   - **Therapy Recommendations:** Displayed with yoga pose images
   - **Health Insights:** Risk scores displayed with visual indicators
   - **Consistency Warnings:** Displayed in `#consistency-results`
   - **Test Recommendations:** Displayed in `#test-recommendations-list`
   - **Emergency Plan:** Displayed in `#emergency-plan-content`
3. Medical terms are made clickable for Health Library lookup
4. TTS audio is played via HTML5 audio elements

**Code Files:**
- **Frontend Logic:** `templates/index.html` - JavaScript response handling (Lines 1200-1600)
- **Markdown Formatting:** `templates/index.html` - `formatMarkdown()` function
- **Clickable Terms:** `templates/index.html` - `makeTermsClickable()` function (Lines 1950-2166)

---

### **Q. Health Library Integration**

**Location:** `app.py` (Lines 2760-2800), `templates/index.html` (Lines 1950-2166)

**Process:**
1. Medical terms in summaries are automatically detected
2. Terms are wrapped in clickable spans
3. Clicking a term triggers `showHealthLibraryEntry(termKey)`
4. Frontend fetches health library entry from `/health_library/<term>` endpoint
5. Health library entry is displayed in modal or dedicated section
6. Entry includes: Definition, causes, symptoms, treatment, prevention

**Code Files:**
- **Health Library API:** `app.py` - `@app.route('/health_library/<term>')` endpoint (Lines 2760-2775)
- **Health Library Search:** `app.py` - `@app.route('/health_library/search')` endpoint (Lines 2776-2800)
- **Clickable Terms:** `templates/index.html` - `makeTermsClickable()` function (Lines 1950-2166)
- **Health Library Display:** `templates/index.html` - `showHealthLibraryEntry()` function

---

### **R. Q&A (Question Answering) System**

**Location:** `app.py` (Lines 2389-2643), `templates/index.html` (Lines 1600-1800)

**Process:**
1. User types question in Q&A input field
2. Question is sent to `/qa` endpoint with OCR context
3. **Priority 1:** Gemini API (if available)
   - Uses Google Gemini model for medical Q&A
   - Context includes OCR text and extracted lab values
   
4. **Priority 2:** Pattern-based Q&A (fallback)
   - Uses keyword matching and predefined responses
   - Answers common questions about lab values

**Code Files:**
- **Q&A API:** `app.py` - `@app.route('/qa', methods=['POST'])` endpoint (Lines 2389-2643)
- **Frontend Q&A:** `templates/index.html` - Q&A form handling (Lines 1600-1800)

---

### **S. Yoga Pose Image Fetching**

**Location:** `app.py` (Lines 2645-2720)

**Process:**
1. For each yoga pose recommendation, `fetch_pose_image()` is called
2. **Priority 1:** Pexels API
   - Searches for yoga pose images using Pexels API
   - Returns high-quality yoga pose images
   
3. **Priority 2:** Unsplash (fallback)
   - Uses Unsplash source API as fallback
   
4. **Priority 3:** Generic placeholder (final fallback)
   - Returns generic yoga image if APIs fail

**Code Files:**
- **Pose Image Fetching:** `app.py` - `fetch_pose_image()` function (Lines 2645-2720)
- **Pose Image API:** `app.py` - `@app.route('/pose_image')` endpoint (Lines 2645-2720)

---

### **T. PDF Export Generation**

**Location:** `templates/index.html` (Lines 800-1000)

**Process:**
1. User clicks "Export PDF" button
2. Frontend JavaScript uses `jsPDF` and `html2canvas` libraries
3. HTML content is captured as canvas image
4. Canvas is converted to PDF using jsPDF
5. PDF is downloaded with filename: `medical_report_analysis_YYYY-MM-DD.pdf`

**Code Files:**
- **PDF Export:** `templates/index.html` - `exportToPDF()` function (Lines 800-1000)
- **Libraries:** jsPDF, html2canvas (loaded via CDN)

**PDF Contents:**
- Patient report analysis
- Critical signals
- Layman summary (translated)
- Therapy recommendations
- Health insights
- Test recommendations
- Emergency action plan (if applicable)

---

### **U. Print Functionality**

**Location:** `templates/index.html` (Lines 1000-1100)

**Process:**
1. User clicks "Print" button
2. `window.print()` is called
3. Browser print dialog opens
4. Print stylesheet (`@media print`) hides non-essential elements
5. Only analysis content is printed

**Code Files:**
- **Print Function:** `templates/index.html` - `printReport()` function (Lines 1000-1100)
- **Print Styles:** `templates/index.html` - `@media print` CSS (Lines 82-100)

---

### **V. Copy Summary to Clipboard**

**Location:** `templates/index.html` (Lines 1100-1200)

**Process:**
1. User clicks "Copy Summary" button
2. JavaScript copies translated summary text to clipboard
3. Success message is displayed to user

**Code Files:**
- **Copy Function:** `templates/index.html` - `copySummaryToClipboard()` function (Lines 1100-1200)

---

### **W. File Cleanup**

**Location:** `app.py` (Lines 1774-1779)

**Process:**
1. After OCR processing, temporary uploaded file is deleted
2. `uploads/` directory is cleaned up
3. Prevents disk space accumulation

**Code Files:**
- **Cleanup Logic:** `app.py` - File deletion in `analyze_report()` (Lines 1774-1779)

---

### **X. Error Handling & Logging**

**Location:** Throughout `app.py` and `templates/index.html`

**Process:**
1. Try-except blocks catch errors at each step
2. Errors are logged to console with detailed messages
3. User-friendly error messages are displayed in UI
4. Graceful degradation: System continues with fallback methods if primary methods fail

**Code Files:**
- **Error Handling:** `app.py` - Try-except blocks throughout
- **Frontend Error Handling:** `templates/index.html` - Error message display

---

### **Y. Model Loading & Initialization**

**Location:** `models/model_loader.py`, `app.py` (Lines 2790-2794)

**Process:**
1. On server startup, `initialize_all_models()` is called
2. Models are loaded lazily (on first use) or eagerly (on startup)
3. Model status is tracked and available via `/model_status` endpoint
4. If models fail to load, simulation fallbacks are used

**Code Files:**
- **Model Loader:** `models/model_loader.py` - `initialize_all_models()`, `load_ocr_model()`, `load_ner_model()`, `load_risk_model()`, `load_summarization_model()`
- **Model Status:** `app.py` - `@app.route('/model_status')` endpoint (Lines 1894-1900)
- **Initialization:** `app.py` - Model initialization in `if __name__ == '__main__'` (Lines 2790-2794)

---

### **Z. Server Startup & Configuration**

**Location:** `app.py` (Lines 2785-2802)

**Process:**
1. Flask application is initialized
2. Models are initialized (if available)
3. Server starts on `0.0.0.0:5000` (accessible from all interfaces)
4. Debug mode is enabled for development
5. Server logs startup message with access URLs

**Code Files:**
- **Server Startup:** `app.py` - `if __name__ == '__main__'` block (Lines 2785-2802)
- **Flask App:** `app.py` - `app = Flask(__name__)` (Line 79)

**Access URLs:**
- `http://127.0.0.1:5000`
- `http://localhost:5000`
- `http://0.0.0.0:5000`

---

## File Structure & Code Locations

### **Main Application Files**

| File | Purpose | Key Functions |
|------|---------|---------------|
| `app.py` | Main Flask application | `analyze_report()`, `run_ocr()`, `run_ner()`, `flag_signals()`, `generate_layman_summary()`, `run_therapy_recommendation()`, `run_translation()`, `run_tts()`, `generate_health_insights()` |
| `templates/index.html` | Frontend UI | File upload, response display, PDF export, print, copy, Q&A, Health Library |

### **Utility Modules**

| File | Purpose | Key Functions |
|------|---------|---------------|
| `utils/ocr_utils.py` | OCR processing | `process_uploaded_file()`, `extract_text_from_pdf()`, `extract_text_from_image()`, `extract_lab_values_from_text()`, `extract_from_filename()` |
| `utils/yoga_recommendations.py` | Yoga recommendations | `get_evidence_based_yoga_recommendations()`, `get_health_library_entry()`, `search_health_library()` |
| `utils/consistency_checker.py` | Lab consistency | `check_lab_consistency()` |
| `utils/test_recommendations.py` | Test recommendations | `get_test_recommendations()` |
| `utils/emergency_plans.py` | Emergency plans | `generate_emergency_action_plan()` |

### **Model Files**

| File | Purpose | Key Classes/Functions |
|------|---------|----------------------|
| `models/model_loader.py` | Model loading | `load_ocr_model()`, `load_ner_model()`, `load_risk_model()`, `load_summarization_model()`, `initialize_all_models()`, `get_model_status()` |
| `models/ocr/ocr_model.py` | OCR model | `MedicalOCRModel` |
| `models/ner/ner_model.py` | NER model | `MedicalNERModel` |
| `models/risk/risk_model.py` | Risk prediction | `RiskPredictionModel` |
| `models/summarization/summarizer_model.py` | Summarization | `MedicalSummarizerModel` |

### **Configuration & Data**

| File | Purpose | Contents |
|------|---------|----------|
| `requirements.txt` | Python dependencies | All required packages |
| `LAB_RANGES` (in `app.py`) | Lab value ranges | Normal ranges for all tests |
| `CULTURAL_GUIDELINES` (in `app.py`) | Therapy recommendations | Yoga poses, pranayama, lifestyle tips for each signal |

---

## Technical Details

### **API Endpoints**

| Endpoint | Method | Purpose | Location |
|----------|--------|---------|----------|
| `/` | GET | Main page | `app.py` Line 1733 |
| `/analyze` | POST | Main analysis pipeline | `app.py` Line 1744 |
| `/translations/<lang>` | GET | Get UI translations | `app.py` Line 1889 |
| `/model_status` | GET | Get model status | `app.py` Line 1894 |
| `/health_insights` | POST | Risk prediction | `app.py` Line 2189 |
| `/qa` | POST | Question answering | `app.py` Line 2389 |
| `/pose_image` | GET | Fetch yoga pose image | `app.py` Line 2645 |
| `/health_library/<term>` | GET | Get health library entry | `app.py` Line 2760 |
| `/health_library/search` | GET | Search health library | `app.py` Line 2776 |

### **Data Flow Diagram**

```
User Upload → File Save → OCR → Lab Extraction → Signal Flagging
                                                      ↓
PDF Export ← Frontend Display ← JSON Response ← Summary Generation
                                                      ↓
                                              Therapy Recommendations
                                                      ↓
                                              Translation & TTS
                                                      ↓
                                              Risk Prediction
                                                      ↓
                                              Consistency Check
                                                      ↓
                                              Test Recommendations
                                                      ↓
                                              Emergency Plan
```

### **Key Technologies**

- **Backend:** Flask (Python)
- **Frontend:** HTML, CSS (Tailwind), JavaScript
- **OCR:** pytesseract, EasyOCR, pdf2image
- **ML Models:** PyTorch, Transformers (BioClinicalBERT)
- **TTS:** gTTS (Google Text-to-Speech)
- **Translation:** Google Translate API (simulated)
- **PDF Export:** jsPDF, html2canvas
- **Image API:** Pexels API, Unsplash

---

## Summary

This project implements a complete end-to-end medical report analysis system:

1. **File Upload** → User uploads medical report (PDF/image)
2. **OCR Processing** → Text extraction from document
3. **Lab Value Extraction** → Structured data extraction using regex patterns
4. **Signal Flagging** → Critical value detection
5. **Summary Generation** → Plain-language summary
6. **Therapy Recommendations** → Natural therapy suggestions
7. **Translation** → Multi-language support (5 languages)
8. **TTS** → Audio generation for summaries
9. **Risk Prediction** → Health risk assessment
10. **Consistency Check** → Lab value validation
11. **Test Recommendations** → Follow-up test suggestions
12. **Emergency Plans** → Action plans for critical conditions
13. **Frontend Display** → User-friendly UI rendering
14. **PDF Export** → Report export functionality
15. **Q&A System** → Interactive question answering
16. **Health Library** → Medical term definitions

All components are modular, with fallback mechanisms ensuring the system works even if primary methods fail.

---

**Last Updated:** 2025-01-27
**Version:** 1.0

