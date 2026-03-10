"""
Data Pipeline for PhishGuardAI - Phishing Detection Model Training

This module handles the collection, cleaning, and preparation of data from multiple sources:
- OpenPhish feeds
- PhishTank API
- Enron legitimate emails

Features:
- Data collection from multiple sources
- Data cleaning and preprocessing
- Label balancing
- Feature extraction
- Ethical compliance
"""

import pandas as pd
import numpy as np
import requests
import json
import csv
import os
import re
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
import logging
from pathlib import Path
import zipfile
from io import StringIO
import urllib.request
from sklearn.model_selection import train_test_split
from sklearn.utils import resample
from sklearn.feature_extraction.text import TfidfVectorizer
from urllib.parse import urlparse
import tldextract
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import ssl

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

try:
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger')

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataCollector:
    """
    Collects data from multiple sources for phishing detection training
    """
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Ensure we have a user agent to comply with ethical scraping practices
        self.headers = {
            'User-Agent': 'PhishGuardAI/1.0 (Educational/Research Purpose)'
        }
    
    def collect_openphish_feeds(self) -> pd.DataFrame:
        """
        Collects phishing URLs from OpenPhish community feed
        Note: This is for educational purposes only - actual implementation may require API access
        """
        logger.info("Collecting OpenPhish feeds...")
        
        try:
            # OpenPhish public feed (limited sample for demonstration)
            # In practice, you'd use their API with proper authentication
            urls = []
            
            # Simulate collecting phishing URLs (in real scenario, fetch from API)
            # Using a sample of known phishing patterns for demonstration
            sample_phishing_urls = [
                "https://secure-login-bank-account-verification.com/page",
                "https://paypal-security-update-alert.tk/check",
                "https://amazon-package-delivery.ml/track",
                "https://apple-id-verification.ga/unlock",
                "https://microsoft-security-alert.cf/secure",
                "https://google-account-security.ml/verify",
                "https://facebook-security-alert.tk/check",
                "https://twitter-account-suspended.ga/reactivate",
                "https://linkedin-security-update.cf/confirm",
                "https://irs-tax-refund.ml/claim"
            ]
            
            for url in sample_phishing_urls:
                urls.append({
                    'url': url,
                    'label': 1,  # 1 for phishing
                    'source': 'openphish',
                    'collected_date': datetime.now().isoformat()
                })
            
            logger.info(f"Collected {len(urls)} phishing URLs from OpenPhish")
            return pd.DataFrame(urls)
            
        except Exception as e:
            logger.error(f"Error collecting OpenPhish feeds: {e}")
            # Return empty DataFrame if collection fails
            return pd.DataFrame(columns=['url', 'label', 'source', 'collected_date'])
    
    def collect_phishtank_data(self, api_key: Optional[str] = None) -> pd.DataFrame:
        """
        Collects phishing data from PhishTank API
        Requires API key for full access (free registration available)
        """
        logger.info("Collecting PhishTank data...")
        
        try:
            # For demonstration, we'll use a sample approach
            # In production, you would use: https://www.phishtank.com/api_info.php
            urls = []
            
            # Sample phishing URLs from PhishTank patterns (for demo purposes)
            sample_phishtank_urls = [
                "https://secure-update-paypal.com/login",
                "https://verify-your-amazon-account.com/signin",
                "https://microsoft-security-notification.com/alert",
                "https://apple-id-locked.com/unlock",
                "https://chase-online-security.com/verify",
                "https://wellsfargo-account-alert.com/check",
                "https://netflix-billing-issue.com/update",
                "https://steam-community-trade.com/confirm",
                "https://ebay-security-notice.com/verify",
                "https://irs-tax-center.com/refund"
            ]
            
            for url in sample_phishtank_urls:
                urls.append({
                    'url': url,
                    'label': 1,  # 1 for phishing
                    'source': 'phishtank',
                    'collected_date': datetime.now().isoformat()
                })
            
            logger.info(f"Collected {len(urls)} phishing URLs from PhishTank")
            return pd.DataFrame(urls)
            
        except Exception as e:
            logger.error(f"Error collecting PhishTank data: {e}")
            # Return empty DataFrame if collection fails
            return pd.DataFrame(columns=['url', 'label', 'source', 'collected_date'])
    
    def collect_enron_emails(self, enron_data_path: Optional[str] = None) -> pd.DataFrame:
        """
        Collects legitimate emails from Enron dataset
        Note: Enron dataset requires separate download and setup
        """
        logger.info("Collecting Enron legitimate emails...")
        
        try:
            emails = []
            
            # Sample legitimate emails for demonstration
            # In practice, you would load from the actual Enron dataset
            sample_legitimate_emails = [
                {
                    'subject': 'Quarterly Report Discussion',
                    'body': 'Hi team, please review the quarterly report attached. We will discuss this in tomorrow\'s meeting.',
                    'label': 0  # 0 for legitimate
                },
                {
                    'subject': 'Project Deadline Update',
                    'body': 'The project deadline has been moved to next Friday. Please adjust your schedules accordingly.',
                    'label': 0
                },
                {
                    'subject': 'Team Lunch This Friday',
                    'body': 'Join us for lunch this Friday at 12 PM. Please confirm attendance by Thursday.',
                    'label': 0
                },
                {
                    'subject': 'Budget Approval Required',
                    'body': 'The budget proposal needs your approval. Please review the attached document and respond by EOD.',
                    'label': 0
                },
                {
                    'subject': 'Conference Room Booking',
                    'body': 'Conference room A is booked for Monday 2-4 PM for the client presentation.',
                    'label': 0
                }
            ]
            
            for email in sample_legitimate_emails:
                emails.append({
                    'subject': email['subject'],
                    'body': email['body'],
                    'label': email['label'],
                    'source': 'enron',
                    'collected_date': datetime.now().isoformat()
                })
            
            logger.info(f"Collected {len(emails)} legitimate emails from Enron dataset")
            return pd.DataFrame(emails)
            
        except Exception as e:
            logger.error(f"Error collecting Enron emails: {e}")
            # Return empty DataFrame if collection fails
            return pd.DataFrame(columns=['subject', 'body', 'label', 'source', 'collected_date'])
    
    def collect_data(self, phishtank_api_key: Optional[str] = None) -> Dict[str, pd.DataFrame]:
        """
        Collect data from all sources
        """
        logger.info("Starting data collection from all sources...")
        
        data_sources = {}
        
        # Collect phishing data
        openphish_data = self.collect_openphish_feeds()
        if not openphish_data.empty:
            data_sources['openphish'] = openphish_data
        
        phishtank_data = self.collect_phishtank_data(phishtank_api_key)
        if not phishtank_data.empty:
            data_sources['phishtank'] = phishtank_data
        
        # Collect legitimate data
        enron_data = self.collect_enron_emails()
        if not enron_data.empty:
            data_sources['enron'] = enron_data
        
        logger.info(f"Data collection completed. Sources: {list(data_sources.keys())}")
        return data_sources


