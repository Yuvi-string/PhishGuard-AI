"""
Senior ML Engineer - Model Evaluation and Analysis

Complete evaluation pipeline for trained phishing detection models
including detailed metrics, confusion matrices, and performance analysis.
"""

import pandas as pd
import numpy as np
import joblib
import os
import json
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score, 
    precision_score, 
    recall_score, 
    f1_score,
    confusion_matrix,
    classification_report,
    roc_curve,
    auc,
    precision_recall_curve
)
from sklearn.calibration import calibration_curve
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class ModelEvaluator:
    def __init__(self, model_dir='models'):
        """
        Initialize the model evaluator
        
        Args:
            model_dir (str): Directory containing trained models
        """
        self.model_dir = model_dir
        self.models = {}
        self.results = {}
        self.feature_names = None
        self.evaluation_data = None
        
    def load_models(self):
        """
        Load all trained models from the model directory
        """
        if not os.path.exists(self.model_dir):
            raise FileNotFoundError(f"Model directory '{self.model_dir}' not found")
        
        # Load individual models
        model_files = [f for f in os.listdir(self.model_dir) if f.endswith('_model.pkl')]
        
        for model_file in model_files:
            model_path = os.path.join(self.model_dir, model_file)
            model_name = model_file.replace('_model.pkl', '').replace('_', ' ').title()
            self.models[model_name] = joblib.load(model_path)
            print(f"Loaded {model_name} from {model_path}")
        
        # Load training results if available
        results_path = os.path.join(self.model_dir, 'training_results.pkl')
        if os.path.exists(results_path):
            training_data = joblib.load(results_path)
            self.results = training_data.get('results', {})
            self.feature_names = training_data.get('feature_names', [])
            print("Loaded training results and feature names")
    
    def load_evaluation_data(self, data_path=None):
        """
        Load data for evaluation (test set or new data)
        
        Args:
            data_path (str): Path to evaluation data CSV
        
        Returns:
            tuple: (X_eval, y_eval) evaluation features and labels
        """
        if data_path and os.path.exists(data_path):
            # Load from specified file
            df = pd.read_csv(data_path)
        else:
            # Create synthetic evaluation data
            print("Creating synthetic evaluation data...")
            df = self._create_evaluation_data()
        
        # Separate features and target
        if 'label' in df.columns:
            y_eval = df['label']
            X_eval = df.drop(['label'], axis=1)
        else:
            y_eval = df.iloc[:, -1]
            X_eval = df.iloc[:, :-1]
        
        self.evaluation_data = (X_eval, y_eval)
        print(f"Evaluation data loaded: {X_eval.shape[0]} samples, {X_eval.shape[1]} features")
        return X_eval, y_eval
    
    def _create_evaluation_data(self):
        """
        Create synthetic evaluation dataset
        
        Returns:
            pd.DataFrame: Evaluation dataset
        """
        np.random.seed(123)  # Different seed from training
        n_samples = 500
        
        # Similar feature generation as training data
        data = {
            'url_length': np.random.exponential(50, n_samples),
            'has_ip_address': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
            'has_at_symbol': np.random.choice([0, 1], n_samples, p=[0.95, 0.05]),
            'double_slash_after_scheme': np.random.choice([0, 1], n_samples, p=[0.9, 0.1]),
            'has_dash': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
            'subdomain_level': np.random.poisson(1, n_samples),
            'path_length': np.random.exponential(20, n_samples),
            'query_length': np.random.exponential(15, n_samples),
            'num_dots': np.random.poisson(2, n_samples),
            'num_digits': np.random.poisson(5, n_samples),
            'num_special_chars': np.random.poisson(3, n_samples),
            'suspicious_tld': np.random.choice([0, 1], n_samples, p=[0.85, 0.15]),
            'url_entropy': np.random.gamma(3, 1, n_samples),
            'subject_length': np.random.normal(40, 15, n_samples),
            'body_length': np.random.exponential(500, n_samples),
            'suspicious_subject_count': np.random.poisson(1, n_samples),
            'suspicious_body_count': np.random.poisson(2, n_samples),
            'caps_ratio': np.random.beta(2, 5, n_samples) * 100,
            'exclamation_count': np.random.poisson(1, n_samples),
            'question_count': np.random.poisson(0.5, n_samples),
            'link_count': np.random.poisson(1.5, n_samples),
            'email_mention_count': np.random.poisson(0.8, n_samples),
            'urgency_indicators': np.random.poisson(0.7, n_samples),
            'financial_terms': np.random.poisson(1.2, n_samples),
        }
        
        df = pd.DataFrame(data)
        
        # Create labels with slight distribution shift
        phishing_score = (
            df['has_ip_address'] * 0.35 +
            df['suspicious_tld'] * 0.3 +
            df['url_entropy'] / 10 * 0.2 +
            df['suspicious_subject_count'] * 0.15 +
            df['caps_ratio'] / 100 * 0.12 +
            np.random.normal(0, 0.12, n_samples)  # Slightly more noise
        )
        
        df['label'] = (phishing_score > np.percentile(phishing_score, 35)).astype(int)
        return df
    
    def evaluate_models(self, X_eval, y_eval):
        """
        Evaluate all loaded models on evaluation data
        
        Args:
            X_eval, y_eval: Evaluation features and labels
        """
        print("=== Model Evaluation Results ===")
        
        evaluation_results = {}
        
        for model_name, model in self.models.items():
            print(f"\n--- {model_name} ---")
            
            # Make predictions
            y_pred = model.predict(X_eval)
            y_pred_proba = model.predict_proba(X_eval)[:, 1]
            
            # Calculate metrics
            accuracy = accuracy_score(y_eval, y_pred)
            precision = precision_score(y_eval, y_pred, zero_division=0)
            recall = recall_score(y_eval, y_pred, zero_division=0)
            f1 = f1_score(y_eval, y_pred, zero_division=0)
            
            # Confusion matrix
            cm = confusion_matrix(y_eval, y_pred)
            
            # ROC-AUC
            fpr, tpr, _ = roc_curve(y_eval, y_pred_proba)
            roc_auc = auc(fpr, tpr)
            
            # Precision-Recall AUC
            precision_curve, recall_curve, _ = precision_recall_curve(y_eval, y_pred_proba)
            pr_auc = auc(recall_curve, precision_curve)
            
            # Store results
            evaluation_results[model_name] = {
                'predictions': y_pred,
                'probabilities': y_pred_proba,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'confusion_matrix': cm,
                'roc_auc': roc_auc,
                'pr_auc': pr_auc,
                'fpr': fpr,
                'tpr': tpr,
                'precision_curve': precision_curve,
                'recall_curve': recall_curve
            }
            
            # Print results
            print(f"Accuracy:  {accuracy:.4f}")
            print(f"Precision: {precision:.4f}")
            print(f"Recall:    {recall:.4f}")
            print(f"F1-Score:  {f1:.4f}")
            print(f"ROC-AUC:   {roc_auc:.4f}")
            print(f"PR-AUC:    {pr_auc:.4f}")
            
            print("\nConfusion Matrix:")
            print(cm)
            print(f"TN: {cm[0,0]}, FP: {cm[0,1]}, FN: {cm[1,0]}, TP: {cm[1,1]}")
            
            # Check accuracy requirement
            if accuracy >= 0.85:
                print("✅ Meets accuracy requirement (≥85%)")
            else:
                print("⚠️  Does not meet accuracy requirement (<85%)")
        
        self.evaluation_results = evaluation_results
        return evaluation_results
    
    def plot_confusion_matrices(self, save_path='evaluation_plots'):
        """
        Plot confusion matrices for all models
        
        Args:
            save_path (str): Directory to save plots
        """
        os.makedirs(save_path, exist_ok=True)
        
        n_models = len(self.models)
        fig, axes = plt.subplots(1, n_models, figsize=(6*n_models, 5))
        
        if n_models == 1:
            axes = [axes]
        
        for idx, (model_name, results) in enumerate(self.evaluation_results.items()):
            cm = results['confusion_matrix']
            
            # Create heatmap
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                       ax=axes[idx], cbar=True)
            axes[idx].set_title(f'{model_name}\nConfusion Matrix')
            axes[idx].set_xlabel('Predicted')
            axes[idx].set_ylabel('Actual')
            
            # Add labels
            axes[idx].set_xticklabels(['Legitimate', 'Phishing'])
            axes[idx].set_yticklabels(['Legitimate', 'Phishing'])
        
        plt.tight_layout()
        plot_path = os.path.join(save_path, 'confusion_matrices.png')
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        plt.show()
        print(f"Confusion matrices saved to {plot_path}")
    
    def plot_roc_curves(self, save_path='evaluation_plots'):
        """
        Plot ROC curves for all models
        
        Args:
            save_path (str): Directory to save plots
        """
        os.makedirs(save_path, exist_ok=True)
        
        plt.figure(figsize=(10, 8))
        
        # Plot diagonal line
        plt.plot([0, 1], [0, 1], 'k--', alpha=0.5, label='Random Classifier')
        
        # Plot ROC curves for each model
        colors = ['blue', 'red', 'green', 'orange', 'purple']
        for idx, (model_name, results) in enumerate(self.evaluation_results.items()):
            fpr = results['fpr']
            tpr = results['tpr']
            roc_auc = results['roc_auc']
            color = colors[idx % len(colors)]
            
            plt.plot(fpr, tpr, color=color, linewidth=2,
                    label=f'{model_name} (AUC = {roc_auc:.3f})')
        
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curves Comparison')
        plt.legend(loc='lower right')
        plt.grid(True, alpha=0.3)
        
        plot_path = os.path.join(save_path, 'roc_curves.png')
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        plt.show()
        print(f"ROC curves saved to {plot_path}")
    
    def plot_precision_recall_curves(self, save_path='evaluation_plots'):
        """
        Plot Precision-Recall curves for all models
        
        Args:
            save_path (str): Directory to save plots
        """
        os.makedirs(save_path, exist_ok=True)
        
        plt.figure(figsize=(10, 8))
        
        # Plot ROC curves for each model
        colors = ['blue', 'red', 'green', 'orange', 'purple']
        for idx, (model_name, results) in enumerate(self.evaluation_results.items()):
            precision = results['precision_curve']
            recall = results['recall_curve']
            pr_auc = results['pr_auc']
            color = colors[idx % len(colors)]
            
            plt.plot(recall, precision, color=color, linewidth=2,
                    label=f'{model_name} (AUC = {pr_auc:.3f})')
        
        plt.xlabel('Recall')
        plt.ylabel('Precision')
        plt.title('Precision-Recall Curves Comparison')
        plt.legend(loc='lower left')
        plt.grid(True, alpha=0.3)
        
        plot_path = os.path.join(save_path, 'precision_recall_curves.png')
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        plt.show()
        print(f"Precision-Recall curves saved to {plot_path}")
    
    def plot_calibration_curves(self, X_eval, y_eval, save_path='evaluation_plots'):
        """
        Plot calibration curves to assess probability calibration
        
        Args:
            X_eval, y_eval: Evaluation data
            save_path (str): Directory to save plots
        """
        os.makedirs(save_path, exist_ok=True)
        
        plt.figure(figsize=(10, 8))
        
        # Plot perfectly calibrated line
        plt.plot([0, 1], [0, 1], 'k:', label='Perfectly calibrated')
        
        colors = ['blue', 'red', 'green', 'orange', 'purple']
        for idx, (model_name, model) in enumerate(self.models.items()):
            y_pred_proba = model.predict_proba(X_eval)[:, 1]
            fraction_of_positives, mean_predicted_value = calibration_curve(
                y_eval, y_pred_proba, n_bins=10
            )
            
            color = colors[idx % len(colors)]
            plt.plot(mean_predicted_value, fraction_of_positives, 's-',
                    color=color, label=model_name)
        
        plt.xlabel('Mean Predicted Probability')
        plt.ylabel('Fraction of Positives')
        plt.title('Calibration Plots (Reliability Curves)')
        plt.legend(loc='lower right')
        plt.grid(True, alpha=0.3)
        
        plot_path = os.path.join(save_path, 'calibration_curves.png')
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        plt.show()
        print(f"Calibration curves saved to {plot_path}")
    
    def generate_evaluation_report(self, save_path='evaluation_reports'):
        """
        Generate comprehensive evaluation report
        
        Args:
            save_path (str): Directory to save report
        """
        os.makedirs(save_path, exist_ok=True)
        
        # Create comparison DataFrame
        comparison_data = []
        for model_name, results in self.evaluation_results.items():
            comparison_data.append({
                'Model': model_name,
                'Accuracy': results['accuracy'],
                'Precision': results['precision'],
                'Recall': results['recall'],
                'F1-Score': results['f1_score'],
                'ROC-AUC': results['roc_auc'],
                'PR-AUC': results['pr_auc'],
                'Meets_85_Accuracy': results['accuracy'] >= 0.85
            })
        
        comparison_df = pd.DataFrame(comparison_data)
        
        # Save to CSV
        csv_path = os.path.join(save_path, 'model_comparison.csv')
        comparison_df.to_csv(csv_path, index=False, encoding='utf-8')
        print(f"Comparison table saved to {csv_path}")
        
        # Generate detailed report
        report_content = f"""
# Phishing Detection Model Evaluation Report
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Model Performance Comparison

{comparison_df.to_string(index=False)}

## Detailed Analysis

### Best Performing Model
{self._get_best_model_summary()}

### Performance Requirements
- Accuracy requirement: ≥ 85%
- Current best accuracy: {comparison_df['Accuracy'].max():.2%}

### Recommendations
{self._generate_recommendations(comparison_df)}
        """
        
        # Save report
        report_path = os.path.join(save_path, 'evaluation_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        print(f"Detailed evaluation report saved to {report_path}")
        
        return comparison_df
    
    def _get_best_model_summary(self):
        """Get summary of best performing model"""
        best_model = max(self.evaluation_results.items(), 
                        key=lambda x: x[1]['f1_score'])
        model_name, results = best_model
        
        cm = results['confusion_matrix']
        tn, fp, fn, tp = cm.ravel()
        
        summary = f"""
**{model_name}** achieved the best performance:
- F1-Score: {results['f1_score']:.4f}
- Accuracy: {results['accuracy']:.4f}
- Precision: {results['precision']:.4f}
- Recall: {results['recall']:.4f}

Confusion Matrix Interpretation:
- True Negatives: {tn} (Correctly identified legitimate emails)
- False Positives: {fp} (Legitimate emails flagged as phishing)
- False Negatives: {fn} (Phishing emails missed)
- True Positives: {tp} (Correctly identified phishing emails)

False Positive Rate: {fp/(fp+tn):.2%}
False Negative Rate: {fn/(fn+tp):.2%}
        """
        return summary
    
    def _generate_recommendations(self, comparison_df):
        """Generate model recommendations"""
        best_accuracy = comparison_df['Accuracy'].max()
        best_model = comparison_df.loc[comparison_df['Accuracy'].idxmax(), 'Model']
        
        recommendations = []
        
        if best_accuracy >= 0.85:
            recommendations.append(f"✅ Recommended model: {best_model} (meets accuracy requirement)")
        else:
            recommendations.append(f"⚠️  No model meets 85% accuracy requirement. Best: {best_model} ({best_accuracy:.2%})")
            recommendations.append("Consider: more training data, feature engineering, or hyperparameter tuning")
        
        # Additional recommendations based on metrics
        if comparison_df['Precision'].max() < 0.8:
            recommendations.append("⚠️  Low precision - high false positive rate. Consider adjusting threshold")
        
        if comparison_df['Recall'].max() < 0.8:
            recommendations.append("⚠️  Low recall - high false negative rate. May miss phishing attempts")
        
        return "\n".join(recommendations)

def main():
    """
    Main evaluation function
    """
    print("=== Phishing Detection Model Evaluation ===")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Initialize evaluator
    evaluator = ModelEvaluator()
    
    # Load models
    try:
        evaluator.load_models()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please run train.py first to generate models")
        return
    
    # Load evaluation data
    X_eval, y_eval = evaluator.load_evaluation_data()
    
    # Evaluate models
    evaluator.evaluate_models(X_eval, y_eval)
    
    # Generate visualizations
    print("\nGenerating evaluation plots...")
    evaluator.plot_confusion_matrices()
    evaluator.plot_roc_curves()
    evaluator.plot_precision_recall_curves()
    evaluator.plot_calibration_curves(X_eval, y_eval)
    
    # Generate report
    print("\nGenerating evaluation report...")
    comparison_df = evaluator.generate_evaluation_report()
    
    # Print summary
    print("\n=== EVALUATION SUMMARY ===")
    best_row = comparison_df.loc[comparison_df['F1-Score'].idxmax()]
    print(f"Best Model: {best_row['Model']}")
    print(f"Accuracy: {best_row['Accuracy']:.2%}")
    print(f"F1-Score: {best_row['F1-Score']:.4f}")
    print(f"ROC-AUC: {best_row['ROC-AUC']:.4f}")
    
    meets_requirement = best_row['Accuracy'] >= 0.85
    status = "✅ MEETS REQUIREMENT" if meets_requirement else "⚠️  DOES NOT MEET REQUIREMENT"
    print(f"85% Accuracy Requirement: {status}")
    
    print(f"\nEvaluation completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()