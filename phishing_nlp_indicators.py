"""
NLP Expert - Phishing Indicator Extraction Functions

Clean Python functions for extracting key phishing indicators:
- TF-IDF analysis on email body
- URL entropy calculation
- Domain age via WHOIS
- Keyword intent scoring
- Special character density analysis
"""

import re
import math
import whois
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from urllib.parse import urlparse
import tldextract
from datetime import datetime
import numpy as np

def extract_tfidf_indicators(email_body, max_features=100):
    """
    Extract TF-IDF features from email body for phishing detection
    
    Args:
        email_body (str): Email body content
        max_features (int): Maximum number of TF-IDF features to extract
    
    Returns:
        dict: TF-IDF scores and phishing-related term analysis
    """
    if not email_body or not isinstance(email_body, str):
        return {"tfidf_scores": {}, "phishing_terms_count": 0, "suspicious_density": 0.0}
    
    # Clean email body
    cleaned_body = re.sub(r'<[^>]+>', '', email_body)  # Remove HTML tags
    cleaned_body = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', cleaned_body)
    cleaned_body = cleaned_body.lower()
    
    # Phishing-related terms for analysis
    phishing_keywords = [
        'urgent', 'immediate', 'verify', 'account', 'password', 'click', 'login',
        'secure', 'update', 'confirm', 'suspended', 'limited', 'offer', 'free',
        'winner', 'prize', 'congratulations', 'act now', 'expires', 'warning'
    ]
    
    # Initialize TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        max_features=max_features,
        stop_words='english',
        ngram_range=(1, 2),
        min_df=1,
        max_df=0.95
    )
    
    try:
        # Fit and transform
        tfidf_matrix = vectorizer.fit_transform([cleaned_body])
        feature_names = vectorizer.get_feature_names_out()
        tfidf_scores = tfidf_matrix.toarray()[0]
        
        # Create feature-score mapping
        feature_dict = dict(zip(feature_names, tfidf_scores))
        
        # Count phishing-related terms
        phishing_terms_found = [term for term in phishing_keywords if term in feature_dict]
        phishing_density = len(phishing_terms_found) / max(len(feature_names), 1)
        
        return {
            "tfidf_scores": feature_dict,
            "phishing_terms_count": len(phishing_terms_found),
            "suspicious_density": round(phishing_density, 4),
            "top_phrases": dict(sorted(feature_dict.items(), key=lambda x: x[1], reverse=True)[:10])
        }
    except Exception as e:
        return {"tfidf_scores": {}, "phishing_terms_count": 0, "suspicious_density": 0.0, "error": str(e)}

def calculate_url_entropy(url):
    """
    Calculate Shannon entropy of URL to detect obfuscated or randomly generated URLs
    
    Args:
        url (str): URL string to analyze
    
    Returns:
        dict: Entropy metrics and suspiciousness indicators
    """
    if not url or not isinstance(url, str):
        return {"entropy": 0.0, "length": 0, "is_suspicious": False, "suspicious_patterns": []}
    
    try:
        # Parse URL components
        parsed = urlparse(url)
        domain_info = tldextract.extract(url)
        
        # Focus on suspicious parts for entropy calculation
        analysis_text = f"{domain_info.domain}{parsed.path}{parsed.query}"
        analysis_text = re.sub(r'[^a-zA-Z0-9]', '', analysis_text.lower())
        
        if not analysis_text:
            return {"entropy": 0.0, "length": 0, "is_suspicious": False, "suspicious_patterns": []}
        
        # Calculate Shannon entropy
        char_counts = Counter(analysis_text)
        text_length = len(analysis_text)
        
        entropy = 0.0
        for count in char_counts.values():
            probability = count / text_length
            if probability > 0:
                entropy -= probability * math.log2(probability)
        
        # Suspicious pattern detection
        suspicious_patterns = []
        
        # Check for common phishing patterns
        if re.search(r'[0-9]{5,}', url):  # Long number sequences
            suspicious_patterns.append("long_numbers")
        
        if re.search(r'[a-z]{15,}', url):  # Long alphabetic sequences
            suspicious_patterns.append("long_letters")
        
        if re.search(r'-{2,}', url):  # Multiple consecutive dashes
            suspicious_patterns.append("multiple_dashes")
        
        if re.search(r'\.{2,}', url):  # Multiple consecutive dots
            suspicious_patterns.append("multiple_dots")
        
        # Determine if suspicious based on entropy and patterns
        is_suspicious = (
            entropy > 4.0 or  # High entropy indicates randomness
            len(suspicious_patterns) > 0 or
            text_length > 50  # Very long URLs
        )
        
        return {
            "entropy": round(entropy, 4),
            "length": text_length,
            "is_suspicious": is_suspicious,
            "suspicious_patterns": suspicious_patterns,
            "normalized_entropy": round(entropy / max(math.log2(text_length), 1), 4)
        }
    except Exception as e:
        return {"entropy": 0.0, "length": 0, "is_suspicious": False, "suspicious_patterns": [], "error": str(e)}

