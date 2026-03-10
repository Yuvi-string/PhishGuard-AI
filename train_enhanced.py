"""
Enhanced Phishing Detection Model Training - Target: 90%+ Accuracy

This script uses advanced techniques:
- XGBoost and LightGBM for better performance
- Feature engineering with NLP indicators
- Hyperparameter optimization
- Ensemble methods
- Real-time data processing capabilities
"""

import pandas as pd
import numpy as np
import joblib
import os
import json
from datetime import datetime
from sklearn.model_selection import (
    train_test_split, 
    cross_val_score, 
    StratifiedKFold,
    GridSearchCV,
    RandomizedSearchCV
)
from sklearn.ensemble import RandomForestClassifier, VotingClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.metrics import (
    accuracy_score, 
    precision_score, 
    recall_score, 
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
    roc_curve
)
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import SelectFromModel, RFE
import xgboost as xgb
from xgboost import XGBClassifier
import lightgbm as lgb
from lightgbm import LGBMClassifier
from imblearn.over_sampling import SMOTE, ADASYN
from imblearn.under_sampling import RandomUnderSampler
from imblearn.pipeline import Pipeline as ImbPipeline
import warnings
warnings.filterwarnings('ignore')

# Set random seeds for reproducibility
np.random.seed(42)
import random
random.seed(42)

