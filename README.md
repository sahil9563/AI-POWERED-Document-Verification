# End-to-End AI System for Intelligent Document Understanding

An intelligent AI system that automatically extracts, understands, and makes decisions based on unstructured business documents including invoices, resumes, and reports.

## Features

### Core Capabilities
- **Multi-Format Document Processing**: Supports PDF, PNG, JPG, JPEG, and TIFF formats
- **Advanced OCR**: Tesseract-based optical character recognition with image preprocessing
- **Document Classification**: Automatic identification of document types (invoice, resume, report)
- **Entity Extraction**: Intelligent extraction of key fields using NLP and pattern matching
- **Decision-Making Engine**: Automated validation, ranking, and anomaly detection
- **Explainability**: Visual heatmaps highlighting regions that influenced AI decisions
- **Structured Output**: JSON format with extracted fields, confidence scores, and reasoning

### Technical Implementation

#### 1. OCR Processing (`modules/ocr_processor.py`)
- PDF rasterization using pdf2image
- Image preprocessing with denoising and adaptive thresholding
- Pytesseract for text and coordinate extraction
- Consistent coordinate system for explainability alignment

#### 2. Document Classification (`modules/classifier.py`)
- Rule-based keyword matching for high accuracy
- Confidence scoring based on term frequency
- Support for invoice, resume, report, and unknown types
- Feature extraction for document characteristics

#### 3. Entity Extraction (`modules/entity_extractor.py`)
- spaCy integration for named entity recognition
- Custom regex patterns for domain-specific fields
- Type-specific extractors:
  - **Invoices**: Invoice number, dates, amounts, vendor information
  - **Resumes**: Name, contact info, skills, experience, education
  - **Reports**: Title, sections, key entities, word count

#### 4. Reasoning Engine (`modules/reasoning_engine.py`)
- **Invoice Validation**: Amount verification, field completeness, date consistency
- **Resume Evaluation**: Skill assessment, experience scoring, candidate ranking
- **Report Assessment**: Structure analysis, content richness evaluation
- Detailed reasoning explanations for all decisions

#### 5. Explainability Visualization (`modules/explainability.py`)
- Highlight important words and regions on original documents
- Color-coded confidence indicators
- Attention heatmap overlays
- Visual proof of AI decision-making process

## Installation

### Prerequisites
- Python 3.11+
- Tesseract OCR
- Poppler (for PDF processing)

### Dependencies
All dependencies are automatically managed. Key packages include:
- streamlit
- pytesseract
- spacy (with en_core_web_sm model)
- opencv-python
- pdf2image
- pdfplumber
- scikit-learn
- plotly

## Usage

### Running the Application
The Streamlit application is configured to run automatically:
```bash
streamlit run app.py --server.port 5000
```

### Processing Documents

1. **Upload Document**: Click "Choose a document" in the sidebar
2. **Configure Options**: 
   - Enable/disable explainability visualization
   - Toggle confidence score display
3. **Process**: Click "Process Document" button
4. **Review Results**: Explore analysis across four tabs:
   - Summary: Overview and metrics
   - Extracted Data: Structured JSON fields
   - Decision Analysis: Reasoning details
   - Explainability: Visual heatmap

### Sample Documents
Test the system with provided samples in `sample_documents/`:
- `sample_invoice.txt`: Example invoice for validation testing
- `sample_resume.txt`: Example resume for candidate evaluation
- `sample_report.txt`: Example business report for structure analysis

## System Architecture

```
Document Upload
     |
     v
OCR Processing (Tesseract)
     |
     v
Document Classification (Rule-based + ML)
     |
     v
Entity Extraction (spaCy + Regex)
     |
     v
Reasoning Engine (Validation + Decision)
     |
     v
Explainability (Heatmap Generation)
     |
     v
JSON Output + Visualization
```

## Output Format

```json
{
  "document_type": "invoice",
  "fields_extracted": {
    "invoice_no": "INV-2025-321",
    "total_amount": "$25,164.00",
    "vendor": "Tech Solutions Inc."
  },
  "decision": "Valid",
  "confidence_score": 0.94,
  "reasoning_details": {
    "missing_fields": [],
    "amount_validation": "Valid",
    "completeness_score": "100%"
  },
  "explainability_map": "outputs/explainability_heatmap.png"
}
```

## Key Algorithms

### Document Classification
Uses keyword-based scoring with confidence calculation:
- Scans for domain-specific terminology
- Calculates term frequency ratios
- Returns type with highest confidence above threshold

### Entity Extraction
Multi-strategy approach:
1. Regex patterns for structured data (dates, amounts, emails)
2. spaCy NER for named entities
3. Context-aware field mapping based on document type

### Reasoning Logic
- **Invoices**: Validates amounts > 0, checks field completeness, flags anomalies
- **Resumes**: Scores skills (max 30 pts), experience (max 25 pts), education (max 15 pts)
- **Reports**: Analyzes structure, length, entity richness

## Project Structure

```
.
├── app.py                      # Main Streamlit application
├── modules/
│   ├── ocr_processor.py        # OCR and text extraction
│   ├── classifier.py           # Document type classification
│   ├── entity_extractor.py     # Field and entity extraction
│   ├── reasoning_engine.py     # Decision-making logic
│   └── explainability.py       # Visualization and heatmaps
├── utils/
│   └── helpers.py              # Utility functions
├── sample_documents/           # Test documents
├── outputs/                    # Generated heatmaps
└── README.md                   # This file
```

## Future Enhancements

### Planned Features
- Multi-page PDF explainability with per-page heatmaps
- Advanced transformer models (LayoutLMv3, Donut)
- RAG integration with LangChain for contextual understanding
- Knowledge graph for entity relationships
- Batch processing for multiple documents
- REST API with FastAPI for production deployment
- LIME/SHAP integration for advanced explainability

### Model Improvements
- Fine-tuned document classifiers
- Custom entity recognition models
- Transfer learning for domain adaptation
- Multi-modal fusion architectures

## Technical Notes

### Coordinate Alignment
The system ensures OCR coordinates match visualization by:
- Using consistent pdf2image rasterization for PDFs
- Applying pytesseract to rasterized images (not PDF units)
- Guaranteeing pixel-space coordinate alignment for heatmaps

### Performance Optimization
- Adaptive thresholding for better OCR accuracy
- Image preprocessing with denoising
- Confidence filtering (>30%) for OCR data quality
- Efficient regex compilation for entity extraction

## License

Educational project for demonstrating AI document understanding capabilities.

## Contact

For questions or contributions, please refer to the project repository.
