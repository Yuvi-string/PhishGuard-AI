"""
PDF Report API Endpoints for PhishGuardAI

Backend API endpoints for generating downloadable PDF reports
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List, Dict, Any
import io
import json
from pydantic import BaseModel
from pdf_report_generator import PDFReportGenerator, ScanResult, ThreatIndicators, MLModelInfo

app = FastAPI(
    title="PhishGuardAI - PDF Report API",
    description="API endpoints for generating downloadable PDF reports",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScanResultRequest(BaseModel):
    """Request model for scan result data"""
    id: int
    scan_type: str  # 'email' or 'url'
    content: str
    is_phishing: bool
    confidence: float
    timestamp: str
    details: Dict[str, Any]

class ThreatIndicatorsRequest(BaseModel):
    """Request model for threat indicators data"""
    suspicious_words: List[str]
    suspicious_links: List[str]
    domain_age: int  # in days
    domain_reputation: str
    ssl_valid: bool
    threat_categories: List[str]

class MLModelInfoRequest(BaseModel):
    """Request model for ML model information"""
    model_name: str
    confidence: float
    features_used: List[str]
    prediction_reasoning: str

class PDFReportRequest(BaseModel):
    """Request model for PDF report generation"""
    scan_result: ScanResultRequest
    threat_indicators: ThreatIndicatorsRequest
    ml_info: MLModelInfoRequest

@app.post("/generate-pdf-report")
async def generate_pdf_report(request: PDFReportRequest):
    """Generate a PDF report for scan results"""
    try:
        # Convert Pydantic models to dataclasses
        scan_result = ScanResult(
            id=request.scan_result.id,
            scan_type=request.scan_result.scan_type,
            content=request.scan_result.content,
            is_phishing=request.scan_result.is_phishing,
            confidence=request.scan_result.confidence,
            timestamp=datetime.fromisoformat(request.scan_result.timestamp.replace('Z', '+00:00')),
            details=request.scan_result.details
        )
        
        threat_indicators = ThreatIndicators(
            suspicious_words=request.threat_indicators.suspicious_words,
            suspicious_links=request.threat_indicators.suspicious_links,
            domain_age=request.threat_indicators.domain_age,
            domain_reputation=request.threat_indicators.domain_reputation,
            ssl_valid=request.threat_indicators.ssl_valid,
            threat_categories=request.threat_indicators.threat_categories
        )
        
        ml_info = MLModelInfo(
            model_name=request.ml_info.model_name,
            confidence=request.ml_info.confidence,
            features_used=request.ml_info.features_used,
            prediction_reasoning=request.ml_info.prediction_reasoning
        )
        
        # Generate PDF
        generator = PDFReportGenerator()
        pdf_buffer = generator.generate_pdf_report(scan_result, threat_indicators, ml_info)
        
        # Create streaming response
        pdf_buffer.seek(0)
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=phishguardai_scan_report_{scan_result.id}_{scan_result.timestamp.strftime('%Y%m%d_%H%M%S')}.pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating PDF report: {str(e)}")

@app.post("/save-pdf-report")
async def save_pdf_report(request: PDFReportRequest):
    """Save a PDF report to the server and return the file path"""
    try:
        # Convert Pydantic models to dataclasses
        scan_result = ScanResult(
            id=request.scan_result.id,
            scan_type=request.scan_result.scan_type,
            content=request.scan_result.content,
            is_phishing=request.scan_result.is_phishing,
            confidence=request.scan_result.confidence,
            timestamp=datetime.fromisoformat(request.scan_result.timestamp.replace('Z', '+00:00')),
            details=request.scan_result.details
        )
        
        threat_indicators = ThreatIndicators(
            suspicious_words=request.threat_indicators.suspicious_words,
            suspicious_links=request.threat_indicators.suspicious_links,
            domain_age=request.threat_indicators.domain_age,
            domain_reputation=request.threat_indicators.domain_reputation,
            ssl_valid=request.threat_indicators.ssl_valid,
            threat_categories=request.threat_indicators.threat_categories
        )
        
        ml_info = MLModelInfo(
            model_name=request.ml_info.model_name,
            confidence=request.ml_info.confidence,
            features_used=request.ml_info.features_used,
            prediction_reasoning=request.ml_info.prediction_reasoning
        )
        
        # Generate and save PDF
        generator = PDFReportGenerator()
        filepath = generator.save_pdf_report(scan_result, threat_indicators, ml_info)
        
        return {
            "status": "success",
            "message": "PDF report saved successfully",
            "filepath": filepath
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving PDF report: {str(e)}")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "PDF Report API is running"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "service": "PDF Report Generator",
        "timestamp": datetime.utcnow().isoformat()
    }

# Example endpoint to demonstrate PDF generation with sample data
@app.get("/sample-report")
async def sample_report():
    """Generate a sample PDF report"""
    try:
        # Sample data
        scan_result = ScanResult(
            id=99999,
            scan_type="email",
            content="suspicious-promotion@fake-bank.com",
            is_phishing=True,
            confidence=0.92,
            timestamp=datetime.now(),
            details={}
        )
        
        threat_indicators = ThreatIndicators(
            suspicious_words=["urgent", "verify", "account", "immediately"],
            suspicious_links=["http://fake-bank-login.com"],
            domain_age=5,
            domain_reputation="Poor",
            ssl_valid=False,
            threat_categories=["Phishing", "Brand Impersonation"]
        )
        
        ml_info = MLModelInfo(
            model_name="Logistic Regression Classifier",
            confidence=0.94,
            features_used=["Sender Domain", "Email Structure", "Keywords", "URL Patterns"],
            prediction_reasoning="Multiple suspicious keywords, newly registered domain, and impersonation of financial institution"
        )
        
        # Generate PDF
        generator = PDFReportGenerator()
        pdf_buffer = generator.generate_pdf_report(scan_result, threat_indicators, ml_info)
        
        # Create streaming response
        pdf_buffer.seek(0)
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=sample_phishguardai_report_{scan_result.id}_{scan_result.timestamp.strftime('%Y%m%d_%H%M%S')}.pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating sample PDF report: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)