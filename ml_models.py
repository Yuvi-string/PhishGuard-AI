import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, classification_report
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.decomposition import TruncatedSVD
from data_preprocessing import DataPreprocessor
import xgboost as xgb
from xgboost import XGBClassifier
import lightgbm as lgb
from lightgbm import LGBMClassifier
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
import warnings
warnings.filterwarnings('ignore')

class PhishingDetectionModel:
    def __init__(self):
        self.preprocessor = DataPreprocessor()
        self.models = {}
        self.best_model = None
        self.scaler = StandardScaler()
        self.numeric_feature_names = []
        self.text_feature_names = []
        self.smote = SMOTE(random_state=42)
        
        # Initialize vectorizers with more features
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=5000, 
            stop_words='english', 
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95
        )
        
        # Enhanced character-level vectorizer for detecting obfuscation
        self.char_vectorizer = TfidfVectorizer(
            analyzer='char',
            ngram_range=(2, 5),
            max_features=2000,
            min_df=2,
            max_df=0.95
        )
        
    def prepare_features(self, df):
        """Prepare features from the dataset"""
        features_list = []
        
        for idx, row in df.iterrows():
            # Extract URL features
            url_features = self.preprocessor.extract_url_features(row.get('url', ''))
            
            # Extract email features (subject and body)
            subject = str(row.get('subject', '')) if pd.notna(row.get('subject')) else ''
            body = str(row.get('body', '')) if pd.notna(row.get('body')) else ''
            email_features = self.preprocessor.extract_email_features(subject, body)
            
            # Combine all features
            combined_features = {**url_features, **email_features}
            features_list.append(combined_features)
        
        # Convert to DataFrame
        features_df = pd.DataFrame(features_list)
        
        # Fill NaN values with 0
        features_df = features_df.fillna(0)
        
        # Store feature names for later use
        self.numeric_feature_names = features_df.columns.tolist()
        
        return features_df
    
    def prepare_text_features(self, df):
        """Prepare text features using TF-IDF and character-level features"""
        # Combine subject and body for text analysis
        texts = []
        char_texts = []  # For character-level features
        
        for idx, row in df.iterrows():
            subject = str(row.get('subject', '')) if pd.notna(row.get('subject')) else ''
            body = str(row.get('body', '')) if pd.notna(row.get('body')) else ''
            combined_text = f"{subject} {body}"
            
            # Process text for word-level features
            processed_text = self.preprocessor.preprocess_text(combined_text)
            texts.append(processed_text)
            
            # Process text for character-level features (to catch obfuscation)
            char_texts.append(combined_text.lower())  # Use original for character patterns
        
        # Fit and transform with TF-IDF for word-level features
        word_features = self.tfidf_vectorizer.fit_transform(texts)
        
        # Fit and transform with character-level TF-IDF
        char_features = self.char_vectorizer.fit_transform(char_texts)
        
        # Combine word and character features
        from scipy.sparse import hstack
        combined_text_features = hstack([word_features, char_features])
        
        return combined_text_features
    
    def create_ensemble_model(self):
        """Create an ensemble of multiple classifiers"""
        # Define base estimators
        estimators = [
            ('lr', LogisticRegression(random_state=42, max_iter=1000)),
            ('rf', RandomForestClassifier(n_estimators=100, random_state=42)),
            ('xgb', XGBClassifier(random_state=42, eval_metric='logloss')),
            ('lgb', LGBMClassifier(random_state=42, verbose=-1))
        ]
        
        # Create voting classifier
        ensemble = VotingClassifier(
            estimators=estimators,
            voting='soft'  # Use probability averaging
        )
        
        return ensemble
    
    def train_models(self, df):
        """Train multiple ML models and select the best one"""
        print("Starting model training...")
        
        # Prepare features
        numerical_features = self.prepare_features(df)
        text_features = self.prepare_text_features(df)
        
        # Combine features
        X_numerical = numerical_features.values
        X_text = text_features
        
        # Scale numerical features
        X_numerical_scaled = self.scaler.fit_transform(X_numerical)
        
        # Convert scaled numerical to sparse matrix to combine with text features
        from scipy.sparse import csr_matrix
        X_numerical_sparse = csr_matrix(X_numerical_scaled)
        
        # Combine scaled numerical and text features
        from scipy.sparse import hstack
        X_combined = hstack([X_numerical_sparse, X_text])
        
        # Get target variable
        y = df['label'].values  # Assuming 'label' column exists (1 for phishing, 0 for legitimate)
        
        # Split data with stratification
        X_train, X_test, y_train, y_test = train_test_split(
            X_combined, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Apply SMOTE to training data to handle class imbalance
        print("Applying SMOTE for class imbalance...")
        X_train_resampled, y_train_resampled = self.smote.fit_resample(X_train, y_train)
        
        # Define models to train
        models = {
            'logistic_regression': LogisticRegression(random_state=42, max_iter=1000),
            'random_forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'xgboost': XGBClassifier(random_state=42, eval_metric='logloss'),
            'lightgbm': LGBMClassifier(random_state=42, verbose=-1),
            'naive_bayes': MultinomialNB(),
            'svm': SVC(probability=True, random_state=42)
        }
        
        # Train and evaluate each model
        results = {}
        for name, model in models.items():
            print(f"Training {name}...")
            
            # Train model
            model.fit(X_train_resampled, y_train_resampled)
            
            # Make predictions
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
            
            # Calculate metrics
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, zero_division=0)
            recall = recall_score(y_test, y_pred, zero_division=0)
            f1 = f1_score(y_test, y_pred, zero_division=0)
            auc = roc_auc_score(y_test, y_pred_proba) if y_pred_proba is not None else 0
            
            results[name] = {
                'model': model,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'auc': auc
            }
            
            print(f"{name} - Accuracy: {accuracy:.4f}, Precision: {precision:.4f}, "
                  f"Recall: {recall:.4f}, F1: {f1:.4f}, AUC: {auc:.4f}")
        
        # Create and train ensemble model
        print("Training ensemble model...")
        ensemble_model = self.create_ensemble_model()
        ensemble_model.fit(X_train_resampled, y_train_resampled)
        
        # Evaluate ensemble
        y_pred_ensemble = ensemble_model.predict(X_test)
        y_pred_proba_ensemble = ensemble_model.predict_proba(X_test)[:, 1]
        
        ensemble_accuracy = accuracy_score(y_test, y_pred_ensemble)
        ensemble_precision = precision_score(y_test, y_pred_ensemble, zero_division=0)
        ensemble_recall = recall_score(y_test, y_pred_ensemble, zero_division=0)
        ensemble_f1 = f1_score(y_test, y_pred_ensemble, zero_division=0)
        ensemble_auc = roc_auc_score(y_test, y_pred_proba_ensemble)
        
        results['ensemble'] = {
            'model': ensemble_model,
            'accuracy': ensemble_accuracy,
            'precision': ensemble_precision,
            'recall': ensemble_recall,
            'f1_score': ensemble_f1,
            'auc': ensemble_auc
        }
        
        print(f"Ensemble - Accuracy: {ensemble_accuracy:.4f}, Precision: {ensemble_precision:.4f}, "
              f"Recall: {ensemble_recall:.4f}, F1: {ensemble_f1:.4f}, AUC: {ensemble_auc:.4f}")
        
        # Select best model based on F1 score
        best_model_name = max(results.keys(), key=lambda k: results[k]['f1_score'])
        self.best_model = results[best_model_name]['model']
        self.models = results
        
        print(f"\nBest model: {best_model_name}")
        print(f"F1 Score: {results[best_model_name]['f1_score']:.4f}")
        print(f"Accuracy: {results[best_model_name]['accuracy']:.4f}")
        print(f"AUC: {results[best_model_name]['auc']:.4f}")
        
        # Print detailed classification report for the best model
        best_y_pred = self.best_model.predict(X_test)
        print("\nDetailed Classification Report:")
        print(classification_report(y_test, best_y_pred, target_names=['Legitimate', 'Phishing']))
        
        return results
    
    def predict(self, subject=None, body=None, url=None):
        """Make prediction on new data"""
        if self.best_model is None:
            raise ValueError("Model not trained yet. Call train_models() first.")
        
        # Create a dummy dataframe for single prediction
        df_single = pd.DataFrame({
            'subject': [subject if subject else ''],
            'body': [body if body else ''],
            'url': [url if url else '']
        })
        
        # Prepare features
        numerical_features = self.prepare_features(df_single)
        text_features = self.tfidf_vectorizer.transform([
            self.preprocessor.preprocess_text(f"{subject if subject else ''} {body if body else ''}")
        ])
        
        # Transform character-level features
        char_features = self.char_vectorizer.transform([
            f"{subject if subject else ''} {body if body else ''}".lower()
        ])
        
        # Combine word and character features
        from scipy.sparse import hstack
        combined_text_features = hstack([text_features, char_features])
        
        # Scale numerical features
        X_numerical_scaled = self.scaler.transform(numerical_features.values)
        
        # Convert scaled numerical to sparse matrix
        from scipy.sparse import csr_matrix
        X_numerical_sparse = csr_matrix(X_numerical_scaled)
        
        # Combine features
        X_combined = hstack([X_numerical_sparse, combined_text_features])
        
        # Make prediction
        prediction = self.best_model.predict(X_combined)[0]
        probability = self.best_model.predict_proba(X_combined)[0] if hasattr(self.best_model, 'predict_proba') else None
        
        return {
            'prediction': int(prediction),  # 1 for phishing, 0 for legitimate
            'probability': float(probability[1]) if probability is not None else None,
            'confidence': float(max(probability)) if probability is not None else None
        }
    
    def predict_proba(self, subject=None, body=None, url=None):
        """Get prediction probabilities"""
        if self.best_model is None:
            raise ValueError("Model not trained yet. Call train_models() first.")
        
        # Create a dummy dataframe for single prediction
        df_single = pd.DataFrame({
            'subject': [subject if subject else ''],
            'body': [body if body else ''],
            'url': [url if url else '']
        })
        
        # Prepare features (same as predict method)
        numerical_features = self.prepare_features(df_single)
        text_features = self.tfidf_vectorizer.transform([
            self.preprocessor.preprocess_text(f"{subject if subject else ''} {body if body else ''}")
        ])
        
        # Transform character-level features
        char_features = self.char_vectorizer.transform([
            f"{subject if subject else ''} {body if body else ''}".lower()
        ])
        
        # Combine word and character features
        from scipy.sparse import hstack
        combined_text_features = hstack([text_features, char_features])
        
        # Scale numerical features
        X_numerical_scaled = self.scaler.transform(numerical_features.values)
        
        # Convert scaled numerical to sparse matrix
        from scipy.sparse import csr_matrix
        X_numerical_sparse = csr_matrix(X_numerical_scaled)
        
        # Combine features
        X_combined = hstack([X_numerical_sparse, combined_text_features])
        
        # Get prediction probabilities
        if hasattr(self.best_model, 'predict_proba'):
            proba = self.best_model.predict_proba(X_combined)[0]
            return {
                'legitimate_probability': float(proba[0]),
                'phishing_probability': float(proba[1]),
                'confidence': float(max(proba))
            }
        else:
            # If model doesn't support predict_proba, return basic info
            prediction = self.best_model.predict(X_combined)[0]
            return {
                'legitimate_probability': 0.0 if prediction == 1 else 1.0,
                'phishing_probability': 1.0 if prediction == 1 else 0.0,
                'confidence': 0.5  # Default confidence when probabilities unavailable
            }
    
    def save_model(self, filepath):
        """Save the trained model"""
        model_data = {
            'model': self.best_model,
            'models': self.models,
            'scaler': self.scaler,
            'tfidf_vectorizer': self.tfidf_vectorizer,
            'char_vectorizer': self.char_vectorizer,
            'preprocessor': self.preprocessor,
            'numeric_feature_names': self.numeric_feature_names,
            'smote': self.smote
        }
        joblib.dump(model_data, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath):
        """Load a trained model"""
        model_data = joblib.load(filepath)
        self.best_model = model_data['model']
        self.models = model_data['models']
        self.scaler = model_data['scaler']
        self.tfidf_vectorizer = model_data['tfidf_vectorizer']
        self.char_vectorizer = model_data['char_vectorizer']
        self.preprocessor = model_data['preprocessor']
        self.numeric_feature_names = model_data['numeric_feature_names']
        self.smote = model_data['smote']
        print(f"Model loaded from {filepath}")
        
        # Verify the model works by running a simple prediction
        try:
            # Test prediction with dummy data
            test_result = self.predict(
                subject="Test subject",
                body="Test body",
                url="https://example.com"
            )
            print("Model loaded and working correctly")
        except Exception as e:
            print(f"Warning: Model may not be functioning properly: {e}")

