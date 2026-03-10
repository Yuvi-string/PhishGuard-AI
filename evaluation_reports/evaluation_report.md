
# Phishing Detection Model Evaluation Report
Generated on: 2026-02-13 22:59:38

## Model Performance Comparison

             Model  Accuracy  Precision   Recall  F1-Score  ROC-AUC   PR-AUC  Meets_85_Accuracy
     Best Phishing     0.830   0.814136 0.956923  0.879774 0.929881 0.962949              False
Logisticregression     0.830   0.814136 0.956923  0.879774 0.929881 0.962949              False
      Randomforest     0.824   0.807792 0.956923  0.876056 0.906699 0.947694              False

## Detailed Analysis

### Best Performing Model

**Best Phishing** achieved the best performance:
- F1-Score: 0.8798
- Accuracy: 0.8300
- Precision: 0.8141
- Recall: 0.9569

Confusion Matrix Interpretation:
- True Negatives: 104 (Correctly identified legitimate emails)
- False Positives: 71 (Legitimate emails flagged as phishing)
- False Negatives: 14 (Phishing emails missed)
- True Positives: 311 (Correctly identified phishing emails)

False Positive Rate: 40.57%
False Negative Rate: 4.31%
        

### Performance Requirements
- Accuracy requirement: ≥ 85%
- Current best accuracy: 83.00%

### Recommendations
⚠️  No model meets 85% accuracy requirement. Best: Best Phishing (83.00%)
Consider: more training data, feature engineering, or hyperparameter tuning
        