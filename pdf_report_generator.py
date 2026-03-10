"""
Cybersecurity Analyst - PDF Report Generator

Backend logic to generate downloadable PDF reports containing:
- Scan result
- Threat score
- Indicators
- ML confidence
- Timestamp
"""

from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Any
import os
import json
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfgen import canvas
import tempfile
import base64

@dataclass
class ScanResult:
    """Data class for scan results"""
    id: int
    scan_type: str  # 'email' or 'url'
    content: str
    is_phishing: bool
    confidence: float
    timestamp: datetime
    details: Dict[str, Any]

@dataclass
class ThreatIndicators:
    """Data class for threat indicators"""
    suspicious_words: List[str]
    suspicious_links: List[str]
    domain_age: int  # in days
    domain_reputation: str
    ssl_valid: bool
    threat_categories: List[str]

@dataclass
class MLModelInfo:
    """Data class for ML model information"""
    model_name: str
    confidence: float
    features_used: List[str]
    prediction_reasoning: str

class PDFReportGenerator:
    """PDF Report Generator for cybersecurity scan results"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,  # Center alignment
            textColor=colors.HexColor("#1e40af")
        )
        self.subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            alignment=1,  # Center alignment
            textColor=colors.HexColor("#374151")
        )
        self.section_style = ParagraphStyle(
            'SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.HexColor("#1e40af")
        )
        self.normal_style = self.styles['Normal']
    
    def generate_pdf_report(self, scan_result: ScanResult, threat_indicators: ThreatIndicators, ml_info: MLModelInfo) -> BytesIO:
        """Generate a PDF report for the scan result"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=50, bottomMargin=50, leftMargin=50, rightMargin=50)
        
        # Create story for the PDF
        story = []
        
        # Title
        title = Paragraph("PhishGuardAI Security Scan Report", self.title_style)
        story.append(title)
        
        # Subtitle
        subtitle = Paragraph(f"Scan ID: {scan_result.id} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", self.subtitle_style)
        story.append(subtitle)
        
        story.append(Spacer(1, 20))
        
        # Summary Section
        story.append(Paragraph("Scan Summary", self.section_style))
        
        summary_data = [
            ["Scan Type", scan_result.scan_type.upper()],
            ["Content", scan_result.content[:100] + "..." if len(scan_result.content) > 100 else scan_result.content],
            ["Result", "PHISHING DETECTED" if scan_result.is_phishing else "SAFE"],
            ["Threat Score", f"{(scan_result.confidence * 100):.2f}%"],
            ["Timestamp", scan_result.timestamp.strftime('%Y-%m-%d %H:%M:%S')],
            ["ML Confidence", f"{(ml_info.confidence * 100):.2f}%"]
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 4*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#e0e7ff")),  # Header background
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(summary_table)
        
        story.append(Spacer(1, 20))
        
        # Threat Indicators Section
        story.append(Paragraph("Threat Indicators", self.section_style))
        
        indicators_data = [
            ["Indicator Type", "Details", "Severity"],
            ["Suspicious Words", ", ".join(threat_indicators.suspicious_words) if threat_indicators.suspicious_words else "None", "Medium"],
            ["Suspicious Links", f"{len(threat_indicators.suspicious_links)} found" if threat_indicators.suspicious_links else "None", "High"],
            ["Domain Age", f"{threat_indicators.domain_age} days" if threat_indicators.domain_age > 0 else "New domain", "High" if threat_indicators.domain_age < 30 else "Low"],
            ["Domain Reputation", threat_indicators.domain_reputation, "High" if threat_indicators.domain_reputation == "Poor" else "Medium"],
            ["SSL Valid", "Yes" if threat_indicators.ssl_valid else "No", "High" if not threat_indicators.ssl_valid else "Low"],
            ["Threat Categories", ", ".join(threat_indicators.threat_categories) if threat_indicators.threat_categories else "None", "High"]
        ]
        
        indicators_table = Table(indicators_data, colWidths=[1.5*inch, 3.5*inch, 1.2*inch])
        indicators_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#e0e7ff")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
        ]))
        story.append(indicators_table)
        
        story.append(Spacer(1, 20))
        
        # ML Model Information Section
        story.append(Paragraph("Machine Learning Analysis", self.section_style))
        
        ml_data = [
            ["Model Used", ml_info.model_name],
            ["ML Confidence", f"{(ml_info.confidence * 100):.2f}%"],
            ["Features Analyzed", ", ".join(ml_info.features_used)],
            ["Prediction Reasoning", ml_info.prediction_reasoning]
        ]
        
        ml_table = Table(ml_data, colWidths=[2*inch, 4*inch])
        ml_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#e0e7ff")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(ml_table)
        
        story.append(Spacer(1, 20))
        
        # Conclusion Section
        story.append(Paragraph("Conclusion", self.section_style))
        
        conclusion_text = f"This {'email' if scan_result.scan_type == 'email' else 'URL'} was determined to be "
        if scan_result.is_phishing:
            conclusion_text += f"<b>DANGEROUS</b> with a threat score of {(scan_result.confidence * 100):.2f}% and ML confidence of {(ml_info.confidence * 100):.2f}%."
        else:
            conclusion_text += f"<b>SAFE</b> with a threat score of {(scan_result.confidence * 100):.2f}% and ML confidence of {(ml_info.confidence * 100):.2f}%."
        
        conclusion_text += f"<br/><br/>The analysis was performed on {scan_result.timestamp.strftime('%Y-%m-%d %H:%M:%S')} using advanced machine learning algorithms and threat intelligence feeds."
        
        conclusion_para = Paragraph(conclusion_text, self.normal_style)
        story.append(conclusion_para)
        
        story.append(Spacer(1, 20))
        
        # Footer
        footer_text = f"Generated by PhishGuardAI Security Platform | Scan ID: {scan_result.id} | Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        footer_para = Paragraph(footer_text, self.normal_style)
        story.append(footer_para)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def save_pdf_report(self, scan_result: ScanResult, threat_indicators: ThreatIndicators, ml_info: MLModelInfo, filename: str = None) -> str:
        """Save the PDF report to a file"""
        if not filename:
            filename = f"phishguardai_scan_report_{scan_result.id}_{scan_result.timestamp.strftime('%Y%m%d_%H%M%S')}.pdf"
        
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join(os.getcwd(), "reports")
        os.makedirs(reports_dir, exist_ok=True)
        
        filepath = os.path.join(reports_dir, filename)
        
        with open(filepath, "wb") as f:
            pdf_buffer = self.generate_pdf_report(scan_result, threat_indicators, ml_info)
            f.write(pdf_buffer.getvalue())
        
        return filepath