# Example usage and testing
if __name__ == "__main__":
    # Create a sample dataset for testing
    sample_data = pd.DataFrame({
        'subject': [
            'URGENT: Verify Your Account Now!',
            'Meeting Tomorrow at 10 AM',
            'Win a Free iPhone - Click Here!',
            'Weekly Team Report',
            'Bank Security Alert - Act Now!',
            'Special Offer Just For You!',
            'Invoice Payment Required',
            'Your Amazon Order Has Been Shipped',
            'Free Gift Card Inside - Limited Time!',
            'PayPal Transaction Confirmation'
        ],
        'body': [
            'Dear user, please click the link to verify your account immediately.',
            'Hi team, just confirming tomorrow\'s meeting at 10 AM in conference room A.',
            'Congratulations! You\'ve won a free iPhone. Click here to claim now!',
            'Please find attached the weekly team report for review.',
            'We detected suspicious activity on your account. Verify immediately.',
            'Exclusive offer just for our premium customers. Act now before it expires!',
            'Your invoice payment is overdue. Please process payment immediately.',
            'Great news! Your recent Amazon order has been shipped and is on its way.',
            'Free gift card inside! Limited time offer, claim yours today.',
            'Your PayPal transaction has been confirmed. See details below.'
        ],
        'url': [
            'https://secure-login-bank-account-verification.com/page',
            'https://company-site.com/meeting-notes',
            'https://free-gift-claim-now.xyz/promo',
            'https://internal-docs.company.com/reports',
            'https://bank-security-alert-check.tk/verify',
            'https://exclusive-offer-deal.ml/special',
            'https://invoice-payment-required.ga/process',
            'https://amazon-order-shipped.com/track',
            'https://free-gift-card-offer.cf/claim',
            'https://paypal-transaction-confirm.com/details'
        ],
        'label': [1, 0, 1, 0, 1, 1, 1, 0, 1, 0]  # 1 for phishing, 0 for legitimate
    })
    
    # Initialize and train the model
    model = PhishingDetectionModel()
    results = model.train_models(sample_data)
    
    # Test prediction
    print("\n" + "="*50)
    print("TESTING PREDICTIONS")
    print("="*50)
    
    # Test case 1: Phishing email
    test_result1 = model.predict(
        subject="URGENT: Verify Your Account Now!",
        body="Dear user, please click the link to verify your account immediately.",
        url="https://secure-login-bank-account-verification.com/page"
    )
    
    print("\nTest 1 - Phishing Email:")
    print(f"Prediction: {'Phishing' if test_result1['prediction'] == 1 else 'Legitimate'}")
    print(f"Probability: {test_result1['probability']:.4f}")
    print(f"Confidence: {test_result1['confidence']:.4f}")
    
    # Get detailed probabilities
    proba_result1 = model.predict_proba(
        subject="URGENT: Verify Your Account Now!",
        body="Dear user, please click the link to verify your account immediately.",
        url="https://secure-login-bank-account-verification.com/page"
    )
    print(f"Detailed Probabilities: {proba_result1}")
    
    # Test case 2: Legitimate email
    test_result2 = model.predict(
        subject="Meeting Tomorrow at 10 AM",
        body="Hi team, just confirming tomorrow's meeting at 10 AM in conference room A.",
        url="https://company-site.com/meeting-notes"
    )
    
    print("\nTest 2 - Legitimate Email:")
    print(f"Prediction: {'Phishing' if test_result2['prediction'] == 1 else 'Legitimate'}")
    print(f"Probability: {test_result2['probability']:.4f}")
    print(f"Confidence: {test_result2['confidence']:.4f}")
    
    # Get detailed probabilities
    proba_result2 = model.predict_proba(
        subject="Meeting Tomorrow at 10 AM",
        body="Hi team, just confirming tomorrow's meeting at 10 AM in conference room A.",
        url="https://company-site.com/meeting-notes"
    )
    print(f"Detailed Probabilities: {proba_result2}")
    
    # Save the model
    model.save_model('phishing_detection_model.pkl')
    
    print("\nModel training and testing completed successfully!")