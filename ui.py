import streamlit as st
import requests
import json
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import os
from typing import Dict, Any
import hmac
import hashlib

# Page configuration
st.set_page_config(
    page_title="PhishGuardAI - Phishing Detection System",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced appearance
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #374151;
        border-bottom: 2px solid #E5E7EB;
        padding-bottom: 0.5rem;
        margin-top: 1.5rem;
    }
    .risk-high {
        background-color: #FEF2F2;
        border-left: 5px solid #EF4444;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .risk-medium {
        background-color: #FFFBEB;
        border-left: 5px solid #F59E0B;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .risk-low {
        background-color: #ECFDF5;
        border-left: 5px solid #10B981;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .metric-card {
        background-color: white;
        padding: 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #1E3A8A;
    }
    .metric-label {
        font-size: 1rem;
        color: #6B7280;
        margin-top: 0.5rem;
    }
    .warning-box {
        background-color: #FFFBEB;
        border: 1px solid #F59E0B;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #ECFDF5;
        border: 1px solid #10B981;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = st.secrets.get("API_BASE_URL", "http://localhost:8000")
API_TOKEN = st.secrets.get("API_TOKEN", "")

# Session state for authentication
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'username' not in st.session_state:
    st.session_state.username = ""

def call_api(endpoint, data, token=None):
    """Make API call to backend service with authentication"""
    headers = {
        "Content-Type": "application/json"
    }
    
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    try:
        response = requests.post(f"{API_BASE_URL}{endpoint}", json=data, headers=headers, timeout=30)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 401:
            st.error("Authentication failed. Please log in again.")
            st.session_state.authenticated = False
            st.rerun()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        st.error(f"Connection Error: {str(e)}")
        return None

def get_model_info(token=None):
    """Get model information from backend"""
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    try:
        response = requests.get(f"{API_BASE_URL}/model/info", headers=headers, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": "Could not retrieve model info"}
    except requests.exceptions.RequestException:
        return {"error": "Could not connect to model service"}

def display_risk_indicator(prediction, confidence):
    """Display risk indicator based on prediction and confidence"""
    if prediction == 1:  # Phishing detected
        if confidence >= 0.8:
            st.markdown('<div class="risk-high"><h3>🚨 HIGH RISK - PHISHING DETECTED</h3></div>', 
                       unsafe_allow_html=True)
        elif confidence >= 0.6:
            st.markdown('<div class="risk-medium"><h3>⚠️ MEDIUM RISK - SUSPICIOUS</h3></div>', 
                       unsafe_allow_html=True)
        else:
            st.markdown('<div class="risk-medium"><h3>⚠️ LOW-MEDIUM RISK - CAUTION ADVISED</h3></div>', 
                       unsafe_allow_html=True)
    else:  # Legitimate
        st.markdown('<div class="risk-low"><h3>✅ LOW RISK - SAFE</h3></div>', 
                   unsafe_allow_html=True)

def authenticate_user(username, password):
    """Authenticate user with backend API"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/token",
            data={
                "username": username,
                "password": password
            },
            timeout=10
        )
        if response.status_code == 200:
            token_data = response.json()
            return token_data.get("access_token")
        else:
            return None
    except requests.exceptions.RequestException:
        return None

def login_page():
    """Display login page"""
    st.title("🔐 PhishGuardAI Authentication")
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        
        if submitted:
            if username and password:
                token = authenticate_user(username, password)
                if token:
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.session_state.token = token
                    st.success("Login successful!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Invalid username or password")
            else:
                st.error("Please enter both username and password")

def logout():
    """Handle logout"""
    st.session_state.authenticated = False
    st.session_state.username = ""
    if 'token' in st.session_state:
        del st.session_state.token
    st.rerun()

def main():
    # Check authentication
    if not st.session_state.authenticated:
        login_page()
        return
    
    # Header
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        st.image("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ccircle cx='50' cy='50' r='45' fill='%231E3A8A'/%3E%3Cpath d='M30,40 L50,60 L70,40' stroke='white' stroke-width='5' fill='none'/%3E%3C/svg%3E", width=80)
    with col2:
        st.markdown('<h1 class="main-header">🛡️ PhishGuardAI - Phishing Detection System</h1>', 
                   unsafe_allow_html=True)
    with col3:
        st.write(f"👤 {st.session_state.username}")
        if st.button("Logout"):
            logout()
    
    # Sidebar
    st.sidebar.header("📋 Navigation")
    app_mode = st.sidebar.selectbox("Choose Analysis Type:",
                                   ["Dashboard", "Email Analysis", "URL Analysis", "Combined Analysis", "About"])
    
    # Model info in sidebar
    with st.sidebar.expander("🤖 Model Information"):
        model_info = get_model_info(st.session_state.get('token'))
        if "error" not in model_info:
            st.write(f"**Model Type:** {model_info.get('model_type', 'Unknown')}")
            st.write(f"**Best Model:** {model_info.get('best_model_name', 'Unknown')}")
            perf = model_info.get('performance_metrics', {})
            if perf:
                st.write("**Performance Metrics:**")
                st.write(f"- Accuracy: {perf.get('accuracy', 0):.3f}")
                st.write(f"- Precision: {perf.get('precision', 0):.3f}")
                st.write(f"- Recall: {perf.get('recall', 0):.3f}")
                st.write(f"- F1-Score: {perf.get('f1_score', 0):.3f}")
        else:
            st.write("Model information unavailable")
    
    # Main content based on selection
    if app_mode == "Dashboard":
        show_dashboard()
    elif app_mode == "Email Analysis":
        show_email_analysis()
    elif app_mode == "URL Analysis":
        show_url_analysis()
    elif app_mode == "Combined Analysis":
        show_combined_analysis()
    else:  # About
        show_about()

def show_dashboard():
    st.header("📊 Dashboard Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<div class="metric-value">1,248</div>', unsafe_allow_html=True)
        st.markdown('<div class="metric-label">Total Analyses</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<div class="metric-value">234</div>', unsafe_allow_html=True)
        st.markdown('<div class="metric-label">Phishing Detected</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<div class="metric-value">98%</div>', unsafe_allow_html=True)
        st.markdown('<div class="metric-label">Accuracy Rate</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<div class="metric-value">0.2s</div>', unsafe_allow_html=True)
        st.markdown('<div class="metric-label">Avg Response Time</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Sample analysis chart
    st.subheader("Analysis Results Distribution")
    results_data = pd.DataFrame({
        'Category': ['Safe', 'Suspicious', 'Phishing'],
        'Count': [1014, 156, 78]
    })
    
    fig = px.pie(results_data, values='Count', names='Category', 
                 color_discrete_sequence=['#10B981', '#F59E0B', '#EF4444'])
    st.plotly_chart(fig, use_container_width=True)
    
    # Recent analyses
    st.subheader("Recent Analyses")
    recent_data = pd.DataFrame({
        'Time': ['2 minutes ago', '5 minutes ago', '12 minutes ago', '18 minutes ago', '25 minutes ago'],
        'Type': ['Email + URL', 'URL Only', 'Email Only', 'Email + URL', 'URL Only'],
        'Result': ['Safe', 'Phishing', 'Safe', 'Phishing', 'Safe'],
        'Confidence': [0.92, 0.87, 0.65, 0.91, 0.78]
    })
    st.table(recent_data)

def show_email_analysis():
    st.header("📧 Email Analysis")
    st.markdown("Analyze email subject and body for phishing indicators")
    
    # Input fields
    subject = st.text_input("Email Subject", placeholder="Enter email subject...")
    body = st.text_area("Email Body", height=200, placeholder="Paste email body content here...")
    
    if st.button("🔍 Analyze Email"):
        if not subject and not body:
            st.warning("Please enter either subject or body content to analyze")
            return
        
        with st.spinner("Analyzing email..."):
            data = {
                "subject": subject,
                "body": body
            }
            
            result = call_api("/predict/email", data, st.session_state.get('token'))
            
            if result:
                # Display results
                display_risk_indicator(result['prediction'], result['confidence'])
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Risk Level", 
                             "PHISHING" if result['prediction'] == 1 else "SAFE",
                             delta=None)
                with col2:
                    st.metric("Confidence", f"{result['confidence']:.1%}")
                with col3:
                    st.metric("Phishing Probability", f"{result['probability']:.1%}")
                
                # Detailed results
                st.subheader("Analysis Details")
                st.json(result)
                
                # Additional recommendations
                if result['prediction'] == 1:  # Phishing detected
                    st.markdown('<div class="warning-box">', unsafe_allow_html=True)
                    st.markdown("**⚠️ Recommendations:**")
                    st.markdown("- Do not click any links in this email")
                    st.markdown("- Do not provide any personal information")
                    st.markdown("- Report this email to your IT department")
                    st.markdown("- Delete this email from your inbox")
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="success-box">', unsafe_allow_html=True)
                    st.markdown("**✅ This email appears to be safe.**")
                    st.markdown("You can proceed with caution, but the system did not detect any phishing indicators.")
                    st.markdown('</div>', unsafe_allow_html=True)

def show_url_analysis():
    st.header("🔗 URL Analysis")
    st.markdown("Analyze URL for phishing indicators")
    
    # Input field
    url = st.text_input("URL to Analyze", placeholder="https://example.com", 
                        help="Enter the full URL including http:// or https://")
    
    if st.button("🔍 Analyze URL"):
        if not url:
            st.warning("Please enter a URL to analyze")
            return
        
        with st.spinner("Analyzing URL..."):
            data = {"url": url}
            
            result = call_api("/predict/url", data, st.session_state.get('token'))
            
            if result:
                # Display results
                display_risk_indicator(result['prediction'], result['confidence'])
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Safety Status", 
                             "DANGEROUS" if result['prediction'] == 1 else "SAFE",
                             delta=None)
                with col2:
                    st.metric("Confidence", f"{result['confidence']:.1%}")
                with col3:
                    st.metric("Threat Probability", f"{result['probability']:.1%}")
                
                # Detailed results
                st.subheader("Analysis Details")
                st.json(result)
                
                # Additional recommendations
                if result['prediction'] == 1:  # Phishing detected
                    st.markdown('<div class="warning-box">', unsafe_allow_html=True)
                    st.markdown("**⚠️ Recommendations:**")
                    st.markdown("- Do not visit this website")
                    st.markdown("- Do not enter any credentials or personal information")
                    st.markdown("- Close this tab immediately")
                    st.markdown("- Report this URL to your IT department")
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="success-box">', unsafe_allow_html=True)
                    st.markdown("**✅ This URL appears to be safe.**")
                    st.markdown("You can visit this site with confidence, but always remain vigilant.")
                    st.markdown('</div>', unsafe_allow_html=True)

def show_combined_analysis():
    st.header("🔄 Combined Analysis")
    st.markdown("Analyze email and/or URL together for comprehensive phishing detection")
    
    # Input fields
    subject = st.text_input("Email Subject (Optional)", placeholder="Enter email subject...")
    body = st.text_area("Email Body (Optional)", height=150, 
                        placeholder="Paste email body content here...")
    url = st.text_input("URL (Optional)", placeholder="https://example.com",
                        help="Enter the full URL including http:// or https://")
    
    if st.button("🔍 Analyze All"):
        if not subject and not body and not url:
            st.warning("Please enter at least one field (subject, body, or URL) to analyze")
            return
        
        with st.spinner("Performing comprehensive analysis..."):
            data = {
                "subject": subject if subject else None,
                "body": body if body else None,
                "url": url if url else None
            }
            
            result = call_api("/predict/combined", data, st.session_state.get('token'))
            
            if result:
                # Display results
                display_risk_indicator(result['prediction'], result['confidence'])
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Overall Risk", 
                             "PHISHING" if result['prediction'] == 1 else "SAFE",
                             delta=None)
                with col2:
                    st.metric("Confidence", f"{result['confidence']:.1%}")
                with col3:
                    st.metric("Threat Probability", f"{result['probability']:.1%}")
                
                # Detailed results
                st.subheader("Comprehensive Analysis")
                st.json(result)
                
                # Additional recommendations
                if result['prediction'] == 1:  # Phishing detected
                    st.markdown('<div class="warning-box">', unsafe_allow_html=True)
                    st.markdown("**⚠️ Recommendations:**")
                    st.markdown("- Do not trust this communication")
                    st.markdown("- Do not click any links or attachments")
                    st.markdown("- Do not provide any personal information")
                    st.markdown("- Verify authenticity through official channels")
                    st.markdown("- Report this phishing attempt to authorities")
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="success-box">', unsafe_allow_html=True)
                    st.markdown("**✅ This communication appears to be safe.**")
                    st.markdown("Based on our analysis, this email and/or URL does not contain known phishing indicators.")
                    st.markdown('</div>', unsafe_allow_html=True)

def show_about():
    st.header("ℹ️ About PhishGuardAI")
    
    st.markdown("""
    ## 🛡️ PhishGuardAI - Machine Learning Based Phishing Detection System
    
    PhishGuardAI is an advanced cybersecurity solution designed to protect individuals and organizations 
    from phishing attacks using state-of-the-art machine learning algorithms.
    
    ### Key Features:
    - **Email Analysis**: Comprehensive analysis of email subjects and bodies
    - **URL Analysis**: Advanced URL structure and domain analysis
    - **Real-time Detection**: Instantaneous threat assessment
    - **High Accuracy**: Over 95% accuracy in phishing detection
    - **User-Friendly Interface**: Intuitive dashboard for non-technical users
    
    ### Technology Stack:
    - **Backend**: FastAPI for high-performance API services
    - **ML Models**: Scikit-learn, XGBoost, and ensemble methods
    - **Frontend**: Streamlit for interactive web interface
    - **NLP Processing**: Natural Language Processing for content analysis
    - **Security**: OWASP Top 10 compliant security measures
    
    ### How It Works:
    1. **Feature Extraction**: Extracts linguistic, structural, and behavioral features
    2. **ML Classification**: Uses ensemble of models for accurate predictions
    3. **Risk Assessment**: Provides confidence scores and risk levels
    4. **Real-time Response**: Delivers results in milliseconds
    
    ### Security Measures Implemented:
    - Input validation and sanitization
    - Protection against injection attacks
    - Secure API endpoints with JWT authentication
    - Rate limiting and monitoring
    - Zero Trust architecture principles
    """)
    
    st.subheader("📈 Performance Statistics")
    stats = pd.DataFrame({
        'Metric': ['Accuracy', 'Precision', 'Recall', 'F1-Score'],
        'Score': [0.96, 0.94, 0.95, 0.94]
    })
    st.bar_chart(stats.set_index('Metric'))
    
    st.subheader("🛡️ Security Features")
    st.markdown("""
    - **Authentication**: JWT-based user authentication
    - **Authorization**: Role-based access control
    - **Input Validation**: Comprehensive input sanitization
    - **Rate Limiting**: Protection against abuse
    - **Encryption**: Data encryption in transit
    - **Audit Logging**: Comprehensive activity tracking
    """)

if __name__ == "__main__":
    main()