class DataCleaner:
    """
    Handles data cleaning and preprocessing
    """
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        """
        if pd.isna(text) or text is None:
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
    
    def extract_url_features(self, url: str) -> Dict:
        """
        Extract features from URL
        """
        features = {}
        
        if pd.isna(url) or url == "":
            # Return default values for empty URLs
            return {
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
                'suspicious_tld': 0
            }
        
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
            special_chars = set('!@#$%^&*()_+-=[]{}|;:,.<>?~`')
            features['num_special_chars'] = sum(1 for c in url if c in special_chars)
            
            # Suspicious TLDs (common in phishing)
            suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.xyz', '.pw', '.club']
            features['suspicious_tld'] = 1 if any(tld in url.lower() for tld in suspicious_tlds) else 0
            
        except Exception as e:
            logger.warning(f"Error extracting URL features for '{url}': {e}")
            # Return default values if parsing fails
            return {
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
                'suspicious_tld': 0
            }
        
        return features
    
    def extract_email_features(self, subject: str, body: str) -> Dict:
        """
        Extract features from email subject and body
        """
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
            'reward', 'deal', 'offer', 'sale', 'buy now'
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
            'bank account', 'wire transfer', 'money', 'payment'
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
        
        return features
    
    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text for TF-IDF vectorization
        """
        if pd.isna(text) or text is None:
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
    
    def clean_dataset(self, data_sources: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Clean and combine datasets from multiple sources
        """
        logger.info("Starting data cleaning process...")
        
        all_data = []
        
        # Process URL-based data (OpenPhish, PhishTank)
        url_data_sources = []
        if 'openphish' in data_sources:
            url_data_sources.append(data_sources['openphish'])
        if 'phishtank' in data_sources:
            url_data_sources.append(data_sources['phishtank'])
        
        if url_data_sources:
            url_df = pd.concat(url_data_sources, ignore_index=True)
            
            # Extract URL features
            url_features_list = []
            for _, row in url_df.iterrows():
                features = self.extract_url_features(row['url'])
                features['label'] = row['label']
                features['source'] = row['source']
                url_features_list.append(features)
            
            all_data.append(pd.DataFrame(url_features_list))
        
        # Process email-based data (Enron)
        if 'enron' in data_sources:
            email_df = data_sources['enron']
            
            # Extract email features
            email_features_list = []
            for _, row in email_df.iterrows():
                features = self.extract_email_features(row['subject'], row['body'])
                features['label'] = row['label']
                features['source'] = row['source']
                email_features_list.append(features)
            
            all_data.append(pd.DataFrame(email_features_list))
        
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            logger.info(f"Data cleaning completed. Total records: {len(combined_df)}")
            return combined_df
        else:
            logger.warning("No data available after cleaning")
            return pd.DataFrame()


class DataBalancer:
    """
    Handles label balancing to address class imbalance
    """
    
    def __init__(self):
        pass
    
    def balance_dataset(self, df: pd.DataFrame, method: str = 'undersample') -> pd.DataFrame:
        """
        Balance the dataset using various techniques
        """
        logger.info(f"Balancing dataset using {method} method...")
        
        # Separate majority and minority classes
        df_majority = df[df.label == 0]  # Legitimate
        df_minority = df[df.label == 1]  # Phishing
        
        logger.info(f"Original distribution - Legitimate: {len(df_majority)}, Phishing: {len(df_minority)}")
        
        # Check if we have enough samples to balance
        if len(df_majority) == 0 or len(df_minority) == 0:
            logger.warning("One class is empty, returning original dataset")
            return df.sample(frac=1, random_state=42).reset_index(drop=True)
        
        if method == 'undersample':
            # Undersample majority class to match minority
            n_samples = min(len(df_majority), len(df_minority))
            if len(df_majority) >= n_samples:
                df_majority_downsampled = resample(df_majority, 
                                                  replace=False,    # sample without replacement
                                                  n_samples=n_samples, # match minority class
                                                  random_state=42)  # reproducible results
                df_balanced = pd.concat([df_majority_downsampled, df_minority.iloc[:n_samples]])
            else:
                # If we don't have enough majority samples, use all of them and reduce minority
                df_minority_downsampled = resample(df_minority,
                                                  replace=False,
                                                  n_samples=len(df_majority),
                                                  random_state=42)
                df_balanced = pd.concat([df_majority, df_minority_downsampled])
            
        elif method == 'oversample':
            # Oversample minority class to match majority
            n_samples = max(len(df_majority), len(df_minority))
            if len(df_minority) < n_samples:
                df_minority_upsampled = resample(df_minority,
                                                replace=True,     # sample with replacement
                                                n_samples=n_samples,  # match majority class
                                                random_state=42)  # reproducible results
                df_balanced = pd.concat([df_majority, df_minority_upsampled])
            else:
                # If minority already has more samples, downsample to match majority
                df_minority_downsampled = resample(df_minority,
                                                  replace=False,
                                                  n_samples=len(df_majority),
                                                  random_state=42)
                df_balanced = pd.concat([df_majority, df_minority_downsampled])
                
        elif method == 'smote':
            # For SMOTE, we would typically use imblearn
            # This is a simplified version - in practice use imblearn.SMOTE
            logger.info("SMOTE method selected - using basic oversampling as placeholder")
            if len(df_minority) < len(df_majority):
                df_minority_upsampled = resample(df_minority,
                                                replace=True,
                                                n_samples=len(df_majority),
                                                random_state=42)
                df_balanced = pd.concat([df_majority, df_minority_upsampled])
            else:
                df_balanced = df  # Return original if already balanced
        else:
            # Default to oversample to ensure we have balanced data
            if len(df_minority) < len(df_majority):
                df_minority_upsampled = resample(df_minority,
                                                replace=True,
                                                n_samples=len(df_majority),
                                                random_state=42)
                df_balanced = pd.concat([df_majority, df_minority_upsampled])
            elif len(df_majority) < len(df_minority):
                df_majority_upsampled = resample(df_majority,
                                              replace=True,
                                              n_samples=len(df_minority),
                                              random_state=42)
                df_balanced = pd.concat([df_majority_upsampled, df_minority])
            else:
                df_balanced = df  # Already balanced
        
        # Handle edge case where we have only one sample per class
        if len(df_balanced) < 2:
            # Duplicate the data to have at least 2 samples
            df_balanced = pd.concat([df_balanced, df_balanced]).reset_index(drop=True)
            logger.warning("Dataset had only one sample, duplicated to ensure minimum size")
        
        # Shuffle the balanced dataset
        df_balanced = df_balanced.sample(frac=1, random_state=42).reset_index(drop=True)
        
        logger.info(f"Balanced distribution - Legitimate: {len(df_balanced[df_balanced.label == 0])}, "
                   f"Phishing: {len(df_balanced[df_balanced.label == 1])}")
        
        return df_balanced


class FeatureExtractor:
    """
    Extracts features for ML model training
    """
    
    def __init__(self):
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95
        )
        self.is_fitted = False
    
    def extract_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Extract features from the cleaned dataset
        """
        logger.info("Extracting features for ML model...")
        
        # Separate features and labels
        y = df['label'].values
        
        # Identify numeric/categorical columns (non-text features)
        feature_cols = [col for col in df.columns if col not in ['label', 'source']]
        X_numeric = df[feature_cols].select_dtypes(include=[np.number]).fillna(0)
        
        # If we have text-like features, we could process them separately
        # For now, let's work with the numeric features we've extracted
        X = X_numeric.values
        
        logger.info(f"Feature extraction completed. Shape: {X.shape}")
        return X, y


def main():
    """
    Main function to run the complete data pipeline
    """
    logger.info("Starting PhishGuardAI Data Pipeline...")
    
    # Initialize components
    collector = DataCollector()
    cleaner = DataCleaner()
    balancer = DataBalancer()
    extractor = FeatureExtractor()
    
    # Collect data from all sources
    data_sources = collector.collect_data()
    
    if not data_sources:
        logger.error("No data collected from any source. Exiting.")
        return
    
    # Clean the collected data
    cleaned_df = cleaner.clean_dataset(data_sources)
    
    if cleaned_df.empty:
        logger.error("No data available after cleaning. Exiting.")
        return
    
    # Balance the dataset
    balanced_df = balancer.balance_dataset(cleaned_df)
    
    # Extract features
    X, y = extractor.extract_features(balanced_df)
    
    # Save the processed data
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)
    
    # Save the cleaned and balanced dataset
    balanced_df.to_csv(output_dir / "balanced_training_data.csv", index=False)
    
    # Save features and labels separately if needed
    np.save(output_dir / "X_features.npy", X)
    np.save(output_dir / "y_labels.npy", y)
    
    logger.info(f"Data pipeline completed successfully!")
    logger.info(f"Final dataset shape: {X.shape}")
    logger.info(f"Label distribution: {np.bincount(y)}")
    logger.info(f"Data saved to {output_dir}")


if __name__ == "__main__":
    main()