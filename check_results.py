import json

# Load training results
with open('models/training_results.json', 'r') as f:
    data = json.load(f)

print("=== TRAINING RESULTS ===")
for model, results in data.items():
    print(f"{model}:")
    print(f"  Accuracy: {results['test_accuracy']:.2%}")
    print(f"  Precision: {results['test_precision']:.4f}")
    print(f"  Recall: {results['test_recall']:.4f}")
    print(f"  F1-Score: {results['test_f1']:.4f}")
    print(f"  CV Accuracy: {results['cv_mean_accuracy']:.2%} (+/- {results['cv_std_accuracy']*2:.2%})")
    print()