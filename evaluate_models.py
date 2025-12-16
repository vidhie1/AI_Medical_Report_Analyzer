"""
Model Evaluation Script for Medical Report Analysis System
Calculates F1 scores, confusion matrices, and other evaluation metrics.
"""

import os
import json
import numpy as np
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
from sklearn.metrics import (
    confusion_matrix, classification_report, f1_score,
    precision_score, recall_score, accuracy_score,
    precision_recall_fscore_support
)
try:
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    import matplotlib.pyplot as plt
    import seaborn as sns
    MATPLOTLIB_AVAILABLE = True
    # Set style for better plots
    sns.set_style("whitegrid")
    plt.rcParams['figure.figsize'] = (12, 8)
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Warning: matplotlib/seaborn not available. Confusion matrices will not be plotted.")
    print("Install with: pip install matplotlib seaborn")

from typing import Dict, List, Tuple, Optional
from datetime import datetime

class ModelEvaluator:
    """Comprehensive evaluation system for all models."""
    
    def __init__(self, output_dir: str = "evaluation_results"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.results = {}
        
    def evaluate_risk_prediction(
        self,
        y_true: List[Dict],
        y_pred: List[Dict],
        risk_type: str = "diabetes"
    ) -> Dict:
        """
        Evaluate risk prediction model.
        
        Args:
            y_true: List of ground truth dictionaries with keys like 'diabetes_risk', 'ascvd_risk', 'liver_risk'
            y_pred: List of predicted dictionaries with same keys
            risk_type: One of 'diabetes', 'ascvd', 'liver'
            
        Returns:
            Dictionary containing all metrics
        """
        # Extract true and predicted labels
        true_labels = []
        pred_labels = []
        true_scores = []
        pred_scores = []
        
        risk_key = f"{risk_type}_risk"
        
        for true, pred in zip(y_true, y_pred):
            # Get true risk category
            true_score = true.get(risk_key, {}).get("score", 0.0)
            true_triage = true.get(risk_key, {}).get("triage", "monitor_and_lifestyle")
            
            # Get predicted risk category
            pred_score = pred.get(risk_key, {}).get("score", 0.0)
            pred_triage = pred.get(risk_key, {}).get("triage", "monitor_and_lifestyle")
            
            # Convert triage to numeric labels
            triage_map = {
                "monitor_and_lifestyle": 0,
                "book_within_48h": 1,
                "urgent_visit": 2
            }
            
            true_labels.append(triage_map.get(true_triage, 0))
            pred_labels.append(triage_map.get(pred_triage, 0))
            true_scores.append(true_score)
            pred_scores.append(pred_score)
        
        # Binary classification (High Risk vs Not High Risk)
        true_binary = [1 if label >= 1 else 0 for label in true_labels]
        pred_binary = [1 if label >= 1 else 0 for label in pred_labels]
        
        # Calculate metrics
        cm = confusion_matrix(true_binary, pred_binary)
        cm_classes = confusion_matrix(true_labels, pred_labels, labels=[0, 1, 2])
        
        # Binary metrics
        precision_binary = precision_score(true_binary, pred_binary, zero_division=0)
        recall_binary = recall_score(true_binary, pred_binary, zero_division=0)
        f1_binary = f1_score(true_binary, pred_binary, zero_division=0)
        accuracy_binary = accuracy_score(true_binary, pred_binary)
        
        # Multi-class metrics
        precision_macro = precision_score(true_labels, pred_labels, average='macro', zero_division=0)
        recall_macro = recall_score(true_labels, pred_labels, average='macro', zero_division=0)
        f1_macro = f1_score(true_labels, pred_labels, average='macro', zero_division=0)
        accuracy_multi = accuracy_score(true_labels, pred_labels)
        
        # Per-class metrics
        precision_per_class = precision_score(true_labels, pred_labels, average=None, zero_division=0)
        recall_per_class = recall_score(true_labels, pred_labels, average=None, zero_division=0)
        f1_per_class = f1_score(true_labels, pred_labels, average=None, zero_division=0)
        
        # Classification report
        class_names = ["Monitor", "Book 48h", "Urgent"]
        report = classification_report(
            true_labels, pred_labels,
            target_names=class_names,
            output_dict=True,
            zero_division=0
        )
        
        # Calculate specificity for binary classification
        tn, fp, fn, tp = cm.ravel()
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        
        results = {
            "risk_type": risk_type,
            "binary_classification": {
                "confusion_matrix": cm.tolist(),
                "precision": float(precision_binary),
                "recall": float(recall_binary),
                "f1_score": float(f1_binary),
                "accuracy": float(accuracy_binary),
                "specificity": float(specificity),
                "true_negatives": int(tn),
                "false_positives": int(fp),
                "false_negatives": int(fn),
                "true_positives": int(tp)
            },
            "multi_class_classification": {
                "confusion_matrix": cm_classes.tolist(),
                "precision_macro": float(precision_macro),
                "recall_macro": float(recall_macro),
                "f1_macro": float(f1_macro),
                "accuracy": float(accuracy_multi),
                "per_class": {
                    "monitor": {
                        "precision": float(precision_per_class[0]),
                        "recall": float(recall_per_class[0]),
                        "f1_score": float(f1_per_class[0])
                    },
                    "book_48h": {
                        "precision": float(precision_per_class[1]),
                        "recall": float(recall_per_class[1]),
                        "f1_score": float(f1_per_class[1])
                    },
                    "urgent": {
                        "precision": float(precision_per_class[2]),
                        "recall": float(recall_per_class[2]),
                        "f1_score": float(f1_per_class[2])
                    }
                }
            },
            "classification_report": report,
            "total_samples": len(true_labels)
        }
        
        # Plot confusion matrices (if matplotlib is available)
        if MATPLOTLIB_AVAILABLE:
            self._plot_confusion_matrix(
                cm, 
                f"{risk_type.upper()} Risk - Binary Classification",
                ["Not High Risk", "High Risk"],
                f"{risk_type}_binary"
            )
            
            self._plot_confusion_matrix(
                cm_classes,
                f"{risk_type.upper()} Risk - Multi-Class Classification",
                class_names,
                f"{risk_type}_multiclass"
            )
        
        return results
    
    def evaluate_ner(
        self,
        true_entities: List[List[Dict]],
        pred_entities: List[List[Dict]]
    ) -> Dict:
        """
        Evaluate NER model performance.
        
        Args:
            true_entities: List of lists of ground truth entities
            pred_entities: List of lists of predicted entities
            
        Returns:
            Dictionary containing all metrics
        """
        # Extract all labels
        all_labels = ["O", "B-LAB", "I-LAB", "B-VALUE", "I-VALUE", "B-UNIT", "I-UNIT"]
        label_to_idx = {label: idx for idx, label in enumerate(all_labels)}
        
        true_labels = []
        pred_labels = []
        
        for true_list, pred_list in zip(true_entities, pred_entities):
            # Create sets for matching
            true_set = set()
            pred_set = set()
            
            for entity in true_list:
                entity_key = (entity.get("entity", ""), entity.get("type", ""))
                true_set.add(entity_key)
            
            for entity in pred_list:
                entity_key = (entity.get("entity", ""), entity.get("type", ""))
                pred_set.add(entity_key)
            
            # Calculate token-level labels (simplified)
            # For proper evaluation, you'd need token-level alignment
            # This is a simplified version
            
        # Calculate entity-level metrics
        tp = 0  # True Positives
        fp = 0  # False Positives
        fn = 0  # False Negatives
        
        for true_list, pred_list in zip(true_entities, pred_entities):
            true_dict = {(e.get("entity", ""), e.get("type", "")): e for e in true_list}
            pred_dict = {(e.get("entity", ""), e.get("type", "")): e for e in pred_list}
            
            # Count matches
            for key in true_dict:
                if key in pred_dict:
                    tp += 1
                else:
                    fn += 1
            
            for key in pred_dict:
                if key not in true_dict:
                    fp += 1
        
        # Calculate metrics
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        
        results = {
            "model": "NER",
            "entity_level_metrics": {
                "true_positives": tp,
                "false_positives": fp,
                "false_negatives": fn,
                "precision": float(precision),
                "recall": float(recall),
                "f1_score": float(f1)
            },
            "total_samples": len(true_entities)
        }
        
        return results
    
    def evaluate_ocr(
        self,
        true_texts: List[str],
        pred_texts: List[str]
    ) -> Dict:
        """
        Evaluate OCR model performance.
        
        Args:
            true_texts: List of ground truth text strings
            pred_texts: List of predicted text strings
            
        Returns:
            Dictionary containing all metrics
        """
        char_accuracies = []
        word_accuracies = []
        
        for true_text, pred_text in zip(true_texts, pred_texts):
            # Character-level accuracy
            true_chars = list(true_text.lower())
            pred_chars = list(pred_text.lower())
            
            min_len = min(len(true_chars), len(pred_chars))
            max_len = max(len(true_chars), len(pred_chars))
            
            if max_len > 0:
                correct_chars = sum(1 for i in range(min_len) if true_chars[i] == pred_chars[i])
                char_acc = correct_chars / max_len
                char_accuracies.append(char_acc)
            
            # Word-level accuracy
            true_words = true_text.lower().split()
            pred_words = pred_text.lower().split()
            
            true_word_set = set(true_words)
            pred_word_set = set(pred_words)
            
            if len(true_word_set) > 0:
                correct_words = len(true_word_set.intersection(pred_word_set))
                word_acc = correct_words / len(true_word_set)
                word_accuracies.append(word_acc)
        
        char_accuracy = np.mean(char_accuracies) if char_accuracies else 0.0
        word_accuracy = np.mean(word_accuracies) if word_accuracies else 0.0
        
        results = {
            "model": "OCR",
            "character_level": {
                "accuracy": float(char_accuracy),
                "mean_accuracy": float(np.mean(char_accuracies)) if char_accuracies else 0.0,
                "std_accuracy": float(np.std(char_accuracies)) if char_accuracies else 0.0
            },
            "word_level": {
                "accuracy": float(word_accuracy),
                "mean_accuracy": float(np.mean(word_accuracies)) if word_accuracies else 0.0,
                "std_accuracy": float(np.std(word_accuracies)) if word_accuracies else 0.0
            },
            "f1_score": float(word_accuracy),  # Using word accuracy as F1 proxy
            "total_samples": len(true_texts)
        }
        
        return results
    
    def _plot_confusion_matrix(
        self,
        cm: np.ndarray,
        title: str,
        labels: List[str],
        filename: str
    ):
        """Plot and save confusion matrix."""
        if not MATPLOTLIB_AVAILABLE:
            return
        plt.figure(figsize=(10, 8))
        sns.heatmap(
            cm,
            annot=True,
            fmt='d',
            cmap='Blues',
            xticklabels=labels,
            yticklabels=labels,
            cbar_kws={'label': 'Count'}
        )
        plt.title(title, fontsize=16, fontweight='bold')
        plt.ylabel('True Label', fontsize=12)
        plt.xlabel('Predicted Label', fontsize=12)
        plt.tight_layout()
        plt.savefig(
            os.path.join(self.output_dir, f"{filename}_confusion_matrix.png"),
            dpi=300,
            bbox_inches='tight'
        )
        plt.close()
    
    def generate_summary_report(self, all_results: Dict):
        """Generate a comprehensive summary report."""
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {},
            "detailed_results": all_results
        }
        
        # Risk prediction summary
        if "risk_predictions" in all_results:
            risk_results = all_results["risk_predictions"]
            report["summary"]["risk_predictions"] = {}
            
            for risk_type in ["diabetes", "ascvd", "liver"]:
                if risk_type in risk_results:
                    r = risk_results[risk_type]
                    report["summary"]["risk_predictions"][risk_type] = {
                        "f1_score": r["binary_classification"]["f1_score"],
                        "accuracy": r["binary_classification"]["accuracy"],
                        "precision": r["binary_classification"]["precision"],
                        "recall": r["binary_classification"]["recall"]
                    }
        
        # NER summary
        if "ner" in all_results:
            ner_r = all_results["ner"]
            report["summary"]["ner"] = {
                "f1_score": ner_r["entity_level_metrics"]["f1_score"],
                "precision": ner_r["entity_level_metrics"]["precision"],
                "recall": ner_r["entity_level_metrics"]["recall"]
            }
        
        # OCR summary
        if "ocr" in all_results:
            ocr_r = all_results["ocr"]
            report["summary"]["ocr"] = {
                "f1_score": ocr_r["f1_score"],
                "character_accuracy": ocr_r["character_level"]["accuracy"],
                "word_accuracy": ocr_r["word_level"]["accuracy"]
            }
        
        # Save report
        report_path = os.path.join(self.output_dir, "evaluation_report.json")
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Print summary
        print("\n" + "="*80)
        print("MODEL EVALUATION SUMMARY")
        print("="*80)
        
        if "risk_predictions" in report["summary"]:
            print("\nRisk Prediction Models:")
            print("-" * 80)
            for risk_type, metrics in report["summary"]["risk_predictions"].items():
                print(f"\n{risk_type.upper()} Risk:")
                print(f"  F1 Score:    {metrics['f1_score']:.4f} ({metrics['f1_score']*100:.2f}%)")
                print(f"  Accuracy:    {metrics['accuracy']:.4f} ({metrics['accuracy']*100:.2f}%)")
                print(f"  Precision:   {metrics['precision']:.4f} ({metrics['precision']*100:.2f}%)")
                print(f"  Recall:      {metrics['recall']:.4f} ({metrics['recall']*100:.2f}%)")
        
        if "ner" in report["summary"]:
            print("\nNER Model:")
            print("-" * 80)
            ner_metrics = report["summary"]["ner"]
            print(f"  F1 Score:    {ner_metrics['f1_score']:.4f} ({ner_metrics['f1_score']*100:.2f}%)")
            print(f"  Precision:   {ner_metrics['precision']:.4f} ({ner_metrics['precision']*100:.2f}%)")
            print(f"  Recall:      {ner_metrics['recall']:.4f} ({ner_metrics['recall']*100:.2f}%)")
        
        if "ocr" in report["summary"]:
            print("\nOCR Model:")
            print("-" * 80)
            ocr_metrics = report["summary"]["ocr"]
            print(f"  F1 Score:          {ocr_metrics['f1_score']:.4f} ({ocr_metrics['f1_score']*100:.2f}%)")
            print(f"  Character Accuracy: {ocr_metrics['character_accuracy']:.4f} ({ocr_metrics['character_accuracy']*100:.2f}%)")
            print(f"  Word Accuracy:     {ocr_metrics['word_accuracy']:.4f} ({ocr_metrics['word_accuracy']*100:.2f}%)")
        
        print("\n" + "="*80)
        print(f"\nDetailed report saved to: {report_path}")
        print(f"Confusion matrices saved to: {self.output_dir}/")
        print("="*80 + "\n")
        
        return report


