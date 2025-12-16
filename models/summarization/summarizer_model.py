"""
Layman Summarization Model using fine-tuned LLM.
"""
import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel, PeftConfig
from typing import List, Dict, Optional

class LaymanSummarizer:
    """Instruction-tuned LLM for generating patient-friendly summaries."""
    
    def __init__(self, model_path: Optional[str] = None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        base_model = "mistralai/Mistral-7B-Instruct-v0.2"  # Smaller than Llama for local use
        
        if model_path and os.path.exists(model_path):
            # Load fine-tuned model
            config = PeftConfig.from_pretrained(model_path)
            self.tokenizer = AutoTokenizer.from_pretrained(config.base_model_name_or_path)
            base_model_inst = AutoModelForCausalLM.from_pretrained(
                config.base_model_name_or_path,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
            self.model = PeftModel.from_pretrained(base_model_inst, model_path)
        else:
            # Use base model (will need fine-tuning)
            self.tokenizer = AutoTokenizer.from_pretrained(base_model)
            self.model = AutoModelForCausalLM.from_pretrained(
                base_model,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
        
        if not torch.cuda.is_available():
            self.model.to(self.device)
        self.model.eval()
    
    def generate_summary(self, critical_signals: List[Dict], report_data: Dict, lang_code: str = "en") -> str:
        """Generate layman-friendly summary from critical signals and report data."""
        # Build prompt
        signals_text = "\n".join([f"- {s.get('signal')}: {s.get('value')}" for s in critical_signals])
        
        prompt = f"""You are a medical translator. Explain these lab results in simple, patient-friendly language:

Critical Findings:
{signals_text}

Generate a clear, empathetic summary that:
1. Uses simple language (8th grade reading level)
2. Explains what each finding means
3. Provides actionable next steps
4. Is encouraging but honest

Summary:"""
        
        # Tokenize
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        if not torch.cuda.is_available():
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=200,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
        
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract summary (text after "Summary:")
        if "Summary:" in generated_text:
            summary = generated_text.split("Summary:")[-1].strip()
        else:
            summary = generated_text[len(prompt):].strip()
        
        return summary