def get_domain_age_indicators(url):
    """
    Extract domain age and registration information using WHOIS
    
    Args:
        url (str): URL to analyze domain age
    
    Returns:
        dict: Domain age metrics and registration analysis
    """
    if not url or not isinstance(url, str):
        return {
            "age_days": 0,
            "age_category": "unknown",
            "is_new": True,
            "registration_info": {},
            "risk_level": "high"
        }
    
    try:
        # Extract domain
        domain_info = tldextract.extract(url)
        domain = f"{domain_info.domain}.{domain_info.suffix}"
        
        if not domain or '.' not in domain:
            return {
                "age_days": 0,
                "age_category": "invalid",
                "is_new": True,
                "registration_info": {},
                "risk_level": "high"
            }
        
        # WHOIS lookup
        whois_info = whois.whois(domain)
        
        # Extract creation date
        creation_date = None
        if hasattr(whois_info, 'creation_date'):
            creation_date = whois_info.creation_date
        elif isinstance(whois_info, dict) and 'creation_date' in whois_info:
            creation_date = whois_info['creation_date']
        
        # Handle list format
        if isinstance(creation_date, list):
            creation_date = creation_date[0] if creation_date else None
        
        if creation_date:
            # Convert to datetime if needed
            if isinstance(creation_date, str):
                try:
                    creation_date = datetime.fromisoformat(creation_date.replace('Z', '+00:00'))
                except:
                    creation_date = None
            
            if isinstance(creation_date, datetime):
                # Calculate age
                age_days = (datetime.now() - creation_date).days
                
                # Categorize age
                if age_days < 30:
                    age_category = "very_new"
                    risk_level = "high"
                    is_new = True
                elif age_days < 180:
                    age_category = "new"
                    risk_level = "medium"
                    is_new = True
                elif age_days < 730:  # 2 years
                    age_category = "established"
                    risk_level = "low"
                    is_new = False
                else:
                    age_category = "mature"
                    risk_level = "very_low"
                    is_new = False
                
                return {
                    "age_days": age_days,
                    "age_category": age_category,
                    "is_new": is_new,
                    "registration_info": {
                        "creation_date": creation_date.isoformat(),
                        "domain": domain
                    },
                    "risk_level": risk_level
                }
        
        # Default for domains with no creation date or errors
        return {
            "age_days": 0,
            "age_category": "unknown",
            "is_new": True,
            "registration_info": {"domain": domain},
            "risk_level": "high"
        }
        
    except Exception as e:
        # Return safe defaults on WHOIS errors
        return {
            "age_days": 0,
            "age_category": "lookup_failed",
            "is_new": True,
            "registration_info": {"error": str(e)},
            "risk_level": "high"
        }

