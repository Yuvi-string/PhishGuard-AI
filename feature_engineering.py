"""
Feature Engineering for PhishGuardAI - Phishing Detection Model

This module handles advanced feature engineering for both email and URL data,
including NLP processing, TF-IDF vectorization, and custom feature extraction.
"""

import pandas as pd
import numpy as np
import re
from urllib.parse import urlparse
import tldextract
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.utils import resample
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import string
import logging
from pathlib import Path
import pickle

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('corpora/wordnet')
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')
    nltk.download('wordnet')
    nltk.download('averaged_perceptron_tagger')

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedFeatureExtractor:
    """
    Advanced feature extraction for phishing detection
    """
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        self.email_tfidf = TfidfVectorizer(
            max_features=3000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95
        )
        self.url_tfidf = TfidfVectorizer(
            analyzer='char',
            ngram_range=(2, 5),
            max_features=1000,
            min_df=2,
            max_df=0.95
        )
        self.scaler = StandardScaler()
        self.is_fitted = False
    
    def clean_text(self, text):
        """Clean and normalize text"""
        if pd.isna(text):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def extract_url_features(self, url):
        """Extract comprehensive features from URL"""
        features = {}
        
        if pd.isna(url) or url == "":
            # Return default values for empty URLs
            default_features = {
                'url_length': 0,
                'has_ip_address': 0,
                'has_at_symbol': 0,
                'double_slash_after_scheme': 0,
                'has_dash': 0,
                'subdomain_level': 0,
                'path_length': 0,
                'query_length': 0,
                'fragment_length': 0,
                'num_dots': 0,
                'num_digits': 0,
                'num_special_chars': 0,
                'suspicious_tld': 0,
                'domain_length': 0,
                'has_port': 0,
                'path_depth': 0,
                'entropy': 0,
                'suspicious_words': 0
            }
            return default_features
        
        try:
            parsed = urlparse(url)
            ext = tldextract.extract(url)
            
            # URL length
            features['url_length'] = len(url)
            
            # Check for IP address in URL
            ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
            features['has_ip_address'] = 1 if re.search(ip_pattern, url) else 0
            
            # Check for @ symbol in URL
            features['has_at_symbol'] = 1 if '@' in url else 0
            
            # Check for // after scheme (could indicate redirect)
            features['double_slash_after_scheme'] = 1 if '//' in url[6:] else 0  # Skip scheme part
            
            # Check for dash in domain
            features['has_dash'] = 1 if '-' in ext.domain else 0
            
            # Subdomain level
            features['subdomain_level'] = len(ext.subdomain.split('.')) if ext.subdomain else 0
            
            # Path length
            features['path_length'] = len(parsed.path)
            
            # Query length
            features['query_length'] = len(parsed.query)
            
            # Fragment length
            features['fragment_length'] = len(parsed.fragment)
            
            # Number of dots
            features['num_dots'] = url.count('.')
            
            # Number of digits
            features['num_digits'] = sum(c.isdigit() for c in url)
            
            # Number of special characters
            special_chars = set(string.punctuation)
            features['num_special_chars'] = sum(1 for c in url if c in special_chars)
            
            # Suspicious TLDs (common in phishing)
            suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.xyz', '.pw', '.club', '.top', '.work']
            features['suspicious_tld'] = 1 if any(tld in url.lower() for tld in suspicious_tlds) else 0
            
            # Domain length
            features['domain_length'] = len(ext.domain)
            
            # Has custom port
            features['has_port'] = 1 if parsed.port is not None else 0
            
            # Path depth (number of folders)
            features['path_depth'] = len([p for p in parsed.path.split('/') if p]) if parsed.path else 0
            
            # URL entropy (randomness measure)
            features['entropy'] = self.calculate_entropy(url)
            
            # Suspicious words count
            suspicious_words = [
                'secure', 'account', 'update', 'confirm', 'verify', 'bank', 'login',
                'signin', 'password', 'paypal', 'amazon', 'microsoft', 'apple',
                'sign-in', 'log-in', 'verification', 'alert', 'suspicious'
            ]
            features['suspicious_words'] = sum(1 for word in suspicious_words if word in url.lower())
            
        except Exception as e:
            logger.warning(f"Error extracting URL features for '{url}': {e}")
            # Return default values if parsing fails
            default_features = {
                'url_length': 0,
                'has_ip_address': 0,
                'has_at_symbol': 0,
                'double_slash_after_scheme': 0,
                'has_dash': 0,
                'subdomain_level': 0,
                'path_length': 0,
                'query_length': 0,
                'fragment_length': 0,
                'num_dots': 0,
                'num_digits': 0,
                'num_special_chars': 0,
                'suspicious_tld': 0,
                'domain_length': 0,
                'has_port': 0,
                'path_depth': 0,
                'entropy': 0,
                'suspicious_words': 0
            }
            return default_features
        
        return features
    
    def calculate_entropy(self, text):
        """Calculate entropy of a string (measure of randomness)"""
        if not text:
            return 0
        
        # Calculate character frequencies
        char_counts = {}
        for char in text:
            char_counts[char] = char_counts.get(char, 0) + 1
        
        # Calculate entropy
        entropy = 0
        text_len = len(text)
        for count in char_counts.values():
            p_x = count / text_len
            if p_x > 0:
                entropy -= p_x * np.log2(p_x)
        
        return entropy
    
    def extract_email_features(self, subject, body):
        """Extract comprehensive features from email subject and body"""
        features = {}
        
        # Combine subject and body for analysis
        combined_text = f"{subject or ''} {body or ''}"
        cleaned_text = self.clean_text(combined_text)
        
        # Length features
        features['subject_length'] = len(subject or '')
        features['body_length'] = len(body or '')
        features['combined_length'] = len(cleaned_text)
        
        # Suspicious words in subject
        suspicious_subject_words = [
            'urgent', 'immediate', 'verify', 'account', 'password', 
            'login', 'click', 'free', 'winner', 'prize', 'cash',
            'act now', 'limited time', 'congratulations', 'claim',
            'reward', 'deal', 'offer', 'sale', 'buy now', 'money',
            'payment', 'urgent', 'important', 'secure', 'update',
            'confirm', 'attention', 'warning', 'alert', 'suspicious'
        ]
        subject_lower = (subject or '').lower()
        features['suspicious_subject_count'] = sum(
            1 for word in suspicious_subject_words if word in subject_lower
        )
        
        # Suspicious words in body
        suspicious_body_words = [
            'verify', 'confirm', 'account', 'password', 'click',
            'urgent', 'immediate action', 'suspicious activity',
            'security alert', 'update now', 'limited time', 'act now',
            'personal information', 'credit card', 'ssn', 'social security',
            'bank account', 'wire transfer', 'money', 'payment',
            'log in', 'sign in', 'verify identity', 'confirm identity',
            'suspicious login', 'unauthorized access', 'blocked account'
        ]
        body_lower = (body or '').lower()
        features['suspicious_body_count'] = sum(
            1 for word in suspicious_body_words if word in body_lower
        )
        
        # Capital letters ratio
        total_chars = len(combined_text.replace(' ', ''))
        caps_count = sum(1 for c in combined_text if c.isupper())
        features['caps_ratio'] = caps_count / total_chars if total_chars > 0 else 0
        
        # Exclamation marks count
        features['exclamation_count'] = combined_text.count('!')
        
        # Question marks count
        features['question_count'] = combined_text.count('?')
        
        # Links count
        link_pattern = r'http\S+|www\S+|https\S+'
        features['link_count'] = len(re.findall(link_pattern, combined_text))
        
        # Email mentions count
        email_pattern = r'\S+@\S+'
        features['email_mention_count'] = len(re.findall(email_pattern, combined_text))
        
        # Number of sentences
        sentence_pattern = r'[.!?]+'
        features['sentence_count'] = len(re.findall(sentence_pattern, combined_text or "")) + 1
        
        # Average word length
        words = combined_text.split()
        avg_word_len = np.mean([len(word) for word in words if word]) if words else 0
        features['avg_word_length'] = avg_word_len
        
        # Special character ratio
        special_chars = sum(1 for c in combined_text if c in string.punctuation)
        features['special_char_ratio'] = special_chars / len(combined_text) if combined_text else 0
        
        # Number of numbers
        features['number_count'] = sum(c.isdigit() for c in combined_text)
        
        # Urgency indicators
        urgency_words = ['asap', 'immediately', 'right now', 'today', 'now', 'urgent']
        features['urgency_indicators'] = sum(1 for word in urgency_words if word in combined_text.lower())
        
        return features
    
    def preprocess_text(self, text):
        """Preprocess text for vectorization"""
        if pd.isna(text):
            return ""
        
        # Clean the text
        text = self.clean_text(text)
        
        # Tokenize
        try:
            tokens = word_tokenize(text)
        except:
            # Fallback if tokenization fails
            tokens = text.split()
        
        # Remove stopwords and punctuation, then lemmatize
        tokens = [
            self.lemmatizer.lemmatize(token) 
            for token in tokens 
            if token.lower() not in self.stop_words and token.isalnum()
        ]
        
        return ' '.join(tokens)
    
    def fit_transform(self, df):
        """Fit the feature extractor and transform the data"""
        logger.info("Fitting and transforming features...")
        
        # Prepare lists to hold different feature types
        url_features_list = []
        email_features_list = []
        text_features_list = []
        
        # Process each row to extract features
        for idx, row in df.iterrows():
            row_features = {}
            
            # Extract URL features if present
            if 'url' in df.columns:
                url_feat = self.extract_url_features(row.get('url', ''))
                row_features.update({f'url_{k}': v for k, v in url_feat.items()})
            
            # Extract email features if present
            if 'subject' in df.columns and 'body' in df.columns:
                email_feat = self.extract_email_features(row.get('subject', ''), row.get('body', ''))
                row_features.update({f'email_{k}': v for k, v in email_feat.items()})
            
            # Add any existing features
            for col in df.columns:
                if col not in ['url', 'subject', 'body', 'label']:
                    row_features[col] = row[col]
            
            # Add label
            row_features['label'] = row.get('label', 0)
            
            # Append to list
            if 'url' in df.columns:
                url_features_list.append(row_features)
            elif 'subject' in df.columns or 'body' in df.columns:
                email_features_list.append(row_features)
            else:
                # For datasets with pre-computed features
                text_features_list.append(row_features)
        
        # Combine all features
        all_features = url_features_list + email_features_list + text_features_list
        features_df = pd.DataFrame(all_features)
        
        # Separate features and labels
        if 'label' in features_df.columns:
            y = features_df['label'].values
            X_df = features_df.drop(['label'], axis=1)
        else:
            y = None
            X_df = features_df
        
        # Handle categorical columns by converting to numeric
        X_df = X_df.fillna(0)  # Fill any NaN values
        
        # For columns that are still not numeric, try to convert
        for col in X_df.columns:
            if X_df[col].dtype == 'object':
                # Try to convert to numeric, invalid parsing will be set as NaN
                X_df[col] = pd.to_numeric(X_df[col], errors='coerce')
        
        # Fill any remaining NaN with 0
        X_df = X_df.fillna(0)
        
        # Scale the features
        X = self.scaler.fit_transform(X_df.values)
        
        self.is_fitted = True
        
        return X, y, X_df.columns.tolist()
    
    def transform(self, df):
        """Transform new data using fitted feature extractor"""
        if not self.is_fitted:
            raise ValueError("Feature extractor must be fitted before transform")
        
        logger.info("Transforming features...")
        
        # Prepare lists to hold different feature types
        url_features_list = []
        email_features_list = []
        text_features_list = []
        
        # Process each row to extract features
        for idx, row in df.iterrows():
            row_features = {}
            
            # Extract URL features if present
            if 'url' in df.columns:
                url_feat = self.extract_url_features(row.get('url', ''))
                row_features.update({f'url_{k}': v for k, v in url_feat.items()})
            
            # Extract email features if present
            if 'subject' in df.columns and 'body' in df.columns:
                email_feat = self.extract_email_features(row.get('subject', ''), row.get('body', ''))
                row_features.update({f'email_{k}': v for k, v in email_feat.items()})
            
            # Add any existing features
            for col in df.columns:
                if col not in ['url', 'subject', 'body', 'label']:
                    row_features[col] = row[col]
            
            # Add label if present
            if 'label' in df.columns:
                row_features['label'] = row['label']
            
            # Append to list
            if 'url' in df.columns:
                url_features_list.append(row_features)
            elif 'subject' in df.columns or 'body' in df.columns:
                email_features_list.append(row_features)
            else:
                # For datasets with pre-computed features
                text_features_list.append(row_features)
        
        # Combine all features
        all_features = url_features_list + email_features_list + text_features_list
        features_df = pd.DataFrame(all_features)
        
        # Separate features and labels
        if 'label' in features_df.columns:
            y = features_df['label'].values
            X_df = features_df.drop(['label'], axis=1)
        else:
            y = None
            X_df = features_df
        
        # Ensure columns match training data
        # Fill missing columns with 0
        for col in self.feature_columns:
            if col not in X_df.columns:
                X_df[col] = 0
        
        # Reorder columns to match training data
        X_df = X_df.reindex(columns=self.feature_columns, fill_value=0)
        
        # Handle categorical columns by converting to numeric
        X_df = X_df.fillna(0)  # Fill any NaN values
        
        # For columns that are still not numeric, try to convert
        for col in X_df.columns:
            if X_df[col].dtype == 'object':
                # Try to convert to numeric, invalid parsing will be set as NaN
                X_df[col] = pd.to_numeric(X_df[col], errors='coerce')
        
        # Fill any remaining NaN with 0
        X_df = X_df.fillna(0)
        
        # Scale the features
        X = self.scaler.transform(X_df.values)
        
        return X, y


