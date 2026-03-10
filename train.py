"""
Senior ML Engineer - Phishing Detection Model Training

Complete training pipeline for Random Forest and Logistic Regression models
with cross-validation, comprehensive metrics, and model persistence.
"""

import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
from sklearn.model_selection import (
    train_test_split, 
    cross_val_score, 
    StratifiedKFold,
    GridSearchCV
)
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, 
    precision_score, 
    recall_score, 
    f1_score,
    confusion_matrix,
    classification_report
)
from sklearn.pipeline import Pipeline
import matplotlib.pyplot as plt
import seaborn as sns

class PhishingModelTrainer:
    def __init__(self, data_path=None):
        """
        Initialize the model trainer
        
        Args:
            data_path (str): Path to training data CSV file
        """
        self.data_path = data_path
        self.models = {}
        self.best_model = None
        self.scaler = StandardScaler()
        self.results = {}
        self.feature_names = None
        
    def load_and_prepare_data(self):
        """
        Load and prepare training data
        
        Returns:
            tuple: (X_train, X_test, y_train, y_test, feature_names)
        """
        # Load data - assuming we have engineered features from previous pipeline
        if self.data_path and os.path.exists(self.data_path):
            # Load from CSV file
            df = pd.read_csv(self.data_path)
        else:
            # Create synthetic training data for demonstration
            print("Creating synthetic training data...")
            df = self._create_synthetic_data()
        
        # Separate features and target
        if 'label' in df.columns:
            y = df['label']
            X = df.drop(['label'], axis=1)
        else:
            # Assume last column is target
            y = df.iloc[:, -1]
            X = df.iloc[:, :-1]
        
        self.feature_names = X.columns.tolist()
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"Training set size: {len(X_train)}")
        print(f"Test set size: {len(X_test)}")
        print(f"Feature count: {X_train.shape[1]}")
        print(f"Class distribution - Train: {np.bincount(y_train)}, Test: {np.bincount(y_test)}")
        
        return X_train, X_test, y_train, y_test, self.feature_names
    
    def _create_synthetic_data(self):
        """
        Create synthetic phishing detection dataset for training
        
        Returns:
            pd.DataFrame: Synthetic dataset with realistic features
        """
        np.random.seed(42)
        n_samples = 2000
        
        # Create realistic phishing detection features
        data = {
            # URL-based features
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
            
            # Email-based features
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
        
        # Create target variable with realistic correlation to features
        phishing_score = (
            df['has_ip_address'] * 0.3 +
            df['suspicious_tld'] * 0.25 +
            df['url_entropy'] / 10 * 0.2 +
            df['suspicious_subject_count'] * 0.15 +
            df['caps_ratio'] / 100 * 0.1 +
            np.random.normal(0, 0.1, n_samples)
        )
        
        # Convert to binary labels (1 = phishing, 0 = legitimate)
        df['label'] = (phishing_score > np.percentile(phishing_score, 30)).astype(int)
        
        return df
    
    def train_models(self, X_train, y_train, X_test, y_test):
        """
        Train Random Forest and Logistic Regression models with cross-validation
        
        Args:
            X_train, y_train: Training data
            X_test, y_test: Test data
        """
        print("Starting model training with cross-validation...")
        
        # Define cross-validation strategy
        cv_strategy = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        
        # Model configurations
        models_config = {
            'RandomForest': {
                'model': RandomForestClassifier(random_state=42),
                'params': {
                    'classifier__n_estimators': [100, 200],
                    'classifier__max_depth': [10, 20, None],
                    'classifier__min_samples_split': [2, 5],
                    'classifier__min_samples_leaf': [1, 2]
                }
            },
            'LogisticRegression': {
                'model': LogisticRegression(random_state=42, max_iter=1000),
                'params': {
                    'classifier__C': [0.1, 1, 10],
                    'classifier__penalty': ['l1', 'l2'],
                    'classifier__solver': ['liblinear', 'saga']
                }
            }
        }
        
        # Train each model
        for model_name, config in models_config.items():
            print(f"\nTraining {model_name}...")
            
            # Create pipeline with scaling
            pipeline = Pipeline([
                ('scaler', StandardScaler()),
                ('classifier', config['model'])
            ])
            
            # Hyperparameter tuning with GridSearchCV
            grid_search = GridSearchCV(
                pipeline,
                config['params'],
                cv=cv_strategy,
                scoring='f1',
                n_jobs=-1,
                verbose=1
            )
            
            # Fit the model
            grid_search.fit(X_train, y_train)
            
            # Store best model
            self.models[model_name] = grid_search.best_estimator_
            
            # Cross-validation scores
            cv_scores = cross_val_score(
                grid_search.best_estimator_, 
                X_train, 
                y_train, 
                cv=cv_strategy, 
                scoring='accuracy'
            )
            
            # Test set predictions
            y_pred = grid_search.best_estimator_.predict(X_test)
            y_pred_proba = grid_search.best_estimator_.predict_proba(X_test)[:, 1]
            
            # Store results
            self.results[model_name] = {
                'best_params': grid_search.best_params_,
                'cv_mean_accuracy': cv_scores.mean(),
                'cv_std_accuracy': cv_scores.std(),
                'test_predictions': y_pred,
                'test_probabilities': y_pred_proba,
                'test_accuracy': accuracy_score(y_test, y_pred),
                'test_precision': precision_score(y_test, y_pred, zero_division=0),
                'test_recall': recall_score(y_test, y_pred, zero_division=0),
                'test_f1': f1_score(y_test, y_pred, zero_division=0),
                'confusion_matrix': confusion_matrix(y_test, y_pred)
            }
            
            print(f"Best parameters: {grid_search.best_params_}")
            print(f"Cross-validation accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
            print(f"Test accuracy: {self.results[model_name]['test_accuracy']:.4f}")
            print(f"Test F1-score: {self.results[model_name]['test_f1']:.4f}")
    
    def select_best_model(self):
        """
        Select the best performing model based on F1-score
        """
        if not self.results:
            raise ValueError("No models have been trained yet")
        
        # Select model with highest F1-score
        best_model_name = max(self.results.keys(), 
                            key=lambda x: self.results[x]['test_f1'])
        self.best_model = self.models[best_model_name]
        
        print(f"\nBest model selected: {best_model_name}")
        print(f"Best F1-score: {self.results[best_model_name]['test_f1']:.4f}")
        print(f"Best accuracy: {self.results[best_model_name]['test_accuracy']:.4f}")
        
        return best_model_name
    
    def save_models(self, model_dir='models'):
        """
        Save all trained models and results
        
        Args:
            model_dir (str): Directory to save models
        """
        os.makedirs(model_dir, exist_ok=True)
        
        # Save individual models
        for model_name, model in self.models.items():
            model_path = os.path.join(model_dir, f'{model_name.lower()}_model.pkl')
            joblib.dump(model, model_path)
            print(f"Saved {model_name} to {model_path}")
        
        # Save best model
        if self.best_model:
            best_model_path = os.path.join(model_dir, 'best_phishing_model.pkl')
            joblib.dump(self.best_model, best_model_path)
            print(f"Saved best model to {best_model_path}")
        
        # Save training results
        results_path = os.path.join(model_dir, 'training_results.pkl')
        joblib.dump({
            'results': self.results,
            'feature_names': self.feature_names,
            'training_date': datetime.now().isoformat()
        }, results_path)
        print(f"Saved training results to {results_path}")
        
        # Save results as JSON for easy inspection
        import json
        json_results = {}
        for model_name, result in self.results.items():
            json_results[model_name] = {
                'test_accuracy': float(result['test_accuracy']),
                'test_precision': float(result['test_precision']),
                'test_recall': float(result['test_recall']),
                'test_f1': float(result['test_f1']),
                'cv_mean_accuracy': float(result['cv_mean_accuracy']),
                'cv_std_accuracy': float(result['cv_std_accuracy']),
                'best_params': result['best_params']
            }
        
        json_path = os.path.join(model_dir, 'training_results.json')
        with open(json_path, 'w') as f:
            json.dump(json_results, f, indent=2)
        print(f"Saved JSON results to {json_path}")

def main():
    """
    Main training function
    """
    print("=== Phishing Detection Model Training ===")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Initialize trainer
    trainer = PhishingModelTrainer()
    
    # Load and prepare data
    X_train, X_test, y_train, y_test, feature_names = trainer.load_and_prepare_data()
    
    # Train models
    trainer.train_models(X_train, y_train, X_test, y_test)
    
    # Select best model
    best_model_name = trainer.select_best_model()
    
    # Save models and results
    trainer.save_models()
    
    # Verify accuracy requirement
    best_accuracy = trainer.results[best_model_name]['test_accuracy']
    if best_accuracy >= 0.85:
        print(f"\n✅ SUCCESS: Best model achieves {best_accuracy:.2%} accuracy (≥85%)")
    else:
        print(f"\n⚠️  WARNING: Best model achieves {best_accuracy:.2%} accuracy (<85%)")
    
    print(f"\nTraining completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Models and results saved in 'models' directory")

if __name__ == "__main__":
    main()