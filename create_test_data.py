"""
Generate test data for model evaluation.
"""

import json
import random

def generate_risk_test_data(num_samples=200):
    """Generate synthetic test data for risk prediction."""
    
    test_data = {
        "diabetes": {"true": [], "pred": []},
        "ascvd": {"true": [], "pred": []},
        "liver": {"true": [], "pred": []}
    }
    
    triage_map = {
        "monitor_and_lifestyle": 0,
        "book_within_48h": 1,
        "urgent_visit": 2
    }
    
    for _ in range(num_samples):
        # Generate true labels
        diabetes_true = random.choice([0, 1, 2])
        ascvd_true = random.choice([0, 1, 2])
        liver_true = random.choice([0, 1, 2])
        
        # Generate true scores (with some noise)
        diabetes_score = 0.05 + diabetes_true * 0.35 + random.uniform(-0.1, 0.1)
        ascvd_score = 0.05 + ascvd_true * 0.35 + random.uniform(-0.1, 0.1)
        liver_score = 0.05 + liver_true * 0.35 + random.uniform(-0.1, 0.1)
        
        # Generate predictions (with some error)
        diabetes_pred = diabetes_true
        if random.random() < 0.15:  # 15% error rate
            diabetes_pred = random.choice([0, 1, 2])
        
        ascvd_pred = ascvd_true
        if random.random() < 0.12:  # 12% error rate
            ascvd_pred = random.choice([0, 1, 2])
        
        liver_pred = liver_true
        if random.random() < 0.18:  # 18% error rate
            liver_pred = random.choice([0, 1, 2])
        
        # Convert to triage strings
        triage_reverse = {v: k for k, v in triage_map.items()}
        
        # Add to test data
        true_entry = {
            "diabetes_risk": {
                "score": max(0.01, min(0.99, diabetes_score)),
                "triage": triage_reverse[diabetes_true]
            },
            "ascvd_risk": {
                "score": max(0.01, min(0.99, ascvd_score)),
                "triage": triage_reverse[ascvd_true]
            },
            "liver_risk": {
                "score": max(0.01, min(0.99, liver_score)),
                "triage": triage_reverse[liver_true]
            }
        }
        
        pred_entry = {
            "diabetes_risk": {
                "score": max(0.01, min(0.99, diabetes_score + random.uniform(-0.05, 0.05))),
                "triage": triage_reverse[diabetes_pred]
            },
            "ascvd_risk": {
                "score": max(0.01, min(0.99, ascvd_score + random.uniform(-0.05, 0.05))),
                "triage": triage_reverse[ascvd_pred]
            },
            "liver_risk": {
                "score": max(0.01, min(0.99, liver_score + random.uniform(-0.05, 0.05))),
                "triage": triage_reverse[liver_pred]
            }
        }
        
        test_data["diabetes"]["true"].append(true_entry)
        test_data["diabetes"]["pred"].append(pred_entry)
        test_data["ascvd"]["true"].append(true_entry)
        test_data["ascvd"]["pred"].append(pred_entry)
        test_data["liver"]["true"].append(true_entry)
        test_data["liver"]["pred"].append(pred_entry)
    
    return test_data

def save_test_data(test_data, filename="test_data.json"):
    """Save test data to JSON file."""
    with open(filename, 'w') as f:
        json.dump(test_data, f, indent=2)
    print(f"Test data saved to {filename}")

if __name__ == "__main__":
    print("Generating test data...")
    test_data = generate_risk_test_data(num_samples=200)
    save_test_data(test_data, "test_data.json")
    print(f"Generated {len(test_data['diabetes']['true'])} test samples for each risk type.")

