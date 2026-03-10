"""
Integration example for Threat Intelligence Module with PhishGuardAI
"""

from threat_intel_module import ThreatIntelModule
import re
from typing import Dict, List, Optional


class PhishGuardAIWithThreatIntel:
    """PhishGuardAI system enhanced with threat intelligence"""
    
    def __init__(self):
        self.threat_module = ThreatIntelModule()
        # In a real implementation, you would also load your ML models here
        # self.ml_model = load_ml_model()
    
    def extract_urls_from_text(self, text: str) -> List[str]:
        """Extract URLs from text using regex"""
        url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        return url_pattern.findall(text)
    
    def extract_domains_from_text(self, text: str) -> List[str]:
        """Extract domains from text"""
        # Look for domain-like patterns in the text
        domain_pattern = re.compile(
            r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,6}\b'
        )
        domains = domain_pattern.findall(text.lower())
        # Filter out common non-suspicious domains
        common_domains = {'gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 
                         'google.com', 'microsoft.com', 'apple.com', 'amazon.com'}
        return [domain for domain in domains if domain not in common_domains]
    
    def analyze_email_with_threat_intel(self, subject: str, body: str) -> Dict:
        """Analyze email using both ML model and threat intelligence"""
        # Extract URLs and domains from email
        urls = self.extract_urls_from_text(body)
        domains_from_body = self.extract_domains_from_text(body)
        domains_from_subject = self.extract_domains_from_text(subject)
        all_domains = list(set(domains_from_body + domains_from_subject))
        
        # Get threat intelligence for URLs
        url_results = []
        for url in urls:
            result = self.threat_module.check_single_indicator(url, "url")
            url_results.append({
                "url": url,
                "risk_level": result.risk_level,
                "domain_age_days": result.domain_age_days,
                "is_safe_browsing_threat": result.is_safe_browsing_threat,
                "abuseipdb_score": result.abuseipdb_score
            })
        
        # Get threat intelligence for domains
        domain_results = []
        for domain in all_domains:
            result = self.threat_module.check_single_indicator(domain, "domain")
            domain_results.append({
                "domain": domain,
                "risk_level": result.risk_level,
                "domain_age_days": result.domain_age_days,
                "abuseipdb_score": result.abuseipdb_score
            })
        
        # Calculate overall risk based on threat intelligence
        max_url_risk = max([r['risk_level'] for r in url_results], 
                          key=lambda x: ['low', 'medium', 'high', 'critical'].index(x)) if url_results else 'low'
        max_domain_risk = max([r['risk_level'] for r in domain_results], 
                             key=lambda x: ['low', 'medium', 'high', 'critical'].index(x)) if domain_results else 'low'
        
        # Determine final risk level (in a real implementation, this would also incorporate ML model results)
        overall_risk = max([max_url_risk, max_domain_risk], 
                          key=lambda x: ['low', 'medium', 'high', 'critical'].index(x))
        
        return {
            "overall_risk_level": overall_risk,
            "urls_analyzed": url_results,
            "domains_analyzed": domain_results,
            "extracted_urls": urls,
            "extracted_domains": all_domains
        }
    
    def analyze_url_with_threat_intel(self, url: str) -> Dict:
        """Analyze URL using threat intelligence"""
        result = self.threat_module.check_single_indicator(url, "url")
        
        return {
            "url": url,
            "risk_level": result.risk_level,
            "domain_age_days": result.domain_age_days,
            "is_safe_browsing_threat": result.is_safe_browsing_threat,
            "safe_browsing_threat_types": result.safe_browsing_threat_types,
            "abuseipdb_score": result.abuseipdb_score,
            "abuseipdb_reports": result.abuseipdb_reports,
            "error_messages": result.error_messages
        }
    
    def close(self):
        """Close resources"""
        self.threat_module.close()


def main():
    """Example usage of the integrated system"""
    print("PhishGuardAI with Threat Intelligence Integration Example")
    print("=" * 60)
    
    # Create the integrated system
    phishguard = PhishGuardAIWithThreatIntel()
    
    try:
        # Example 1: Analyze a suspicious email
        print("\n1. Analyzing suspicious email:")
        subject = "Urgent: Verify Your Account Now!"
        body = """
        Dear Customer,
        
        Your account will be suspended unless you verify your credentials immediately.
        Click here to verify: https://suspicious-login-page.com/verify-account
        
        We have detected unusual activity on your account.
        
        Thank you,
        Security Team
        """
        
        email_analysis = phishguard.analyze_email_with_threat_intel(subject, body)
        print(f"Overall Risk Level: {email_analysis['overall_risk_level']}")
        print(f"URLs Found: {email_analysis['extracted_urls']}")
        print(f"Domains Found: {email_analysis['extracted_domains']}")
        
        for url_result in email_analysis['urls_analyzed']:
            print(f"  URL: {url_result['url']}")
            print(f"    Risk: {url_result['risk_level']}")
            print(f"    Domain Age: {url_result['domain_age_days']} days")
            print(f"    Safe Browsing Threat: {url_result['is_safe_browsing_threat']}")
        
        # Example 2: Analyze a specific URL
        print("\n2. Analyzing specific URL:")
        url_analysis = phishguard.analyze_url_with_threat_intel("https://paypal-security-update.com/login")
        print(f"URL: {url_analysis['url']}")
        print(f"Risk Level: {url_analysis['risk_level']}")
        print(f"Domain Age: {url_analysis['domain_age_days']} days")
        print(f"Safe Browsing Threat: {url_analysis['is_safe_browsing_threat']}")
        print(f"AbuseIPDB Score: {url_analysis['abuseipdb_score']}")
        
        # Example 3: Analyze a known safe site
        print("\n3. Analyzing known safe site:")
        safe_analysis = phishguard.analyze_url_with_threat_intel("https://www.google.com")
        print(f"URL: {safe_analysis['url']}")
        print(f"Risk Level: {safe_analysis['risk_level']}")
        print(f"Domain Age: {safe_analysis['domain_age_days']} days")
        print(f"Safe Browsing Threat: {safe_analysis['is_safe_browsing_threat']}")
        
    finally:
        phishguard.close()


if __name__ == "__main__":
    main()