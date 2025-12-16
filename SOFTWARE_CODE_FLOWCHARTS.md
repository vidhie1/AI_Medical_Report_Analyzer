# Software Code Flowcharts
## Medical Report Analysis System

---

## 1. Main Application Flow (analyze_report Endpoint)

```
┌─────────────────────────────────────────────────────────────┐
│                    POST /analyze                             │
│              (analyze_report function)                       │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
           ┌───────────────────────────┐
           │  Validate File Upload      │
           │  - Check file exists       │
           │  - Get language code      │
           └───────────┬────────────────┘
                       │
                       ▼
           ┌───────────────────────────┐
           │  Save Uploaded File       │
           │  - Create uploads/ dir    │
           │  - Secure filename        │
           └───────────┬────────────────┘
                       │
                       ▼
        ┌──────────────────────────────┐
        │  1. OCR Processing           │
        │     run_ocr()                │
        └───────────┬──────────────────┘
                    │
                    ▼
        ┌──────────────────────────────┐
        │  2. NER Processing           │
        │     run_ner()                │
        └───────────┬──────────────────┘
                    │
                    ▼
        ┌──────────────────────────────┐
        │  3. Signal Flagging          │
        │     flag_signals()           │
        └───────────┬──────────────────┘
                    │
                    ▼
        ┌──────────────────────────────┐
        │  4. Layman Summary           │
        │     generate_layman_summary()│
        └───────────┬──────────────────┘
                    │
                    ▼
        ┌──────────────────────────────┐
        │  5. Therapy Recommendations │
        │     run_therapy_recommendation()│
        └───────────┬──────────────────┘
                    │
                    ▼
        ┌──────────────────────────────┐
        │  6. Health Insights          │
        │     generate_health_insights()│
        └───────────┬──────────────────┘
                    │
                    ▼
        ┌──────────────────────────────┐
        │  7. Risk Predictions         │
        │     Risk Model Prediction   │
        └───────────┬──────────────────┘
                    │
                    ▼
        ┌──────────────────────────────┐
        │  8. Cleanup & Return        │
        │     - Delete temp file      │
        │     - Return JSON response  │
        └──────────────────────────────┘
```

---

## 2. OCR Processing Flow (run_ocr function)

```
┌─────────────────────────────────────────────────────────────┐
│                    run_ocr(filename, file_path)             │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  Check MODELS_AVAILABLE       │
        │  (Priority 1: Trained Model)   │
        └───────────┬───────────────────┘
                    │
                    ├─ YES ──────────────────┐
                    │                         │
                    ▼                         │
        ┌───────────────────────────┐         │
        │  Load OCR Model           │         │
        │  ocr_model.predict()      │         │
        └───────────┬───────────────┘         │
                    │                         │
                    ├─ SUCCESS ───────────────┼─┐
                    │                         │ │
                    ├─ FAIL ──────────────────┘ │
                    │                           │
                    ▼                           │
        ┌───────────────────────────┐           │
        │  Check OCR_UTILS_AVAILABLE │           │
        │  (Priority 2: OCR Utils)   │           │
        └───────────┬───────────────┘           │
                    │                           │
                    ├─ YES ─────────────────────┼─┐
                    │                           │ │
                    ▼                           │ │
        ┌───────────────────────────┐             │ │
        │  process_uploaded_file() │             │ │
        │  - pytesseract            │             │ │
        │  - EasyOCR                │             │ │
        │  - pdf2image              │             │ │
        └───────────┬───────────────┘             │ │
                    │                             │ │
                    ├─ SUCCESS ────────────────────┼─┐
                    │                             │ │
                    ├─ FAIL/Timeout ──────────────┘ │
                    │                               │
                    ▼                               │
        ┌───────────────────────────┐               │
        │  Fallback: File-based     │               │
        │  generate_varied_report()  │               │
        └───────────┬───────────────┘               │
                    │                               │
                    └───────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────────┐
        │  Return:                  │
        │  - raw_ocr_text           │
        │  - report_data (dict)     │
        └───────────────────────────┘
```

---

## 3. Signal Flagging Flow (flag_signals function)

