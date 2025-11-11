# AI Document Understanding System

## Overview

This is an end-to-end AI system for intelligent document understanding and automated decision-making. The system processes unstructured business documents (invoices, resumes, reports) and extracts key information, classifies document types, performs intelligent reasoning, and provides explainable AI visualizations. It accepts multiple formats (PDF, PNG, JPG, JPEG, TIFF) and outputs structured JSON with extracted fields, confidence scores, and decision reasoning.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application (`app.py`)
- **UI Design**: Wide layout with sidebar controls for file upload and processing options
- **Session Management**: Uses Streamlit session state to persist processing results
- **Interactive Features**: Toggle controls for explainability visualization and confidence score display

### Backend Architecture

The system follows a **modular pipeline architecture** with five core processing components:

#### 1. OCR Processing Layer (`modules/ocr_processor.py`)
**Purpose**: Extract raw text and coordinate data from document images/PDFs

**Design Decisions**:
- Uses Tesseract OCR engine for text extraction
- Implements image preprocessing pipeline (grayscale conversion, denoising, adaptive thresholding) to improve OCR accuracy
- Handles both PDF and image formats with unified interface
- Extracts word-level bounding boxes for explainability mapping
- Uses pdf2image for PDF rasterization before OCR

**Why This Approach**: Tesseract provides reliable open-source OCR with coordinate extraction capabilities needed for explainability heatmaps.

#### 2. Document Classification (`modules/classifier.py`)
**Purpose**: Identify document type (invoice, resume, report, unknown)

**Design Decisions**:
- Rule-based keyword matching rather than ML model
- Confidence scoring based on keyword frequency
- Predefined dictionaries of domain-specific terms
- Returns "unknown" for low-confidence classifications (<0.3 threshold)

**Why This Approach**: Rule-based classification provides deterministic, explainable results and avoids training data requirements. High accuracy for distinct document types.

#### 3. Entity Extraction (`modules/entity_extractor.py`)
**Purpose**: Extract structured fields from unstructured text

**Design Decisions**:
- Hybrid approach: spaCy NER + custom regex patterns
- Document-type-specific extractors for invoices, resumes, and reports
- Regex patterns for domain-specific fields (invoice numbers, dates, amounts)
- Graceful fallback when spaCy model unavailable

**Why This Approach**: Combines ML-based entity recognition with deterministic pattern matching for robust extraction across varied document formats.

#### 4. Reasoning Engine (`modules/reasoning_engine.py`)
**Purpose**: Validate extracted data and make intelligent decisions

**Design Decisions**:
- Document-type-specific validation logic
- **Invoice reasoning**: Amount validation, field completeness checks, calculation verification
- **Resume reasoning**: Skills assessment, experience scoring, candidate ranking
- **Report reasoning**: Structure analysis, content richness evaluation
- Returns structured reasoning explanations with identified issues

**Why This Approach**: Rule-based reasoning provides transparent, auditable decision logic. Easier to debug and modify than black-box ML models.

#### 5. Explainability Visualization (`modules/explainability.py`)
**Purpose**: Visual proof of AI decisions through highlighted document regions

**Design Decisions**:
- Overlays color-coded highlights on original document images
- Maps extracted entities back to OCR coordinate data
- Confidence-based color coding (higher confidence = stronger highlight)
- Generates heatmap images saved to outputs directory

**Why This Approach**: Visual explainability builds user trust and enables validation of AI decisions. Critical for business use cases requiring transparency.

### Data Flow Architecture

```
Document Upload → OCR Processing → Classification → Entity Extraction → Reasoning → Explainability Visualization
```

1. User uploads document via Streamlit interface
2. OCR processor extracts text + coordinates
3. Classifier identifies document type
4. Entity extractor pulls structured fields
5. Reasoning engine validates and makes decisions
6. Explainability visualizer generates annotated output

### Utility Components (`utils/helpers.py`)
- File handling for uploaded documents
- PDF to image conversion
- Text cleaning and normalization
- Number extraction utilities

### Design Patterns Used
- **Pipeline Pattern**: Sequential processing stages with clear interfaces
- **Strategy Pattern**: Document-type-specific extraction/reasoning strategies
- **Factory Pattern**: OCR processor handles multiple file formats uniformly

### Key Architectural Decisions

**Modular Component Design**: Each processing stage is isolated in separate modules for maintainability and testability. Components can be swapped or enhanced independently.

**Hybrid Rule-Based + ML Approach**: Balances accuracy and explainability. Rule-based systems for classification and reasoning provide transparency, while spaCy NER adds ML capabilities for entity extraction.

**Coordinate-Aware OCR**: Preserves spatial information from OCR for explainability mapping. Critical for visual highlighting of decision-influencing regions.

**Stateless Processing Pipeline**: Each module receives inputs and returns outputs without side effects, enabling easy parallelization and caching.

## External Dependencies

### Core Libraries
- **Streamlit**: Web application framework for interactive UI
- **Pytesseract**: Python wrapper for Tesseract OCR engine (requires Tesseract binary installed)
- **pdf2image**: PDF rasterization (requires poppler-utils system dependency)
- **Pillow (PIL)**: Image processing and manipulation
- **OpenCV (cv2)**: Computer vision operations for image preprocessing
- **spaCy**: NLP library for named entity recognition (requires `en_core_web_sm` model)

### ML/Data Processing
- **NumPy**: Numerical operations and array handling
- **scikit-learn**: TF-IDF vectorization and MultinomialNB (imported but not actively used)

### System Requirements
- **Tesseract OCR**: Must be installed on system PATH
- **Poppler**: Required by pdf2image for PDF rendering
- **spaCy Language Model**: `en_core_web_sm` should be downloaded (`python -m spacy download en_core_web_sm`)

### File Storage
- **Temporary Directory**: Uses Python's tempfile for uploaded document storage
- **Output Directory**: Creates `outputs/` folder for explainability visualizations

### No Database Currently Used
The application is stateless - processes documents on-demand without persistent storage. All results stored in Streamlit session state during user session.

### No External APIs
System runs entirely locally without cloud service dependencies. All processing happens on the server/machine running the Streamlit application.