def calculate_keyword_intent_scores(text):
    """
    Score text based on phishing-related keyword intent categories
    
    Args:
        text (str): Text to analyze (email subject + body)
    
    Returns:
        dict: Intent scores across multiple phishing categories
    """
    if not text or not isinstance(text, str):
        return {
            "urgency_score": 0,
            "financial_score": 0,
            "authority_score": 0,
            "curiosity_score": 0,
            "fear_score": 0,
            "manipulation_score": 0,
            "overall_intent_risk": 0
        }
    
    # Define keyword categories for phishing intent
    intent_keywords = {
        "urgency": [
            "urgent", "immediate", "asap", "now", "today", "instant", "limited time",
            "act now", "hurry", "deadline", "expires", "last chance", "final notice"
        ],
        "financial": [
            "payment", "refund", "money", "cash", "transfer", "account", "bank",
            "credit card", "debit", "fee", "charge", "billing", "invoice", "deposit"
        ],
        "authority": [
            "verify", "confirm", "authenticate", "validate", "security", "admin",
            "official", "government", "irs", "fbi", "police", "legal", "compliance"
        ],
        "curiosity": [
            "you won", "winner", "prize", "lottery", "congratulations", "gift",
            "free", "bonus", "reward", "surprise", "special offer", "exclusive"
        ],
        "fear": [
            "suspended", "blocked", "locked", "compromised", "hacked", "breach",
            "suspicious", "alert", "warning", "danger", "threat", "problem", "issue"
        ],
        "manipulation": [
            "click here", "log in", "sign in", "update now", "verify now",
            "claim now", "access account", "secure your", "protect your"
        ]
    }
    
    # Normalize text
    normalized_text = text.lower()
    word_count = len(re.findall(r'\b\w+\b', normalized_text))
    
    # Calculate scores for each category
    scores = {}
    total_weighted_score = 0
    
    for category, keywords in intent_keywords.items():
        category_matches = 0
        category_weight = len(keywords)
        
        for keyword in keywords:
            # Count whole word matches
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, normalized_text))
            category_matches += matches
        
        # Calculate weighted percentage score
        if word_count > 0:
            score = (category_matches / word_count) * 100
        else:
            score = 0
            
        scores[f"{category}_score"] = round(score, 2)
        total_weighted_score += score * category_weight
    
    # Calculate overall intent risk (0-100)
    max_possible_score = sum(len(keywords) for keywords in intent_keywords.values()) * 100
    overall_risk = min(round((total_weighted_score / max_possible_score) * 100, 2), 100) if max_possible_score > 0 else 0
    
    scores["overall_intent_risk"] = overall_risk
    
    return scores

def analyze_special_character_density(text):
    """
    Analyze density and patterns of special characters indicative of phishing
    
    Args:
        text (str): Text to analyze
    
    Returns:
        dict: Special character density metrics and suspicious patterns
    """
    if not text or not isinstance(text, str):
        return {
            "exclamation_density": 0,
            "question_density": 0,
            "symbol_density": 0,
            "caps_ratio": 0,
            "suspicious_patterns": [],
            "overall_suspiciousness": 0
        }
    
    text_length = len(text)
    if text_length == 0:
        return {
            "exclamation_density": 0,
            "question_density": 0,
            "symbol_density": 0,
            "caps_ratio": 0,
            "suspicious_patterns": [],
            "overall_suspiciousness": 0
        }
    
    # Count specific character types
    exclamation_count = text.count('!')
    question_count = text.count('?')
    symbol_count = len(re.findall(r'[!@#$%^&*()_+=\[\]{}|;:,.<>?~`]', text))
    uppercase_count = sum(1 for c in text if c.isupper())
    letter_count = sum(1 for c in text if c.isalpha())
    
    # Calculate densities
    exclamation_density = round((exclamation_count / text_length) * 100, 2)
    question_density = round((question_count / text_length) * 100, 2)
    symbol_density = round((symbol_count / text_length) * 100, 2)
    caps_ratio = round((uppercase_count / max(letter_count, 1)) * 100, 2)
    
    # Detect suspicious patterns
    suspicious_patterns = []
    
    # Multiple consecutive special characters
    if re.search(r'[!]{3,}|[?]{3,}|[@]{2,}', text):
        suspicious_patterns.append("multiple_consecutive_chars")
    
    # Excessive exclamation/question marks
    if exclamation_count > 3:
        suspicious_patterns.append("excessive_exclamations")
    if question_count > 2:
        suspicious_patterns.append("excessive_questions")
    
    # High caps ratio (shouting)
    if caps_ratio > 50:
        suspicious_patterns.append("excessive_caps")
    
    # Suspicious symbol combinations
    if re.search(r'[!@#$%]{2,}', text):
        suspicious_patterns.append("suspicious_symbol_combos")
    
    # Calculate overall suspiciousness score (0-100)
    suspiciousness_score = 0
    
    # Weight different factors
    suspiciousness_score += min(exclamation_density * 3, 30)  # Up to 30 points
    suspiciousness_score += min(question_density * 4, 20)     # Up to 20 points
    suspiciousness_score += min(symbol_density * 2, 25)       # Up to 25 points
    suspiciousness_score += min(caps_ratio * 0.5, 15)         # Up to 15 points
    suspiciousness_score += len(suspicious_patterns) * 5      # 5 points per pattern
    
    overall_suspiciousness = min(round(suspiciousness_score, 2), 100)
    
    return {
        "exclamation_density": exclamation_density,
        "question_density": question_density,
        "symbol_density": symbol_density,
        "caps_ratio": caps_ratio,
        "suspicious_patterns": suspicious_patterns,
        "overall_suspiciousness": overall_suspiciousness
    }