```
┌─────────────────────────────────────────────────────────────┐
│              flag_signals(report_data)                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  Initialize:                 │
        │  - critical_signals = []      │
        │  - Iterate through report_data│
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  For each test in report:    │
        │  - Extract test name (key)    │
        │  - Extract value string      │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Check if test in LAB_RANGES  │
        └───────────┬───────────────────┘
                    │
                    ├─ NO ────────────────────┐
                    │                          │
                    ├─ YES ────────────────────┘
                    │                          │
                    ▼                          │
        ┌───────────────────────────┐          │
        │  Parse value:             │          │
        │  - Extract numeric value  │          │
        │  - Handle units           │          │
        └───────────┬───────────────┘          │
                    │                          │
                    ▼                          │
        ┌───────────────────────────┐          │
        │  Get normal range:         │          │
        │  - low_threshold           │          │
        │  - high_threshold          │          │
        └───────────┬───────────────┘          │
                    │                          │
                    ▼                          │
        ┌───────────────────────────┐          │
        │  Check if value is:        │          │
        │  - Below low threshold?    │          │
        │  - Above high threshold?  │          │
        └───────────┬───────────────┘          │
                    │                          │
                    ├─ ABNORMAL ────────────────┐
                    │                          │
                    ├─ NORMAL ─────────────────┼─┐
                    │                          │ │
                    ▼                          │ │
        ┌───────────────────────────┐          │ │
        │  Determine severity:       │          │ │
        │  - Moderate               │          │ │
        │  - Severe                 │          │ │
        └───────────┬───────────────┘          │ │
                    │                          │ │
                    ▼                          │ │
        ┌───────────────────────────┐          │ │
        │  Add to critical_signals: │          │ │
        │  - test_name              │          │ │
        │  - value                  │          │ │
        │  - status (high/low)      │          │ │
        │  - severity               │          │ │
        │  - normal_range           │          │ │
        └───────────┬───────────────┘          │ │
                    │                          │ │
                    └──────────────────────────┘ │
                    │                            │
                    ▼                            │
        ┌───────────────────────────┐             │
        │  Continue to next test    │             │
        │  (loop)                   │             │
        └───────────┬───────────────┘             │
                    │                            │
                    └────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────────┐
        │  Return critical_signals   │
        └───────────────────────────┘
```

---

## 4. Risk Prediction Flow

```
┌─────────────────────────────────────────────────────────────┐
│         Risk Prediction (RiskPredictionModel)               │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  extract_features(report_data) │
        │  - Extract 6 features:        │
        │    * FBS                      │
        │    * CHOLESTEROL              │
        │    * WBC                      │
        │    * HEMOGLOBIN               │
        │    * SGOT                     │
        │    * SGPT                     │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Check if models loaded:       │
        │  - nn_model exists?            │
        │  - xgb_model exists?           │
        └───────────┬───────────────────┘
                    │
                    ├─ NO ───────────────────────┐
                    │                            │
                    ├─ YES ──────────────────────┘
                    │                            │
                    ▼                            │
        ┌───────────────────────────┐             │
        │  Neural Network Prediction│             │
        │  - Forward pass            │             │
        │  - Sigmoid activation      │             │
        │  - Output: [diabetes,      │             │
        │             ascvd, liver]   │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  XGBoost Prediction       │             │
        │  - predict_proba()        │             │
        │  - Output: probabilities   │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Ensemble (Weighted Avg)  │             │
        │  - NN weight: 0.6          │             │
        │  - XGBoost weight: 0.4    │             │
        │  - Final predictions       │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Triage Classification:    │             │
        │  - score >= 0.7 → urgent  │             │
        │  - score >= 0.4 → book_48h│             │
        │  - else → monitor         │             │
        └───────────┬───────────────┘             │
                    │                             │
                    └────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Fallback Prediction          │
        │  (if models not loaded)       │
        │  - Simple threshold-based     │
        │  - Formula-based scoring      │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Return:                      │
        │  - diabetes_risk {score, triage}│
        │  - ascvd_risk {score, triage}  │
        │  - liver_risk {score, triage}  │
        └───────────────────────────────┘
```

---

## 5. Therapy Recommendation Flow (run_therapy_recommendation)

```
┌─────────────────────────────────────────────────────────────┐
│  run_therapy_recommendation(critical_signals, report_data, │
│                            lang_code)                       │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  Check if critical_signals     │
        │  exists and not empty          │
        └───────────┬───────────────────┘
                    │
                    ├─ NO ───────────────────────┐
                    │                             │
                    ├─ YES ───────────────────────┘
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  For each signal:         │             │
        │  - Extract signal key     │             │
        │  - Get therapy data       │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Check evidence_therapy:  │             │
        │  get_evidence_based_yoga()│             │
        └───────────┬───────────────┘             │
                    │                             │
                    ├─ EXISTS ────────────────────┐
                    │                             │
                    ├─ NOT EXISTS ────────────────┘
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Use evidence-based:        │             │
        │  - yoga_poses (limit 3)     │             │
        │  - pranayama                 │             │
        │  - lifestyle tips            │             │
        │  - evidence_sources          │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Check CULTURAL_GUIDELINES │             │
        │  - condition               │             │
        │  - layman_tip              │             │
        │  - natural_therapy          │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Combine therapies:        │             │
        │  - Merge yoga poses         │             │
        │  - Merge pranayama         │             │
        │  - Merge lifestyle tips      │             │
        │  - Limit: 3 yoga, 4 pranayama│           │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  If multiple signals:      │             │
        │  - Create combined therapy  │             │
        │  - Aggregate all poses     │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Translate therapy:        │             │
        │  translate_therapy_recommendation()│     │
        └───────────┬───────────────┘             │
                    │                             │
                    ├─ NO SIGNALS ────────────────┘
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  General Wellness:          │             │
        │  - Default yoga poses (3)   │             │
        │  - Basic pranayama          │             │
        │  - Lifestyle tips            │             │
        └───────────┬───────────────┘             │
                    │                             │
                    └────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Return therapy object:       │
        │  - condition                  │
        │  - layman_tip                 │
        │  - natural_therapy            │
        │  - evidence_sources           │
        └───────────────────────────────┘
```

