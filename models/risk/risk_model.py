"""
Risk Prediction Model: Ensemble of Neural Network and XGBoost.
"""
import os
import torch
import torch.nn as nn
import pickle
import numpy as np
from typing import Dict, Optional
import xgboost as xgb

class RiskNN(nn.Module):
    """Neural network for risk prediction."""
    
    def __init__(self, input_dim=6):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Dropout(0.2),
        )
        self.diabetes_head = nn.Linear(32, 1)
        self.ascvd_head = nn.Linear(32, 1)
        self.liver_head = nn.Linear(32, 1)
    
    def forward(self, x):
        encoded = self.encoder(x)
        diabetes = torch.sigmoid(self.diabetes_head(encoded))
        ascvd = torch.sigmoid(self.ascvd_head(encoded))
        liver = torch.sigmoid(self.liver_head(encoded))
        return torch.cat([diabetes, ascvd, liver], dim=1)

class RiskPredictionModel:
    """Ensemble model for predicting disease risks from lab values."""
    
    def __init__(self, model_path: Optional[str] = None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.nn_model = None
        self.xgb_model = None
        
        if model_path and os.path.exists(model_path):
            # Load trained models
            nn_path = model_path.replace('.pkl', '_nn.pt').replace('best_model.pkl', 'best_nn.pt')
            if os.path.exists(nn_path):
                self.nn_model = RiskNN()
                self.nn_model.load_state_dict(torch.load(nn_path, map_location=self.device))
                self.nn_model.to(self.device)
                self.nn_model.eval()
            
            if os.path.exists(model_path):
                with open(model_path, 'rb') as f:
                    self.xgb_model = pickle.load(f)
        else:
            # Initialize untrained models (for training)
            self.nn_model = RiskNN()
            self.xgb_model = xgb.XGBClassifier()
    
    def extract_features(self, report_data: Dict) -> np.ndarray:
        """Extract numerical features from report data."""
        features = []
        lab_mapping = {
            "FBS": 0,
            "CHOLESTEROL": 1,
            "WBC": 2,
            "HEMOGLOBIN": 3,
            "SGOT": 4,
            "SGPT": 5
        }
        
        feature_vector = np.zeros(6)
        for key, value_str in report_data.items():
            if key in lab_mapping:
                try:
                    value = float(value_str.split()[0])
                    feature_vector[lab_mapping[key]] = value
                except:
                    pass
        
        return feature_vector
    
    def predict(self, report_data: Dict) -> Dict:
        """Predict risks for diabetes, ASCVD, and liver."""
        features = self.extract_features(report_data)
        
        if self.nn_model is None or self.xgb_model is None:
            # Fallback: use simple threshold-based prediction
            return self._fallback_predict(report_data)
        
        # NN prediction
        with torch.no_grad():
            x = torch.FloatTensor(features).unsqueeze(0).to(self.device)
            nn_preds = self.nn_model(x).cpu().numpy()[0]
        
        # XGBoost prediction
        xgb_preds = self.xgb_model.predict_proba(features.reshape(1, -1))[:, 1::2].flatten()[:3]
        
        # Ensemble (weighted average)
        weights = [0.6, 0.4]  # NN weight, XGBoost weight
        ensemble_preds = weights[0] * nn_preds + weights[1] * xgb_preds
        
        def triage(score):
            if score >= 0.7:
                return "urgent_visit"
            if score >= 0.4:
                return "book_within_48h"
            return "monitor_and_lifestyle"
        
        return {
            "diabetes_risk": {"score": float(ensemble_preds[0]), "triage": triage(ensemble_preds[0])},
            "ascvd_risk": {"score": float(ensemble_preds[1]), "triage": triage(ensemble_preds[1])},
            "liver_risk": {"score": float(ensemble_preds[2]), "triage": triage(ensemble_preds[2])},
            "advice": {
                "urgent_visit": "Book an urgent doctor visit; consider ER if symptoms present.",
                "book_within_48h": "Book a primary care appointment within 48 hours.",
                "monitor_and_lifestyle": "Monitor and follow lifestyle recommendations; re-test as advised.",
            }
        }
    
    def _fallback_predict(self, report_data: Dict) -> Dict:
        """Fallback threshold-based prediction."""
        try:
            fbs = float(report_data.get("FBS", "0").split()[0])
        except:
            fbs = 0.0
        try:
            chol = float(report_data.get("CHOLESTEROL", "0").split()[0])
        except:
            chol = 0.0
        try:
            sgpt = float(report_data.get("SGPT", "0").split()[0])
            sgot = float(report_data.get("SGOT", "0").split()[0])
            liver_enzyme = max(sgpt, sgot)
        except:
            liver_enzyme = 0.0
        
        diabetes_risk = min(0.99, max(0.01, (fbs - 70) / 100)) if fbs else 0.05
        ascvd_proxy = min(0.99, max(0.01, (chol - 125) / 150)) if chol else 0.05
        liver_risk = min(0.99, max(0.01, (liver_enzyme - 40) / 80)) if liver_enzyme else 0.05
        
        def triage(score):
            if score >= 0.7:
                return "urgent_visit"
            if score >= 0.4:
                return "book_within_48h"
            return "monitor_and_lifestyle"
        
        return {
            "diabetes_risk": {"score": round(diabetes_risk, 2), "triage": triage(diabetes_risk)},
            "ascvd_risk": {"score": round(ascvd_proxy, 2), "triage": triage(ascvd_proxy)},
            "liver_risk": {"score": round(liver_risk, 2), "triage": triage(liver_risk)},
            "advice": {
                "urgent_visit": "Book an urgent doctor visit; consider ER if symptoms present.",
                "book_within_48h": "Book a primary care appointment within 48 hours.",
                "monitor_and_lifestyle": "Monitor and follow lifestyle recommendations; re-test as advised.",
            }
        }