def extract_comprehensive_phishing_indicators(email_subject="", email_body="", url=""):
    """
    Extract all phishing indicators from email components and URL
    
    Args:
        email_subject (str): Email subject line
        email_body (str): Email body content
        url (str): Associated URL
    
    Returns:
        dict: Complete phishing indicator analysis
    """
    # Combine text for comprehensive analysis
    full_email_text = f"{email_subject} {email_body}".strip()
    
    # Extract all indicators
    indicators = {
        # TF-IDF Analysis
        "tfidf_analysis": extract_tfidf_indicators(email_body),
        
        # URL Analysis
        "url_entropy_analysis": calculate_url_entropy(url) if url else {},
        "domain_age_analysis": get_domain_age_indicators(url) if url else {},
        
        # Intent and Character Analysis
        "keyword_intent_analysis": calculate_keyword_intent_scores(full_email_text),
        "special_char_analysis": analyze_special_character_density(full_email_text),
        "url_char_analysis": analyze_special_character_density(url) if url else {}
    }
    
    # Calculate composite phishing risk score (0-100)
    risk_components = []
    
    # TF-IDF risk (high suspicious term density)
    tfidf_data = indicators.get("tfidf_analysis", {})
    if tfidf_data.get("suspicious_density", 0) > 0.1:
        risk_components.append(tfidf_data["suspicious_density"] * 50)
    
    # URL entropy risk
    entropy_data = indicators.get("url_entropy_analysis", {})
    if entropy_data.get("is_suspicious", False):
        risk_components.append(25)
    
    # Domain age risk (new domains)
    domain_data = indicators.get("domain_age_analysis", {})
    if domain_data.get("is_new", True):
        risk_components.append(20)
    
    # Intent risk
    intent_data = indicators.get("keyword_intent_analysis", {})
    risk_components.append(intent_data.get("overall_intent_risk", 0) * 0.3)
    
    # Special character risk
    char_data = indicators.get("special_char_analysis", {})
    risk_components.append(char_data.get("overall_suspiciousness", 0) * 0.4)
    
    # Calculate final risk score
    composite_risk = min(sum(risk_components), 100)
    
    indicators["composite_phishing_risk"] = round(composite_risk, 2)
    indicators["risk_category"] = (
        "very_high" if composite_risk >= 80 else
        "high" if composite_risk >= 60 else
        "medium" if composite_risk >= 40 else
        "low" if composite_risk >= 20 else
        "very_low"
    )
    
    return indicators

# Example usage
if __name__ == "__main__":
    # Test with sample phishing email
    sample_data = {
        "subject": "URGENT: Verify Your Account Immediately!",
        "body": "Dear valued customer, your account has been suspended due to suspicious activity! Click here NOW to verify your account and prevent permanent closure. This is your FINAL WARNING! http://suspicious-bank-login-verification.com/secure-account",
        "url": "http://suspicious-bank-login-verification.com/secure-account"
    }
    
    results = extract_comprehensive_phishing_indicators(
        email_subject=sample_data["subject"],
        email_body=sample_data["body"],
        url=sample_data["url"]
    )
    
    print("=== PHISHING INDICATOR ANALYSIS ===")
    print(f"Composite Risk Score: {results['composite_phishing_risk']}/100")
    print(f"Risk Category: {results['risk_category']}")
    print(f"URL Entropy: {results['url_entropy_analysis'].get('entropy', 0)}")
    print(f"Domain Age Risk: {results['domain_age_analysis'].get('risk_level', 'unknown')}")
    print(f"Intent Risk Score: {results['keyword_intent_analysis'].get('overall_intent_risk', 0)}")
    print(f"Special Character Suspiciousness: {results['special_char_analysis'].get('overall_suspiciousness', 0)}")