def create_training_data():
    """
    Create training data from raw collected data
    """
    logger.info("Creating training data with advanced features...")
    
    # Initialize feature extractor
    feature_extractor = AdvancedFeatureExtractor()
    
    # Load the balanced training data
    data_dir = Path("data")
    if not (data_dir / "balanced_training_data.csv").exists():
        logger.error("Balanced training data not found. Run data_pipeline.py first.")
        return
    
    df = pd.read_csv(data_dir / "balanced_training_data.csv")
    logger.info(f"Loaded {len(df)} records for feature engineering")
    
    # Transform the data
    X, y, feature_names = feature_extractor.fit_transform(df)
    
    # Save the fitted feature extractor
    with open(data_dir / "feature_extractor.pkl", 'wb') as f:
        pickle.dump(feature_extractor, f)
    
    # Save the transformed features and labels
    np.save(data_dir / "X_features_engineered.npy", X)
    if y is not None:
        np.save(data_dir / "y_labels_engineered.npy", y)
    
    # Save feature names
    with open(data_dir / "feature_names.pkl", 'wb') as f:
        pickle.dump(feature_names, f)
    
    logger.info(f"Feature engineering completed. Final shape: {X.shape}")
    if y is not None:
        logger.info(f"Label distribution: {np.bincount(y)}")
    
    return X, y, feature_names


def main():
    """
    Main function to run feature engineering
    """
    logger.info("Starting PhishGuardAI Feature Engineering Pipeline...")
    
    try:
        X, y, feature_names = create_training_data()
        logger.info("Feature engineering completed successfully!")
        
        # Print summary
        print(f"Feature matrix shape: {X.shape}")
        print(f"Number of features: {len(feature_names)}")
        if y is not None:
            print(f"Label distribution - Legitimate: {sum(y == 0)}, Phishing: {sum(y == 1)}")
            print(f"Feature names sample: {feature_names[:10]}...")  # First 10 features
        
    except Exception as e:
        logger.error(f"Error in feature engineering: {e}")
        raise


if __name__ == "__main__":
    main()