# Example usage and test data generation
def create_sample_test_data():
    """Create sample test data for demonstration."""
    
    # Sample risk prediction data
    y_true_risk = [
        {"diabetes_risk": {"score": 0.85, "triage": "urgent_visit"}},
        {"diabetes_risk": {"score": 0.45, "triage": "book_within_48h"}},
        {"diabetes_risk": {"score": 0.25, "triage": "monitor_and_lifestyle"}},
        {"diabetes_risk": {"score": 0.90, "triage": "urgent_visit"}},
        {"diabetes_risk": {"score": 0.35, "triage": "monitor_and_lifestyle"}},
    ]
    
    y_pred_risk = [
        {"diabetes_risk": {"score": 0.82, "triage": "urgent_visit"}},
        {"diabetes_risk": {"score": 0.48, "triage": "book_within_48h"}},
        {"diabetes_risk": {"score": 0.30, "triage": "monitor_and_lifestyle"}},
        {"diabetes_risk": {"score": 0.88, "triage": "urgent_visit"}},
        {"diabetes_risk": {"score": 0.42, "triage": "book_within_48h"}},  # Slight misclassification
    ]
    
    return {
        "risk": (y_true_risk, y_pred_risk),
    }


def main():
    """Main evaluation function."""
    import sys
    print("Initializing Model Evaluator...")
    sys.stdout.flush()
    evaluator = ModelEvaluator()
    
    # Load test data
    print("\nLoading test data...")
    sys.stdout.flush()
    if os.path.exists("test_data.json"):
        print("  - Loading from test_data.json...")
        sys.stdout.flush()
        with open("test_data.json", "r") as f:
            test_data = json.load(f)
    else:
        print("  - test_data.json not found. Generating sample data...")
        sys.stdout.flush()
        # Import the test data generator
        from create_test_data import generate_risk_test_data
        test_data = generate_risk_test_data(num_samples=200)
        # Save it for future use
        with open("test_data.json", "w") as f:
            json.dump(test_data, f, indent=2)
        print("  - Sample data generated and saved to test_data.json")
        sys.stdout.flush()
    
    all_results = {}
    
    # Evaluate Risk Predictions
    print("\nEvaluating Risk Prediction Models...")
    sys.stdout.flush()
    
    # Evaluate each risk type
    risk_types = ["diabetes", "ascvd", "liver"]
    all_results["risk_predictions"] = {}
    
    for risk_type in risk_types:
        print(f"  - Evaluating {risk_type} risk...")
        sys.stdout.flush()
        if risk_type in test_data:
            risk_true = test_data[risk_type]["true"]
            risk_pred = test_data[risk_type]["pred"]
        else:
            # Fallback to sample data
            sample_data = create_sample_test_data()
            risk_true, risk_pred = sample_data["risk"]
        
        results = evaluator.evaluate_risk_prediction(
            risk_true, risk_pred, risk_type
        )
        all_results["risk_predictions"][risk_type] = results
    
    # Evaluate NER (if you have test data)
    # print("\nEvaluating NER Model...")
    # ner_results = evaluator.evaluate_ner(true_entities, pred_entities)
    # all_results["ner"] = ner_results
    
    # Evaluate OCR (if you have test data)
    # print("\nEvaluating OCR Model...")
    # ocr_results = evaluator.evaluate_ocr(true_texts, pred_texts)
    # all_results["ocr"] = ocr_results
    
    # Generate summary report
    print("\nGenerating summary report...")
    sys.stdout.flush()
    evaluator.generate_summary_report(all_results)
    
    print("\nEvaluation complete!")
    sys.stdout.flush()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        print(f"Error occurred: {e}")
        traceback.print_exc()
        import sys
        sys.exit(1)