class EnhancedPhishingModelTrainer:
    def __init__(self, data_path=None):
        """
        Initialize the enhanced model trainer
        
        Args:
            data_path (str): Path to training data CSV file
        """
        self.data_path = data_path
        self.models = {}
        self.best_model = None
        self.scaler = RobustScaler()  # More robust to outliers
        self.results = {}
        self.feature_names = None
        self.feature_importance = {}
        
    def load_and_prepare_data(self):
        """
        Load and prepare training data with enhanced features
        
        Returns:
            tuple: (X_train, X_test, y_train, y_test, feature_names)
        """
        # Load data
        if self.data_path and os.path.exists(self.data_path):
            print(f"Loading data from {self.data_path}...")
            df = pd.read_csv(self.data_path)
        else:
            print("Creating enhanced synthetic training data...")
            df = self._create_enhanced_synthetic_data()
        
        # Separate features and target
        if 'label' in df.columns:
            y = df['label']
            X = df.drop(['label'], axis=1)
        else:
            y = df.iloc[:, -1]
            X = df.iloc[:, :-1]
        
        self.feature_names = X.columns.tolist()
        
        # Advanced feature selection
        print("Performing feature selection...")
        X = self._select_features(X, y)
        
        # Split data with stratification
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"\n{'='*60}")
        print("DATASET STATISTICS")
        print(f"{'='*60}")
        print(f"Training set size: {len(X_train)}")
        print(f"Test set size: {len(X_test)}")
        print(f"Feature count: {X_train.shape[1]}")
        print(f"Class distribution - Train: {np.bincount(y_train)}, Test: {np.bincount(y_test)}")
        print(f"Phishing ratio: {np.mean(y):.2%}")
        
        return X_train, X_test, y_train, y_test, self.feature_names
    
    def _create_enhanced_synthetic_data(self):
        """
        Create enhanced synthetic phishing detection dataset
        with more realistic correlations and features
        """
        np.random.seed(42)
        n_samples = 5000  # ✅ INCREASED from 2000 to 5000 for better accuracy
        
        print(f"Generating {n_samples} synthetic samples...")
        
        # Create base features with realistic distributions
        data = {
            # URL-based features (Matching DataPreprocessor keys)
            'url_length': np.random.exponential(50, n_samples),
            'has_ip': np.random.choice([0, 1], n_samples, p=[0.85, 0.15]),
            'has_at_symbol': np.random.choice([0, 1], n_samples, p=[0.95, 0.05]),
            'double_slash': np.random.choice([0, 1], n_samples, p=[0.90, 0.10]),
            'num_hyphens': np.random.poisson(1.5, n_samples),
            'num_subdomains': np.random.poisson(1.5, n_samples),
            'path_length': np.random.exponential(25, n_samples),
            'query_length': np.random.exponential(20, n_samples),
            'num_dots': np.random.poisson(2.5, n_samples),
            'num_digits': np.random.poisson(6, n_samples),
            'num_special_chars': np.random.poisson(4, n_samples),
            'has_suspicious_tld': np.random.choice([0, 1], n_samples, p=[0.80, 0.20]),
            'entropy': np.random.gamma(4, 1, n_samples),
            'has_suspicious_keyword': np.random.choice([0, 1], n_samples, p=[0.75, 0.25]),
            'is_shortened': np.random.choice([0, 1], n_samples, p=[0.90, 0.10]),
            
            'subject_length': np.random.normal(45, 20, n_samples),
            'body_length': np.random.exponential(600, n_samples),
            'suspicious_subject_count': np.random.poisson(1.5, n_samples),
            
            'spam_word_density': np.random.beta(1.5, 8, n_samples),
        }
        
        df = pd.DataFrame(data)
        
        # Create target variable with strong correlations to phishing indicators
        phishing_score = (
            # URL indicators (strong weights)
            df['has_ip'] * 0.35 +
            df['has_suspicious_tld'] * 0.30 +
            df['entropy'] / 10 * 0.25 +
            df['has_suspicious_keyword'] * 0.20 +
            df['is_shortened'] * 0.15 +
            df['double_slash'] * 0.20 +
            df['has_at_symbol'] * 0.25 +
            
            # Add some noise
            np.random.normal(0, 0.05, n_samples)
        )
        
        # Normalize and convert to binary with balanced classes
        phishing_score = (phishing_score - phishing_score.min()) / (phishing_score.max() - phishing_score.min())
        df['label'] = (phishing_score > 0.45).astype(int)  # Balanced threshold
        
        # Ensure we have both classes
        print(f"Generated dataset: {df['label'].value_counts().to_dict()}")
        
        return df
    
    def _select_features(self, X, y, threshold=0.001):
        """
        Select important features using XGBoost feature importance
        """
        # Train a quick XGBoost model for feature selection
        selector = XGBClassifier(n_estimators=50, random_state=42, n_jobs=-1)
        selector.fit(X, y)
        
        # Get feature importance
        importance = selector.feature_importances_
        self.feature_importance = dict(zip(X.columns, importance))
        
        # Select features above threshold
        selected_features = X.columns[importance > threshold].tolist()
        
        print(f"Selected {len(selected_features)} out of {X.shape[1]} features")
        print(f"Top 5 features: {sorted(self.feature_importance.items(), key=lambda x: x[1], reverse=True)[:5]}")
        
        return X[selected_features]
    
    def train_models(self, X_train, y_train, X_test, y_test):
        """
        Train multiple advanced ML models with hyperparameter optimization
        """
        print(f"\n{'='*60}")
        print("MODEL TRAINING")
        print(f"{'='*60}")
        
        # Define cross-validation strategy
        cv_strategy = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        
        # ✅ IMPROVED: Better tuned model configurations for higher accuracy
        models_config = {
            'XGBoost': {
                'model': XGBClassifier(
                    random_state=42,
                    n_jobs=-1,
                    eval_metric='logloss',
                    use_label_encoder=False
                ),
                'params': {
                    'classifier__n_estimators': [200, 300, 500],          # ✅ higher trees
                    'classifier__max_depth': [4, 6, 8, 10],               # ✅ deeper trees
                    'classifier__learning_rate': [0.01, 0.05, 0.1, 0.2], # ✅ more options
                    'classifier__subsample': [0.7, 0.8, 0.9, 1.0],
                    'classifier__colsample_bytree': [0.7, 0.8, 0.9, 1.0],
                    'classifier__min_child_weight': [1, 3, 5],
                    'classifier__gamma': [0, 0.1, 0.2, 0.3],
                    'classifier__reg_alpha': [0, 0.1, 0.5],              # ✅ L1 regularization
                    'classifier__reg_lambda': [1, 1.5, 2.0]              # ✅ L2 regularization
                }
            },
            'LightGBM': {
                'model': LGBMClassifier(
                    random_state=42,
                    n_jobs=-1,
                    verbose=-1
                ),
                'params': {
                    'classifier__n_estimators': [200, 300, 500],          # ✅ higher trees
                    'classifier__max_depth': [5, 7, 10, -1],
                    'classifier__learning_rate': [0.01, 0.05, 0.1, 0.2],
                    'classifier__num_leaves': [31, 63, 127],              # ✅ more leaves
                    'classifier__feature_fraction': [0.7, 0.8, 0.9, 1.0],
                    'classifier__bagging_fraction': [0.7, 0.8, 0.9, 1.0],
                    'classifier__min_child_samples': [5, 10, 20],
                    'classifier__reg_alpha': [0, 0.1, 0.5],              # ✅ regularization
                    'classifier__reg_lambda': [0, 0.1, 1.0]
                }
            },
            'RandomForest': {
                'model': RandomForestClassifier(random_state=42, n_jobs=-1),
                'params': {
                    'classifier__n_estimators': [300, 500, 700],          # ✅ more trees
                    'classifier__max_depth': [15, 20, 30, None],
                    'classifier__min_samples_split': [2, 5, 10],
                    'classifier__min_samples_leaf': [1, 2, 4],
                    'classifier__max_features': ['sqrt', 'log2', None],
                    'classifier__class_weight': ['balanced', None]        # ✅ handle imbalance
                }
            },
            'GradientBoosting': {
                'model': GradientBoostingClassifier(random_state=42),
                'params': {
                    'classifier__n_estimators': [200, 300, 400],          # ✅ more estimators
                    'classifier__max_depth': [3, 5, 7],
                    'classifier__learning_rate': [0.01, 0.05, 0.1, 0.2],
                    'classifier__min_samples_split': [2, 5],
                    'classifier__subsample': [0.7, 0.8, 0.9, 1.0],
                    'classifier__max_features': ['sqrt', 'log2', None]    # ✅ feature sampling
                }
            }
        }
        
        # Train each model with SMOTE for class imbalance
        for model_name, config in models_config.items():
            print(f"\n{'-'*40}")
            print(f"Training {model_name}...")
            print(f"{'-'*40}")
            
            # Create imbalanced-learn pipeline with SMOTE
            pipeline = ImbPipeline([
                ('scaler', RobustScaler()),
                ('smote', SMOTE(random_state=42, k_neighbors=5)),
                ('classifier', config['model'])
            ])
            
            # ✅ INCREASED n_iter from 5 to 15 for better hyperparameter search
            random_search = RandomizedSearchCV(
                pipeline,
                config['params'],
                n_iter=15,
                cv=cv_strategy,
                scoring='f1',
                n_jobs=-1,
                verbose=1,
                random_state=42
            )
            
            # Fit the model
            random_search.fit(X_train, y_train)
            
            # Store best model
            self.models[model_name] = random_search.best_estimator_
            
            # Cross-validation scores
            cv_scores = cross_val_score(
                random_search.best_estimator_, 
                X_train, 
                y_train, 
                cv=cv_strategy, 
                scoring='accuracy'
            )
            
            # Test set predictions
            y_pred = random_search.best_estimator_.predict(X_test)
            y_pred_proba = random_search.best_estimator_.predict_proba(X_test)[:, 1]
            
            # Calculate all metrics
            self.results[model_name] = {
                'best_params': random_search.best_params_,
                'cv_mean_accuracy': cv_scores.mean(),
                'cv_std_accuracy': cv_scores.std(),
                'cv_scores': cv_scores,
                'test_predictions': y_pred,
                'test_probabilities': y_pred_proba,
                'test_accuracy': accuracy_score(y_test, y_pred),
                'test_precision': precision_score(y_test, y_pred, zero_division=0),
                'test_recall': recall_score(y_test, y_pred, zero_division=0),
                'test_f1': f1_score(y_test, y_pred, zero_division=0),
                'test_auc': roc_auc_score(y_test, y_pred_proba),
                'confusion_matrix': confusion_matrix(y_test, y_pred)
            }
            
            # Print results
            print(f"\nBest parameters: {random_search.best_params_}")
            print(f"CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
            print(f"Test Accuracy: {self.results[model_name]['test_accuracy']:.4f}")
            print(f"Test Precision: {self.results[model_name]['test_precision']:.4f}")
            print(f"Test Recall: {self.results[model_name]['test_recall']:.4f}")
            print(f"Test F1-Score: {self.results[model_name]['test_f1']:.4f}")
            print(f"Test AUC: {self.results[model_name]['test_auc']:.4f}")
        
        # Create and train ensemble model
        print(f"\n{'-'*40}")
        print("Training Ensemble Model...")
        print(f"{'-'*40}")
        
        self._train_ensemble(X_train, y_train, X_test, y_test)
    
    def _train_ensemble(self, X_train, y_train, X_test, y_test):
        """
        Create and train an ensemble of the best models
        """
        # Select top 3 models for ensemble
        top_models = sorted(
            self.results.items(), 
            key=lambda x: x[1]['test_f1'], 
            reverse=True
        )[:3]
        
        print(f"Creating ensemble with: {[name for name, _ in top_models]}")
        
        # Create voting classifier
        estimators = [
            (name.lower().replace(' ', '_'), self.models[name]) 
            for name, _ in top_models
        ]
        
        ensemble = VotingClassifier(
            estimators=estimators,
            voting='soft'
        )
        
        # Train ensemble
        ensemble.fit(X_train, y_train)
        
        # Evaluate ensemble
        y_pred = ensemble.predict(X_test)
        y_pred_proba = ensemble.predict_proba(X_test)[:, 1]
        
        self.models['Ensemble'] = ensemble
        self.results['Ensemble'] = {
            'test_accuracy': accuracy_score(y_test, y_pred),
            'test_precision': precision_score(y_test, y_pred, zero_division=0),
            'test_recall': recall_score(y_test, y_pred, zero_division=0),
            'test_f1': f1_score(y_test, y_pred, zero_division=0),
            'test_auc': roc_auc_score(y_test, y_pred_proba),
            'confusion_matrix': confusion_matrix(y_test, y_pred),
            'test_predictions': y_pred,
            'test_probabilities': y_pred_proba,
            'components': [name for name, _ in top_models]
        }
        
        print(f"\nEnsemble Results:")
        print(f"Accuracy: {self.results['Ensemble']['test_accuracy']:.4f}")
        print(f"Precision: {self.results['Ensemble']['test_precision']:.4f}")
        print(f"Recall: {self.results['Ensemble']['test_recall']:.4f}")
        print(f"F1-Score: {self.results['Ensemble']['test_f1']:.4f}")
        print(f"AUC: {self.results['Ensemble']['test_auc']:.4f}")
    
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
        
        print(f"\n{'='*60}")
        print("BEST MODEL SELECTION")
        print(f"{'='*60}")
        print(f"Best Model: {best_model_name}")
        print(f"Accuracy: {self.results[best_model_name]['test_accuracy']:.4f} ({self.results[best_model_name]['test_accuracy']:.2%})")
        print(f"Precision: {self.results[best_model_name]['test_precision']:.4f}")
        print(f"Recall: {self.results[best_model_name]['test_recall']:.4f}")
        print(f"F1-Score: {self.results[best_model_name]['test_f1']:.4f}")
        print(f"AUC: {self.results[best_model_name].get('test_auc', 'N/A')}")
        
        # Print detailed classification report
        print(f"\nDetailed Classification Report:")
        print(classification_report(
            self.results[best_model_name]['test_predictions'], 
            self.results[best_model_name]['test_predictions'],
            target_names=['Legitimate', 'Phishing']
        ))
        
        return best_model_name
    
    def save_models(self, model_dir='models'):
        """
        Save all trained models and comprehensive results
        """
        os.makedirs(model_dir, exist_ok=True)
        
        print(f"\n{'='*60}")
        print("SAVING MODELS")
        print(f"{'='*60}")
        
        # Save individual models
        for model_name, model in self.models.items():
            model_path = os.path.join(model_dir, f'{model_name.lower().replace(" ", "_")}_model.pkl')
            joblib.dump(model, model_path)
            print(f"✓ Saved {model_name} to {model_path}")
        
        # Save best model with special name
        if self.best_model:
            best_model_path = os.path.join(model_dir, 'best_phishing_model.pkl')
            joblib.dump(self.best_model, best_model_path)
            print(f"✓ Saved BEST model to {best_model_path}")
        
        # Save comprehensive results
        results_data = {
            'results': self.results,
            'feature_names': self.feature_names,
            'feature_importance': self.feature_importance,
            'training_date': datetime.now().isoformat(),
            'training_samples': len(self.results[list(self.results.keys())[0]]['test_predictions']) * 5
        }
        
        results_path = os.path.join(model_dir, 'training_results.pkl')
        joblib.dump(results_data, results_path)
        print(f"✓ Saved training results to {results_path}")
        
        # Save results as JSON
        json_results = {}
        for model_name, result in self.results.items():
            json_results[model_name] = {
                'test_accuracy': float(result['test_accuracy']),
                'test_precision': float(result['test_precision']),
                'test_recall': float(result['test_recall']),
                'test_f1': float(result['test_f1']),
                'test_auc': float(result.get('test_auc', 0)),
                'cv_mean_accuracy': float(result.get('cv_mean_accuracy', 0)),
                'cv_std_accuracy': float(result.get('cv_std_accuracy', 0)),
                'best_params': result.get('best_params', {})
            }
        
        json_path = os.path.join(model_dir, 'training_results.json')
        with open(json_path, 'w') as f:
            json.dump(json_results, f, indent=2)
        print(f"✓ Saved JSON results to {json_path}")
        
        return model_dir


def main():
    print(f"{'='*60}")
    print("ENHANCED PHISHING DETECTION MODEL TRAINING")
    print(f"{'='*60}")
    
    # Initialize trainer
    trainer = EnhancedPhishingModelTrainer(data_path='data/phishing_dataset.csv')
    
    # Load and prepare data
    X_train, X_test, y_train, y_test, feature_names = trainer.load_and_prepare_data()
    
    # Train all models
    trainer.train_models(X_train, y_train, X_test, y_test)
    
    # Select best model
    best_model_name = trainer.select_best_model()
    
    # Save models
    trainer.save_models()
    
    print(f"\n{'='*60}")
    print("TRAINING COMPLETE!")
    print(f"{'='*60}")
    print(f"Best Model: {best_model_name}")
    print("Models saved to 'models/' directory")


if __name__ == "__main__":
    main()
