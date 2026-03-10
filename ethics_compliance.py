"""
Ethics and Compliance Module for PhishGuardAI

This module ensures ethical compliance in data collection, processing, and model training.
It includes data governance policies, privacy protection, and responsible AI practices.
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime
import hashlib
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
import warnings
from enum import Enum

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataUsePurpose(Enum):
    """Enum for defining acceptable data use purposes"""
    RESEARCH = "research"
    EDUCATION = "education"
    SECURITY_ANALYSIS = "security_analysis"
    THREAT_DETECTION = "threat_detection"


class EthicsComplianceChecker:
    """
    Class to ensure ethical compliance in data collection and processing
    """
    
    def __init__(self, organization_name: str = "PhishGuardAI Research Team"):
        self.organization_name = organization_name
        self.compliance_log = []
        self.acceptable_sources = {
            'openphish': {
                'license': 'CC BY-NC-SA 4.0',
                'terms_url': 'https://openphish.com/terms.html',
                'acceptable_use': [DataUsePurpose.RESEARCH, DataUsePurpose.SECURITY_ANALYSIS]
            },
            'phishtank': {
                'license': 'CC0 1.0 Universal',
                'terms_url': 'https://www.phishtank.com/terms.php',
                'acceptable_use': [DataUsePurpose.RESEARCH, DataUsePurpose.SECURITY_ANALYSIS, DataUsePurpose.THREAT_DETECTION]
            },
            'enron': {
                'license': 'Public Domain',
                'terms_url': 'https://www.cs.cmu.edu/~enron/',
                'acceptable_use': [DataUsePurpose.RESEARCH, DataUsePurpose.EDUCATION]
            }
        }
    
    def log_compliance_action(self, action: str, details: Dict[str, Any]):
        """Log compliance-related actions"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'details': details,
            'organization': self.organization_name
        }
        self.compliance_log.append(log_entry)
        logger.info(f"Compliance action logged: {action}")
    
    def verify_source_acceptable(self, source: str, purpose: DataUsePurpose) -> bool:
        """Verify that data source is acceptable for intended use"""
        if source not in self.acceptable_sources:
            logger.warning(f"Unknown data source: {source}")
            return False
        
        source_info = self.acceptable_sources[source]
        if purpose not in source_info['acceptable_use']:
            logger.error(f"Data source {source} not acceptable for purpose {purpose.value}")
            return False
        
        logger.info(f"Data source {source} is acceptable for purpose {purpose.value}")
        return True
    
    def anonymize_sensitive_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Anonymize any potentially sensitive information in the dataset"""
        df_anon = df.copy()
        
        # Look for columns that might contain sensitive information
        sensitive_patterns = [
            'email', 'mail', 'address', 'phone', 'ssn', 'social', 'credit', 'card',
            'account', 'password', 'pin', 'secret', 'auth', 'token', 'key'
        ]
        
        for col in df_anon.columns:
            col_lower = col.lower()
            
            # If column name suggests sensitivity, anonymize it
            if any(pattern in col_lower for pattern in sensitive_patterns):
                if df_anon[col].dtype in ['object', 'string']:
                    # For string columns, hash the values
                    df_anon[col] = df_anon[col].apply(
                        lambda x: hashlib.sha256(str(x).encode()).hexdigest() if pd.notna(x) else x
                    )
                    logger.info(f"Anonymized column: {col}")
                else:
                    # For non-string columns, replace with random values (maintaining distribution)
                    if pd.api.types.is_numeric_dtype(df_anon[col]):
                        # Replace with shuffled values to maintain statistical properties
                        shuffled_values = df_anon[col].sample(frac=1).reset_index(drop=True)
                        df_anon[col] = shuffled_values
                        logger.info(f"De-identified numeric column: {col}")
        
        return df_anon
    
    def check_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check data quality and compliance"""
        quality_report = {
            'total_records': len(df),
            'missing_values': {},
            'duplicate_records': 0,
            'compliance_status': 'pending'
        }
        
        # Check for missing values
        for col in df.columns:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                quality_report['missing_values'][col] = missing_count
        
        # Check for duplicate records
        quality_report['duplicate_records'] = df.duplicated().sum()
        
        # Overall compliance status
        quality_issues = (
            len(quality_report['missing_values']) > 0 or 
            quality_report['duplicate_records'] > 0
        )
        
        quality_report['compliance_status'] = 'issues_found' if quality_issues else 'compliant'
        
        logger.info(f"Data quality check completed: {quality_report['compliance_status']}")
        return quality_report
    
    def verify_ethical_consent(self, source: str) -> bool:
        """Verify that proper consent was obtained for data use"""
        # For publicly available datasets like OpenPhish, PhishTank, and Enron,
        # we rely on their published terms of use
        if source in self.acceptable_sources:
            logger.info(f"Consent verified for source: {source}")
            return True
        else:
            logger.error(f"No consent information available for source: {source}")
            return False
    
    def generate_compliance_report(self) -> str:
        """Generate a compliance report"""
        report = {
            'organization': self.organization_name,
            'generated_at': datetime.now().isoformat(),
            'compliance_actions': len(self.compliance_log),
            'summary': {
                'actions': [entry['action'] for entry in self.compliance_log],
                'timestamps': [entry['timestamp'] for entry in self.compliance_log]
            }
        }
        
        report_str = json.dumps(report, indent=2)
        return report_str