---

## 6. Q&A Flow (qa_api function)

```
┌─────────────────────────────────────────────────────────────┐
│                    POST /qa                                │
│              (qa_api function)                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  Extract from payload:        │
        │  - question                   │
        │  - ocr_text (context)        │
        │  - language                    │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Validate question            │
        └───────────┬───────────────────┘
                    │
                    ├─ EMPTY ──────────────────┐
                    │                          │
                    ├─ VALID ──────────────────┘
                    │                          │
                    ▼                          │
        ┌───────────────────────────┐         │
        │  Parse question:           │         │
        │  parse_lab_question()      │         │
        │  - Extract test name       │         │
        │  - Check keywords          │         │
        └───────────┬───────────────┘         │
                    │                          │
                    ▼                          │
        ┌───────────────────────────┐         │
        │  Check question type:      │         │
        │  - Lab-specific?           │         │
        │  - Therapy-related?        │         │
        │  - General health?         │         │
        └───────────┬───────────────┘         │
                    │                          │
                    ├─ LAB-SPECIFIC ───────────┐
                    │                          │
                    ├─ THERAPY ────────────────┼─┐
                    │                          │ │
                    ├─ GENERAL ────────────────┼─┼─┐
                    │                          │ │ │
                    ▼                          │ │ │
        ┌───────────────────────────┐         │ │ │
        │  Lab-specific answer:      │         │ │ │
        │  - Extract lab value       │         │ │ │
        │  - Interpret value         │         │ │ │
        │  - Explain meaning         │         │ │ │
        │  - Provide normal range    │         │ │ │
        └───────────┬───────────────┘         │ │ │
                    │                          │ │ │
                    ▼                          │ │ │
        ┌───────────────────────────┐         │ │ │
        │  Therapy answer:           │         │ │ │
        │  - Retrieve yoga poses     │         │ │ │
        │  - Get pranayama tips      │         │ │ │
        │  - Lifestyle recommendations│         │ │ │
        └───────────┬───────────────┘         │ │ │
                    │                          │ │ │
                    ▼                          │ │ │
        ┌───────────────────────────┐         │ │ │
        │  General health answer:      │         │ │ │
        │  - Retrieve guidelines       │         │ │ │
        │  - Provide explanations      │         │ │ │
        │  - Link to health library    │         │ │ │
        └───────────┬───────────────┘         │ │ │
                    │                          │ │ │
                    └──────────────────────────┘ │ │
                    │                            │ │
                    ▼                            │ │
        ┌───────────────────────────┐           │ │
        │  Format answer:             │           │ │
        │  - Add citations             │           │ │
        │  - Include context           │           │ │
        │  - Translate if needed      │           │ │
        └───────────┬───────────────┘           │ │
                    │                            │ │
                    └────────────────────────────┘ │
                    │                              │
                    └──────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Return JSON:                 │
        │  - success: true              │
        │  - answer: formatted_text     │
        │  - citations: sources          │
        └───────────────────────────────┘
```

---

## 7. Health Insights Flow (generate_health_insights)

```
┌─────────────────────────────────────────────────────────────┐
│  generate_health_insights(report_data, critical_signals,    │
│                          lang_code)                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  Initialize statistics:        │
        │  - total_tests = 0             │
        │  - normal = 0                   │
        │  - abnormal = 0                 │
        │  - high = 0                     │
        │  - low = 0                      │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Process report_data:          │
        │  - Count total tests            │
        │  - Classify each test           │
        │  - Count normal/abnormal        │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Calculate Health Score:        │
        │  score = (normal / total) * 100  │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Determine overall_status:     │
        │  - score >= 90 → excellent    │
        │  - score >= 70 → good          │
        │  - score >= 50 → monitor       │
        │  - score >= 30 → needs_attention│
        │  - else → critical             │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Generate key_findings:        │
        │  - List abnormal tests         │
        │  - Include severity            │
        │  - Add messages                │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Generate recommendations:     │
        │  - Based on findings            │
        │  - Include lifestyle tips       │
        │  - Add action items             │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Risk Prediction:              │
        │  - diabetes_risk                │
        │  - ascvd_risk                  │
        │  - liver_risk                   │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Consistency Check:            │
        │  - check_lab_consistency()     │
        │  - Identify conflicts          │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Test Recommendations:         │
        │  - get_test_recommendations()   │
        │  - Suggest follow-up tests     │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Emergency Plans:              │
        │  - generate_emergency_action_plan()│
        │  - For critical cases           │
        └───────────┬───────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Return health_insights:       │
        │  - overall_status              │
        │  - health_score                 │
        │  - statistics                   │
        │  - key_findings                 │
        │  - recommendations              │
        │  - risk_predictions             │
        └───────────────────────────────┘
```

