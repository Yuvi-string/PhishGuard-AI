import joblib
import json

try:
    results = joblib.load('models/training_results.pkl')
    res = results['results']
    accuracies = {}
    for model_name, metrics in res.items():
        if isinstance(metrics, dict) and 'test_accuracy' in metrics:
            accuracies[model_name] = metrics['test_accuracy']
        elif isinstance(metrics, dict) and 'accuracy' in metrics:
             accuracies[model_name] = metrics['accuracy']
    print(json.dumps(accuracies, indent=2))
except Exception as e:
    print(f"Error: {e}")