# Example usage
def generate_sample_report():
    """Generate a sample PDF report for demonstration"""
    generator = PDFReportGenerator()
    
    # Create sample data
    scan_result = ScanResult(
        id=12345,
        scan_type="url",
        content="https://paypal-security-update.com/login",
        is_phishing=True,
        confidence=0.87,
        timestamp=datetime.now(),
        details={}
    )
    
    threat_indicators = ThreatIndicators(
        suspicious_words=["urgent", "verify", "account", "suspended"],
        suspicious_links=["http://suspicious-tracking.com/analytics"],
        domain_age=12,
        domain_reputation="Poor",
        ssl_valid=False,
        threat_categories=["Phishing", "Social Engineering"]
    )
    
    ml_info = MLModelInfo(
        model_name="Random Forest Classifier",
        confidence=0.89,
        features_used=["URL Length", "Special Characters", "Domain Age", "HTTPS Presence", "Subdomain Count"],
        prediction_reasoning="High number of special characters, recent domain registration, and lack of SSL certificate indicate potential phishing attempt"
    )
    
    # Generate and save report
    filepath = generator.save_pdf_report(scan_result, threat_indicators, ml_info)
    print(f"PDF report saved to: {filepath}")
    
    # Return buffer for download
    return generator.generate_pdf_report(scan_result, threat_indicators, ml_info)

if __name__ == "__main__":
    # Generate a sample report
    pdf_buffer = generate_sample_report()
    print("Sample PDF report generated successfully!")