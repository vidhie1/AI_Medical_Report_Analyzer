"""
Centralized model loading system with GPU/CPU detection and fallback to simulation.
"""
import os
import torch
import logging
from typing import Optional, Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Device detection
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
logger.info(f"Using device: {DEVICE}")

# Model state tracking
MODEL_STATE = {
    "ocr": {"loaded": False, "model": None},
    "ner": {"loaded": False, "model": None},
    "risk": {"loaded": False, "model": None},
    "summarization": {"loaded": False, "model": None},
}

def load_ocr_model(model_path: Optional[str] = None) -> Optional[Any]:
    """Load OCR model if available."""
    try:
        if MODEL_STATE["ocr"]["loaded"]:
            return MODEL_STATE["ocr"]["model"]
        
        from models.ocr.ocr_model import MedicalOCRModel
        # Load model (with fine-tuned checkpoint if available, otherwise base model)
        model = MedicalOCRModel(model_path if (model_path and os.path.exists(model_path)) else None)
        MODEL_STATE["ocr"]["model"] = model
        MODEL_STATE["ocr"]["loaded"] = True
        logger.info(f"OCR model loaded successfully (fine-tuned: {model_path and os.path.exists(model_path) if model_path else False})")
        return model
    except Exception as e:
        logger.warning(f"Failed to load OCR model: {e}. Using simulation fallback.")
    
    MODEL_STATE["ocr"]["loaded"] = False
    return None

def load_ner_model(model_path: Optional[str] = None) -> Optional[Any]:
    """Load NER model if available."""
    try:
        if MODEL_STATE["ner"]["loaded"]:
            return MODEL_STATE["ner"]["model"]
        
        from models.ner.ner_model import MedicalNERModel
        # Load model (with fine-tuned checkpoint if available, otherwise base model)
        model = MedicalNERModel(model_path if (model_path and os.path.exists(model_path)) else None)
        MODEL_STATE["ner"]["model"] = model
        MODEL_STATE["ner"]["loaded"] = True
        logger.info(f"NER model loaded successfully (fine-tuned: {model_path and os.path.exists(model_path) if model_path else False})")
        return model
    except Exception as e:
        logger.warning(f"Failed to load NER model: {e}. Using simulation fallback.")
    
    MODEL_STATE["ner"]["loaded"] = False
    return None

def load_risk_model(model_path: Optional[str] = None) -> Optional[Any]:
    """Load Risk Prediction model if available."""
    try:
        if MODEL_STATE["risk"]["loaded"]:
            return MODEL_STATE["risk"]["model"]
        
        if model_path and os.path.exists(model_path):
            from models.risk.risk_model import RiskPredictionModel
            model = RiskPredictionModel(model_path)
            MODEL_STATE["risk"]["model"] = model
            MODEL_STATE["risk"]["loaded"] = True
            logger.info("Risk model loaded successfully")
            return model
    except Exception as e:
        logger.warning(f"Failed to load Risk model: {e}. Using simulation fallback.")
    
    MODEL_STATE["risk"]["loaded"] = False
    return None

def load_summarization_model(model_path: Optional[str] = None) -> Optional[Any]:
    """Load Summarization model if available."""
    try:
        if MODEL_STATE["summarization"]["loaded"]:
            return MODEL_STATE["summarization"]["model"]
        
        from models.summarization.summarizer_model import LaymanSummarizer
        # Load model (with fine-tuned checkpoint if available, otherwise base model)
        model = LaymanSummarizer(model_path if (model_path and os.path.exists(model_path)) else None)
        MODEL_STATE["summarization"]["model"] = model
        MODEL_STATE["summarization"]["loaded"] = True
        logger.info(f"Summarization model loaded successfully (fine-tuned: {model_path and os.path.exists(model_path) if model_path else False})")
        return model
    except Exception as e:
        logger.warning(f"Failed to load Summarization model: {e}. Using simulation fallback.")
    
    MODEL_STATE["summarization"]["loaded"] = False
    return None

def get_model_status() -> Dict[str, bool]:
    """Get status of all models."""
    return {
        "ocr": MODEL_STATE["ocr"]["loaded"],
        "ner": MODEL_STATE["ner"]["loaded"],
        "risk": MODEL_STATE["risk"]["loaded"],
        "summarization": MODEL_STATE["summarization"]["loaded"],
        "device": str(DEVICE),
    }

def initialize_all_models(checkpoint_dir: str = "training/checkpoints") -> None:
    """Attempt to load all models from checkpoints directory."""
    logger.info("Initializing all models...")
    
    ocr_path = os.path.join(checkpoint_dir, "ocr", "best_model")
    ner_path = os.path.join(checkpoint_dir, "ner", "best_model")
    risk_path = os.path.join(checkpoint_dir, "risk", "best_model.pkl")
    summarization_path = os.path.join(checkpoint_dir, "summarization", "best_model")
    
    load_ocr_model(ocr_path if os.path.exists(ocr_path) else None)
    load_ner_model(ner_path if os.path.exists(ner_path) else None)
    load_risk_model(risk_path if os.path.exists(risk_path) else None)
    load_summarization_model(summarization_path if os.path.exists(summarization_path) else None)
    
    status = get_model_status()
    logger.info(f"Model initialization complete. Status: {status}")

