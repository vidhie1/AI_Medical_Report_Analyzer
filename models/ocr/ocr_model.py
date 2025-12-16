"""
Medical OCR Model using TrOCR for lab report extraction.
"""
import os
import torch
import torch.nn as nn
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from PIL import Image
import json
import re
from typing import Dict, Tuple, Optional

class MedicalOCRModel:
    """TrOCR-based model for extracting structured lab values from medical report images."""
    
    def __init__(self, model_path: Optional[str] = None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Check if model_path is a directory (HuggingFace format) or file
        if model_path and os.path.exists(model_path):
            if os.path.isdir(model_path):
                # Load fine-tuned model from directory
                self.processor = TrOCRProcessor.from_pretrained(model_path)
                self.model = VisionEncoderDecoderModel.from_pretrained(model_path)
            else:
                # Use pre-trained model (invalid path provided)
                self.processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
                self.model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
        else:
            # Use pre-trained model
            self.processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
            self.model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
        
        self.model.to(self.device)
        self.model.eval()
    
    def extract_text(self, image_path: str) -> str:
        """Extract raw text from image."""
        image = Image.open(image_path).convert("RGB")
        pixel_values = self.processor(images=image, return_tensors="pt").pixel_values.to(self.device)
        
        with torch.no_grad():
            generated_ids = self.model.generate(pixel_values)
        
        generated_text = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
        return generated_text
    
    def parse_lab_values(self, text: str, lab_ranges: Dict) -> Dict[str, str]:
        """Parse extracted text to structured lab values."""
        report_data = {}
        text_upper = text.upper()
        
        for test_name, range_info in lab_ranges.items():
            # Pattern matching for test values
            patterns = [
                rf"{test_name}['\s:]*([\d.]+)\s*({range_info['unit']})",
                rf"{test_name}['\s:]*([\d.]+)",
                rf"{test_name}.*?([\d.]+)\s*{range_info['unit']}",
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text_upper)
                if match:
                    value = match.group(1)
                    unit = match.group(2) if len(match.groups()) > 1 else range_info.get('unit', '')
                    report_data[test_name] = f"{value} {unit}".strip()
                    break
        
        return report_data
    
    def predict(self, file_path: str, lab_ranges: Dict) -> Tuple[str, Dict[str, str]]:
        """Extract structured lab values from image or PDF."""
        import os
        from utils.ocr_utils import pdf_to_images
        
        # Handle PDF files
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext == '.pdf':
            images = pdf_to_images(file_path)
            if not images:
                return "", {}
            # Process first page (or combine all pages)
            raw_text_parts = []
            for img in images[:3]:  # Limit to first 3 pages
                # Convert PIL Image to temp file for TrOCR
                import tempfile
                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                    img.save(tmp.name)
                    text = self.extract_text(tmp.name)
                    raw_text_parts.append(text)
                    os.unlink(tmp.name)
            raw_text = "\n\n".join(raw_text_parts)
        else:
            # Handle image files directly
            raw_text = self.extract_text(file_path)
        
        if not raw_text.strip():
            return "", {}
        
        # Format for NER/Summary input
        formatted_text = f"Patient Report - Date: 2024-10-29.\n{raw_text[:1000]}"
        if len(raw_text) > 1000:
            formatted_text += "...\n[Text truncated]"
        
        # Parse lab values
        report_data = self.parse_lab_values(raw_text, lab_ranges)
        
        return formatted_text, report_data