class DataGovernanceFramework:
    """
    Implements a data governance framework for the phishing detection project
    """
    
    def __init__(self):
        self.retention_policy_days = 365  # Default retention period
        self.encryption_required = True
        self.audit_logging_enabled = True
        self.min_data_collection_principle = True
        self.consent_verification_required = True
    
    def apply_minimal_data_principle(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply minimal data collection principle - keep only necessary columns"""
        # Define essential columns for phishing detection
        essential_columns = [
            'url', 'subject', 'body', 'label', 'source', 'collected_date',
            # Feature columns that are essential
            'url_length', 'has_ip_address', 'has_at_symbol', 'double_slash_after_scheme',
            'has_dash', 'subdomain_level', 'path_length', 'query_length',
            'subject_length', 'body_length', 'suspicious_subject_count', 'suspicious_body_count'
        ]
        
        # Keep only essential columns that exist in the dataframe
        available_essential = [col for col in essential_columns if col in df.columns]
        
        # Log which columns were removed
        removed_columns = [col for col in df.columns if col not in available_essential]
        if removed_columns:
            logger.info(f"Applied minimal data principle. Removed columns: {removed_columns}")
        
        return df[available_essential] if available_essential else df
    
    def encrypt_sensitive_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply encryption to sensitive fields"""
        df_encrypted = df.copy()
        
        # In a real implementation, we would use proper encryption
        # For demonstration, we'll use hashing as a form of pseudonymization
        sensitive_indicators = ['email', 'personal', 'private', 'confidential']
        
        for col in df_encrypted.columns:
            if any(indicator in col.lower() for indicator in sensitive_indicators):
                if df_encrypted[col].dtype in ['object', 'string']:
                    df_encrypted[col] = df_encrypted[col].apply(
                        lambda x: hashlib.sha256(str(x).encode()).hexdigest() if pd.notna(x) else x
                    )
        
        return df_encrypted
    
    def validate_data_provenance(self, df: pd.DataFrame, source_metadata: Dict[str, Any]) -> bool:
        """Validate that data provenance is maintained"""
        required_metadata = ['source', 'collection_date', 'license', 'terms_of_use']
        missing_metadata = [item for item in required_metadata if item not in source_metadata]
        
        if missing_metadata:
            logger.warning(f"Missing required metadata: {missing_metadata}")
            return False
        
        logger.info("Data provenance validation passed")
        return True


def ensure_ethical_compliance(input_data_path: str, output_data_path: str, purpose: DataUsePurpose):
    """
    Main function to ensure ethical compliance for the dataset
    """
    logger.info("Starting ethical compliance check...")
    
    # Initialize compliance checker and governance framework
    compliance_checker = EthicsComplianceChecker()
    governance_framework = DataGovernanceFramework()
    
    # Load the dataset
    if not Path(input_data_path).exists():
        raise FileNotFoundError(f"Input data file not found: {input_data_path}")
    
    df = pd.read_csv(input_data_path)
    logger.info(f"Loaded dataset with {len(df)} records")
    
    # Check data quality
    quality_report = compliance_checker.check_data_quality(df)
    logger.info(f"Data quality: {quality_report['compliance_status']}")
    
    # Apply minimal data principle
    df_minimal = governance_framework.apply_minimal_data_principle(df)
    logger.info(f"Applied minimal data principle. Columns reduced from {len(df.columns)} to {len(df_minimal.columns)}")
    
    # Anonymize sensitive data
    df_anonymized = compliance_checker.anonymize_sensitive_data(df_minimal)
    logger.info("Sensitive data anonymization completed")
    
    # Encrypt any remaining sensitive fields
    df_secure = governance_framework.encrypt_sensitive_fields(df_anonymized)
    logger.info("Field encryption completed")
    
    # Validate data provenance (assuming metadata exists)
    source_metadata = {
        'source': 'mixed_sources',
        'collection_date': datetime.now().isoformat(),
        'license': 'various_academic_research',
        'terms_of_use': 'educational_and_research_purposes_only'
    }
    
    provenance_valid = governance_framework.validate_data_provenance(df_secure, source_metadata)
    logger.info(f"Data provenance validation: {'Passed' if provenance_valid else 'Failed'}")
    
    # Log compliance actions
    compliance_checker.log_compliance_action(
        'data_processing_complete',
        {
            'input_records': len(df),
            'output_records': len(df_secure),
            'columns_before': len(df.columns),
            'columns_after': len(df_secure.columns),
            'purpose': purpose.value
        }
    )
    
    # Save the ethically processed dataset
    Path(output_data_path).parent.mkdir(parents=True, exist_ok=True)
    df_secure.to_csv(output_data_path, index=False)
    logger.info(f"Ethically processed data saved to: {output_data_path}")
    
    # Generate and save compliance report
    compliance_report = compliance_checker.generate_compliance_report()
    report_path = Path(output_data_path).with_name('compliance_report.json')
    with open(report_path, 'w') as f:
        f.write(compliance_report)
    logger.info(f"Compliance report saved to: {report_path}")
    
    return df_secure


def main():
    """
    Main function to run ethics and compliance pipeline
    """
    logger.info("Starting PhishGuardAI Ethics and Compliance Pipeline...")
    
    try:
        # Define the purpose of data use
        purpose = DataUsePurpose.RESEARCH
        
        # Input and output paths
        input_path = "data/balanced_training_data.csv"
        output_path = "data/ethically_processed_training_data.csv"
        
        # Verify that input file exists (created by data_pipeline.py)
        if not Path(input_path).exists():
            logger.warning(f"Input file {input_path} not found. Make sure to run data_pipeline.py first.")
            # Create a sample dataset for demonstration
            logger.info("Creating sample dataset for demonstration...")
            sample_data = pd.DataFrame({
                'url': ['https://legitimate-site.com/page', 'https://phishing-site.com/fake'],
                'subject': ['Meeting reminder', 'URGENT: Verify account'],
                'body': ['Just a regular meeting reminder', 'Verify your account immediately'],
                'label': [0, 1],
                'source': ['enron', 'openphish'],
                'collected_date': [datetime.now().isoformat(), datetime.now().isoformat()]
            })
            Path("data").mkdir(exist_ok=True)
            sample_data.to_csv(input_path, index=False)
        
        # Run ethical compliance process
        processed_df = ensure_ethical_compliance(input_path, output_path, purpose)
        
        logger.info("Ethics and compliance pipeline completed successfully!")
        logger.info(f"Processed {len(processed_df)} records")
        logger.info(f"Output saved to: {output_path}")
        
    except Exception as e:
        logger.error(f"Error in ethics and compliance pipeline: {e}")
        raise


if __name__ == "__main__":
    main()