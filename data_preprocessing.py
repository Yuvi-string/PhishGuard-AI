"""
Data Preprocessing Module for PhishGuardAI

Provides preprocessing functionality for phishing detection models.
"""

import pandas as pd
import numpy as np
import re
from urllib.parse import urlparse
import tldextract
from sklearn.feature_extraction.text import TfidfVectorizer
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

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

class DataPreprocessor:
    """Data preprocessing class for phishing detection"""
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
    
    def preprocess_text(self, text):
        """Preprocess text for ML models"""
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Tokenize
        tokens = word_tokenize(text)
        
        # Remove stopwords and lemmatize
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens if token not in self.stop_words and len(token) > 2]
        
        return ' '.join(tokens)
    
    def extract_url_features(self, url):
        """Extract comprehensive features from URL"""
        features = {}
        
        if not url or not isinstance(url, str):
            # Return default values for missing URL
            return {
                'url_length': 0,
                'has_ip': 0,
                'has_at_symbol': 0,
                'double_slash': 0,
                'num_dots': 0,
                'num_hyphens': 0,
                'num_digits': 0,
                'num_special_chars': 0,
                'num_subdomains': 0,
                'path_length': 0,
                'query_length': 0,
                'has_suspicious_tld': 0,
                'has_suspicious_keyword': 0,
                'is_shortened': 0,
                'entropy': 0
            }
        
        try:
            # Parse URL
            # Ensure scheme exists for proper parsing
            if not url.startswith(('http://', 'https://')):
                parse_url = 'http://' + url
            else:
                parse_url = url
                
            parsed = urlparse(parse_url)
            
            # 1. Length Features
            features['url_length'] = len(url)
            features['path_length'] = len(parsed.path)
            features['query_length'] = len(parsed.query)
            
            # 2. Count Features
            features['num_dots'] = url.count('.')
            features['num_hyphens'] = url.count('-')
            features['num_digits'] = sum(c.isdigit() for c in url)
            
            special_chars = set('!@#$%^&*()_+=[]{}|;:,.<>?/~`')
            features['num_special_chars'] = sum(1 for c in url if c in special_chars)
            
            # 3. Structural Features
            features['has_at_symbol'] = 1 if '@' in url else 0
            # Check for double slash not at the beginning
            features['double_slash'] = 1 if url.rfind('//') > 7 else 0
            
            # 4. Domain Features
            # Simple subdomain count (dots in netloc - 1 usually)
            features['num_subdomains'] = max(0, parsed.netloc.count('.') - 1)
            
            # IP address detection
            ip_pattern = r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b'
            features['has_ip'] = 1 if re.search(ip_pattern, parsed.netloc) else 0
            
            # Suspicious TLDs
            suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.xyz', '.top', '.work', '.gq', '.fo', '.cc', '.cn', '.buzz', '.online', '.live']
            features['has_suspicious_tld'] = 1 if any(url.lower().endswith(tld) for tld in suspicious_tlds) else 0
            
            # 5. Semantic Features
            suspicious_keywords = [
                'login', 'signin', 'verify', 'secure', 'account', 'update', 
                'confirm', 'bank', 'paypal', 'apple', 'google', 'microsoft',
                'service', 'support', 'security', 'billing', 'invoice',
                'wallet', 'auth', 'safu', 'bonus', 'free'
            ]
            features['has_suspicious_keyword'] = 1 if any(kw in url.lower() for kw in suspicious_keywords) else 0
            
            # URL Shorteners
            shorteners = [
                'bit.ly', 'goo.gl', 'tinyurl.com', 'ow.ly', 't.co', 
                'is.gd', 'buff.ly', 'adf.ly', 'bit.do'
            ]
            features['is_shortened'] = 1 if any(s in parsed.netloc.lower() for s in shorteners) else 0
            
            # 6. Entropy
            features['entropy'] = self.calculate_entropy(url)
            
        except Exception as e:
            # Fallback for errors
            features = {
                'url_length': len(url),
                'has_ip': 0, 'has_at_symbol': 0, 'double_slash': 0,
                'num_dots': 0, 'num_hyphens': 0, 'num_digits': 0,
                'num_special_chars': 0, 'num_subdomains': 0,
                'path_length': 0, 'query_length': 0,
                'has_suspicious_tld': 0, 'has_suspicious_keyword': 0,
                'is_shortened': 0, 'entropy': 0
            }
        
        return features

    def calculate_entropy(self, text):
        """Calculate Shannon entropy of text"""
        if not text:
            return 0
        
        # Count frequency of characters
        freq = {}
        for char in text:
            freq[char] = freq.get(char, 0) + 1
        
        # Calculate entropy
        entropy = 0
        text_len = len(text)
        for count in freq.values():
            probability = count / text_len
            entropy -= probability * np.log2(probability)
        
        return entropy

# Test the preprocessor
if __name__ == "__main__":
    preprocessor = DataPreprocessor()
    
    # Test text preprocessing
    test_text = "URGENT: Verify your ACCOUNT now! Click here: http://suspicious-link.com"
    processed = preprocessor.preprocess_text(test_text)
    print(f"Original: {test_text}")
    print(f"Processed: {processed}")
    
    # Test URL feature extraction
    test_url = "https://paypal-security-update.com/login"
    url_features = preprocessor.extract_url_features(test_url)
    print(f"\nURL: {test_url}")
    print(f"URL Features: {url_features}")
    
    # Test email feature extraction
    test_subject = "URGENT: Verify Your Account"
    test_body = "Dear customer, please verify your account immediately by clicking the link below."
    email_features = preprocessor.extract_email_features(test_subject, test_body)
    print(f"\nSubject: {test_subject}")
    print(f"Body: {test_body[:50]}...")
    print(f"Email Features: {email_features}")