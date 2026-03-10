"""
Master Pipeline for PhishGuardAI - Complete Data Pipeline Orchestration

This script orchestrates the entire data pipeline for the phishing detection model,
including data collection, cleaning, feature engineering, and ethical compliance.
"""

import subprocess
import sys
import logging
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime
import argparse

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def run_script(script_path: str, description: str) -> bool:
    """
    Execute a Python script and return success status
    """
    logger.info(f"Running {description}: {script_path}")
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            check=True
        )
        
        logger.info(f"{description} completed successfully")
        if result.stdout:
            logger.debug(f"Output: {result.stdout}")
        return True
        
    except subprocess.CalledProcessError as e:
        logger.error(f"{description} failed with error: {e.stderr}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error running {description}: {str(e)}")
        return False


def validate_outputs() -> bool:
    """
    Validate that all expected outputs were created
    """
    logger.info("Validating pipeline outputs...")
    
    expected_outputs = [
        "data/balanced_training_data.csv",
        "data/X_features.npy",
        "data/y_labels.npy",
        "data/X_features_engineered.npy",
        "data/y_labels_engineered.npy",
        "data/feature_extractor.pkl",
        "data/feature_names.pkl",
        "data/ethically_processed_training_data.csv",
        "data/compliance_report.json"
    ]
    
    all_exist = True
    for output in expected_outputs:
        if not Path(output).exists():
            logger.warning(f"Expected output not found: {output}")
            all_exist = False
        else:
            logger.info(f"Found expected output: {output}")
    
    if all_exist:
        logger.info("All expected outputs were created successfully")
    else:
        logger.warning("Some expected outputs are missing")
    
    return all_exist


def load_and_summarize_data():
    """
    Load the final processed data and provide a summary
    """
    logger.info("Loading and summarizing final data...")
    
    try:
        # Try to load the final processed dataset
        if Path("data/ethically_processed_training_data.csv").exists():
            df = pd.read_csv("data/ethically_processed_training_data.csv")
            logger.info(f"Final dataset shape: {df.shape}")
            
            # Show basic info about the dataset
            if 'label' in df.columns:
                phishing_count = sum(df['label'] == 1)
                legitimate_count = sum(df['label'] == 0)
                logger.info(f"Label distribution - Phishing: {phishing_count}, Legitimate: {legitimate_count}")
            
            logger.info(f"Columns in final dataset: {list(df.columns)}")
            
        # Try to load the engineered features
        if Path("data/X_features_engineered.npy").exists():
            X = np.load("data/X_features_engineered.npy")
            logger.info(f"Engineered features shape: {X.shape}")
        
        logger.info("Data summary completed successfully")
        
    except Exception as e:
        logger.error(f"Error loading and summarizing data: {str(e)}")


def main():
    """
    Main function to orchestrate the complete data pipeline
    """
    logger.info("🚀 Starting PhishGuardAI Master Data Pipeline")
    logger.info(f"Pipeline started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Create data directory
    Path("data").mkdir(exist_ok=True)
    
    # Step 1: Run data collection and cleaning pipeline
    logger.info("Step 1: Running data collection and cleaning pipeline...")
    success1 = run_script("data_pipeline.py", "Data Collection Pipeline")
    
    if not success1:
        logger.error("Data collection pipeline failed. Stopping pipeline.")
        return False
    
    # Step 2: Run feature engineering pipeline
    logger.info("Step 2: Running feature engineering pipeline...")
    success2 = run_script("feature_engineering.py", "Feature Engineering Pipeline")
    
    if not success2:
        logger.error("Feature engineering pipeline failed. Stopping pipeline.")
        return False
    
    # Step 3: Run ethics and compliance pipeline
    logger.info("Step 3: Running ethics and compliance pipeline...")
    success3 = run_script("ethics_compliance.py", "Ethics and Compliance Pipeline")
    
    if not success3:
        logger.error("Ethics and compliance pipeline failed. Stopping pipeline.")
        return False
    
    # Step 4: Validate all outputs
    logger.info("Step 4: Validating pipeline outputs...")
    outputs_valid = validate_outputs()
    
    if not outputs_valid:
        logger.warning("Some outputs are missing, but pipeline completed")
    
    # Step 5: Summarize the final data
    logger.info("Step 5: Summarizing final data...")
    load_and_summarize_data()
    
    # Pipeline completion
    logger.info("✅ PhishGuardAI Master Data Pipeline completed!")
    logger.info(f"Pipeline finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return True


def parse_arguments():
    """
    Parse command line arguments
    """
    parser = argparse.ArgumentParser(description='PhishGuardAI Master Data Pipeline')
    parser.add_argument(
        '--skip-validation',
        action='store_true',
        help='Skip output validation'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    return parser.parse_args()


if __name__ == "__main__":
    # Parse arguments
    args = parse_arguments()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Run the master pipeline
    success = main()
    
    if success:
        logger.info("Pipeline completed successfully!")
        sys.exit(0)
    else:
        logger.error("Pipeline completed with errors!")
        sys.exit(1)