# PhishGuardAI PDF Report Generation System

## Overview
A comprehensive system for generating downloadable PDF reports containing scan results, threat scores, indicators, ML confidence, and timestamps. The system includes both backend API endpoints and frontend components for seamless integration.

## Features

### ✅ Backend PDF Generation
- Professional PDF reports with security scan details
- Scan result information with threat score
- Detailed threat indicators analysis
- ML model confidence and prediction reasoning
- Timestamp and metadata inclusion
- Downloadable and savable reports

### ✅ API Endpoints
- `/generate-pdf-report` - Generate and download PDF report
- `/save-pdf-report` - Save report to server and return file path
- `/sample-report` - Generate a sample report for testing
- `/health` - Health check endpoint

### ✅ Frontend Integration
- Download report page with detailed scan information
- Responsive design for all device sizes
- Download and save functionality
- Error handling and loading states

## Backend Components

### PDF Report Generator (`pdf_report_generator.py`)
- `PDFReportGenerator` class for creating professional PDFs
- `ScanResult`, `ThreatIndicators`, and `MLModelInfo` data classes
- Generate PDF with comprehensive security scan details
- Save reports to server with proper naming convention

### API Endpoints (`pdf_api_endpoints.py`)
- FastAPI endpoints for PDF generation
- Request validation with Pydantic models
- Streaming responses for PDF downloads
- Error handling and status reporting

## Frontend Components

### Download Report Page (`frontend_dashboard/app/download-report.js`)
- Detailed scan information display
- Download and save functionality
- Loading states and error handling
- Responsive design for all devices

## Report Contents

Each PDF report includes:

### Summary Section
- Scan type (email or URL)
- Content analyzed
- Result (phishing or safe)
- Threat score percentage
- Timestamp of scan
- ML model confidence

### Threat Indicators Section
- Suspicious words detected
- Suspicious links identified
- Domain age information
- Domain reputation status
- SSL validity
- Threat categories

### ML Analysis Section
- Model used for analysis
- ML confidence percentage
- Features analyzed
- Prediction reasoning

### Conclusion Section
- Final determination of threat level
- Explanation of findings
- Timestamp of analysis

## Usage

### Backend Usage
```python
from pdf_report_generator import PDFReportGenerator, ScanResult, ThreatIndicators, MLModelInfo

generator = PDFReportGenerator()

# Create sample data
scan_result = ScanResult(
    id=12345,
    scan_type="url",
    content="https://suspicious-site.com",
    is_phishing=True,
    confidence=0.87,
    timestamp=datetime.now(),
    details={}
)

threat_indicators = ThreatIndicators(
    suspicious_words=["urgent", "verify", "account"],
    suspicious_links=["http://fake-tracking.com"],
    domain_age=12,
    domain_reputation="Poor",
    ssl_valid=False,
    threat_categories=["Phishing"]
)

ml_info = MLModelInfo(
    model_name="Random Forest Classifier",
    confidence=0.89,
    features_used=["URL Length", "Special Characters", "Domain Age"],
    prediction_reasoning="High risk indicators detected"
)

# Generate PDF
pdf_buffer = generator.generate_pdf_report(scan_result, threat_indicators, ml_info)

# Or save to file
filepath = generator.save_pdf_report(scan_result, threat_indicators, ml_info)
```

### Frontend Usage
The download report page can be accessed via:
```
/download-report?id={scan_id}
```

This will display the scan details and provide options to download or save the report.

## API Integration

### Generate PDF Report
```javascript
const response = await fetch('/api/generate-pdf-report', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify(reportData),
});

const blob = await response.blob();
const url = window.URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'phishguardai_scan_report.pdf';
a.click();
window.URL.revokeObjectURL(url);
```

### Save PDF Report
```javascript
const response = await fetch('/api/save-pdf-report', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify(reportData),
});

const result = await response.json();
console.log(result.filepath); // Path to saved report
```

## Dependencies

- reportlab==4.4.9
- fastapi==0.104.1
- uvicorn==0.24.0
- pydantic==2.5.0
- python-multipart==0.0.6

## Security Features

- Input validation for all report parameters
- Proper escaping of content in PDFs
- Secure file handling
- Protection against path traversal attacks
- Sanitized user-generated content

## File Structure

```
reports/
├── phishguardai_scan_report_{id}_{timestamp}.pdf
```

Reports are saved in the `reports/` directory with a standardized naming convention that includes the scan ID and timestamp.

## Testing

To test the PDF generation functionality:

```bash
python -c "from pdf_report_generator import generate_sample_report; generate_sample_report(); print('PDF report generated successfully!')"
```

This will create a sample report in the reports directory.

## Integration with PhishGuardAI

The PDF report system integrates seamlessly with the existing PhishGuardAI platform:

1. After performing a scan, the results can be sent to the PDF generation system
2. The frontend provides a link to download the report
3. Reports are stored securely on the server
4. All security information is preserved in the PDF format

## Performance Considerations

- PDF generation happens asynchronously
- Reports are streamed to prevent memory issues
- File size is optimized for quick downloads
- Caching mechanisms can be implemented for frequently accessed reports

## Customization

The report template can be customized by modifying the `PDFReportGenerator` class in `pdf_report_generator.py`. Styles, colors, and content can be adjusted to match branding requirements.