"""
Medical NER Model using BioClinicalBERT for entity extraction.
"""
import os
import torch
from transformers import AutoTokenizer, AutoModelForTokenClassification
from typing import List, Dict, Optional

class MedicalNERModel:
    """BioClinicalBERT-based NER model for extracting medical entities from lab reports."""
    
    def __init__(self, model_path: Optional[str] = None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        base_model = "emilyalsentzer/Bio_ClinicalBERT"
        
        if model_path and os.path.exists(model_path):
            if os.path.isdir(model_path):
                self.tokenizer = AutoTokenizer.from_pretrained(model_path)
                self.model = AutoModelForTokenClassification.from_pretrained(model_path)
            else:
                # Invalid path, use base model
                self.tokenizer = AutoTokenizer.from_pretrained(base_model)
                self.model = AutoModelForTokenClassification.from_pretrained(
                    base_model,
                    num_labels=7
                )
        else:
            # Use base model (will need fine-tuning for best results)
            self.tokenizer = AutoTokenizer.from_pretrained(base_model)
            self.model = AutoModelForTokenClassification.from_pretrained(
                base_model,
                num_labels=7  # O, B-LAB, I-LAB, B-VALUE, I-VALUE, B-UNIT, I-UNIT
            )
        
        self.model.to(self.device)
        self.model.eval()
        
        # Label mapping
        self.label_map = {
            0: "O",
            1: "B-LAB",
            2: "I-LAB",
            3: "B-VALUE",
            4: "I-VALUE",
            5: "B-UNIT",
            6: "I-UNIT"
        }
    
    def extract_entities(self, text: str, report_data: Optional[Dict] = None) -> List[Dict]:
        """Extract medical entities from text."""
        # If we have structured report_data, use it (faster and more reliable)
        if report_data:
            ner_entities = []
            for key, value in report_data.items():
                ner_entities.append({
                    "entity": key,
                    "value": value,
                    "type": "LAB_VALUE",
                    "condition": "Unknown"
                })
            return ner_entities
        
        # Otherwise, use model prediction
        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model(**inputs)
            predictions = torch.argmax(outputs.logits, dim=-1)
        
        tokens = self.tokenizer.convert_ids_to_tokens(inputs["input_ids"][0])
        labels = [self.label_map[pred.item()] for pred in predictions[0]]
        
        # Extract entities from predictions
        entities = []
        current_entity = None
        current_value = None
        
        for token, label in zip(tokens, labels):
            if label.startswith("B-LAB"):
                if current_entity:
                    entities.append({"entity": current_entity, "value": current_value, "type": "LAB_VALUE"})
                current_entity = token
            elif label.startswith("I-LAB"):
                if current_entity:
                    current_entity += " " + token
            elif label.startswith("B-VALUE"):
                current_value = token
            elif label.startswith("I-VALUE"):
                if current_value:
                    current_value += token
        
        if current_entity:
            entities.append({"entity": current_entity, "value": current_value, "type": "LAB_VALUE"})
        
        return entities