---

## 8. NER Processing Flow (run_ner function)

```
┌─────────────────────────────────────────────────────────────┐
│              run_ner(ocr_text, report_data)                │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  Check if report_data exists   │
        │  (structured data available)    │
        └───────────┬───────────────────┘
                    │
                    ├─ YES ───────────────────────┐
                    │                             │
                    ├─ NO ────────────────────────┘
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Use structured data:      │             │
        │  - Convert dict to entities │             │
        │  - Format: entity, value,   │             │
        │    type="LAB_VALUE"         │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Use NER Model:            │             │
        │  - Load model              │             │
        │  - Tokenize text            │             │
        │  - Predict labels           │             │
        │  - Extract entities         │             │
        └───────────┬───────────────┘             │
                    │                             │
                    └─────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Return entities list:        │
        │  - entity name                 │
        │  - value                       │
        │  - type                        │
        └───────────────────────────────┘
```

---

## 9. TTS (Text-to-Speech) Flow

```
┌─────────────────────────────────────────────────────────────┐
│              run_tts(text, language_code)                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  Check GTTS_AVAILABLE         │
        └───────────┬───────────────────┘
                    │
                    ├─ YES ───────────────────────┐
                    │                             │
                    ├─ NO ────────────────────────┘
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Clean text:               │             │
        │  - Remove special chars    │             │
        │  - Handle abbreviations    │             │
        │  - Limit length            │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Use gTTS:                │             │
        │  - Create TTS object       │             │
        │  - Set language            │             │
        │  - Generate audio          │             │
        │  - Convert to base64       │             │
        └───────────┬───────────────┘             │
                    │                             │
                    ▼                             │
        ┌───────────────────────────┐             │
        │  Fallback: Synthetic tone  │             │
        │  - Generate WAV tone        │             │
        │  - Convert to base64       │             │
        └───────────┬───────────────┘             │
                    │                             │
                    └─────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Return:                      │
        │  - audio_base64                │
        │  - format (mp3/wav)           │
        └───────────────────────────────┘
```

---

## 10. Pose Image Fetching Flow

```
┌─────────────────────────────────────────────────────────────┐
│        GET /pose_image?name=...&signal_key=...              │
│              (pose_image function)                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │  Check cache (_pose_cache)    │
        └───────────┬───────────────────┘
                    │
                    ├─ FOUND ───────────────────┐
                    │                          │
                    ├─ NOT FOUND ───────────────┘
                    │                          │
                    ▼                          │
        ┌───────────────────────────┐         │
        │  Extract pose name:        │         │
        │  - Remove parentheses      │         │
        │  - Clean for search         │         │
        └───────────┬───────────────┘         │
                    │                          │
                    ▼                          │
        ┌───────────────────────────┐         │
        │  Try Pexels API:           │         │
        │  - Build query             │         │
        │  - Set Authorization       │         │
        │  - Make request            │         │
        └───────────┬───────────────┘         │
                    │                          │
                    ├─ SUCCESS ────────────────┐
                    │                          │
                    ├─ FAIL ───────────────────┘
                    │                          │
                    ▼                          │
        ┌───────────────────────────┐         │
        │  Fallback: Unsplash        │         │
        │  - Build URL               │         │
        │  - Return URL              │         │
        └───────────┬───────────────┘         │
                    │                          │
                    ▼                          │
        ┌───────────────────────────┐         │
        │  Final fallback:           │         │
        │  - Generic yoga image URL  │         │
        └───────────┬───────────────┘         │
                    │                          │
                    └──────────────────────────┘
                    │
                    ▼
        ┌───────────────────────────────┐
        │  Cache result and return:     │
        │  - Store in _pose_cache       │
        │  - Return JSON response       │
        └───────────────────────────────┘
```

---

## Summary

These flowcharts document the code flow for:
1. Main application pipeline
2. OCR processing with fallbacks
3. Signal flagging and validation
4. Risk prediction with ensemble models
5. Therapy recommendation system
6. Q&A bot logic
7. Health insights generation
8. NER entity extraction
9. Text-to-speech generation
10. Image fetching for yoga poses

Each flowchart shows the decision points, function calls, and data flow through the system.

