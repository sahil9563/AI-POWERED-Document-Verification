from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import tempfile
import os
import json
from pathlib import Path

from modules.ocr_processor import OCRProcessor
from modules.classifier import DocumentClassifier
from modules.entity_extractor import EntityExtractor
from modules.reasoning_engine import ReasoningEngine
from modules.explainability import ExplainabilityVisualizer

app = FastAPI(
    title="AI Document Understanding API",
    description="REST API for intelligent document processing with OCR, classification, entity extraction, and reasoning",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

def process_document_file(file_content: bytes, filename: str, enable_explainability: bool = True):
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, filename)
    
    with open(file_path, 'wb') as f:
        f.write(file_content)
    
    try:
        ocr_processor = OCRProcessor()
        extracted_text, ocr_data = ocr_processor.process_document(file_path)
        
        classifier = DocumentClassifier()
        doc_type, classification_confidence = classifier.classify(extracted_text)
        
        entity_extractor = EntityExtractor()
        entities = entity_extractor.extract(extracted_text, doc_type)
        
        reasoning_engine = ReasoningEngine()
        decision, reasoning_details = reasoning_engine.make_decision(
            doc_type, entities, extracted_text
        )
        
        heatmap_path = None
        if enable_explainability:
            explainability_viz = ExplainabilityVisualizer()
            heatmap_path = explainability_viz.create_heatmap(
                file_path, entities, ocr_data
            )
        
        result = {
            "filename": filename,
            "document_type": doc_type,
            "fields_extracted": entities,
            "decision": decision,
            "confidence_score": round(classification_confidence, 2),
            "reasoning_details": reasoning_details,
            "explainability_map": heatmap_path,
            "extracted_text": extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text
        }
        
        try:
            os.remove(file_path)
            os.rmdir(temp_dir)
        except:
            pass
        
        return result
    
    except Exception as e:
        try:
            os.remove(file_path)
            os.rmdir(temp_dir)
        except:
            pass
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.get("/")
async def root():
    return {
        "message": "AI Document Understanding API",
        "version": "1.0.0",
        "endpoints": {
            "POST /analyze-document": "Analyze a single document",
            "POST /process": "Process a single document",
            "POST /batch": "Process multiple documents",
            "GET /health": "Health check"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "AI Document Understanding API"}

@app.post("/analyze-document")
async def analyze_document(
    file: UploadFile = File(...),
    enable_explainability: bool = Form(default=True)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    allowed_extensions = {'.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.txt'}
    file_ext = Path(file.filename).suffix.lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )

    content = await file.read()

    try:
        result = process_document_file(content, file.filename, enable_explainability)
        # Adjust response to match client expectations
        adjusted_result = {
            "document_type": result.get("document_type"),
            "fields_extracted": result.get("fields_extracted", {}),
            "decision": result.get("decision"),
            "confidence_score": result.get("confidence_score"),
            "explainability": {
                "lime_explanation": "LIME explanation placeholder",  # Placeholder, implement if needed
                "shap_explanation": "SHAP explanation placeholder"   # Placeholder, implement if needed
            },
            "issues": []  # Placeholder for issues
        }
        return JSONResponse(content=adjusted_result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/batch")
async def process_batch_documents(
    files: List[UploadFile] = File(...),
    enable_explainability: bool = Form(default=True)
):
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    if len(files) > 50:
        raise HTTPException(status_code=400, detail="Maximum 50 files allowed per batch")
    
    results = []
    
    for file in files:
        try:
            content = await file.read()
            result = process_document_file(content, file.filename, enable_explainability)
            results.append(result)
        
        except Exception as e:
            results.append({
                "filename": file.filename,
                "error": str(e),
                "status": "failed"
            })
    
    successful = [r for r in results if "error" not in r]
    failed = [r for r in results if "error" in r]
    
    return JSONResponse(content={
        "total": len(results),
        "successful": len(successful),
        "failed": len(failed),
        "results": results
    })

@app.post("/classify")
async def classify_document(
    file: UploadFile = File(...)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    content = await file.read()
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, file.filename)
    
    with open(file_path, 'wb') as f:
        f.write(content)
    
    try:
        ocr_processor = OCRProcessor()
        extracted_text, _ = ocr_processor.process_document(file_path)
        
        classifier = DocumentClassifier()
        doc_type, confidence = classifier.classify(extracted_text)
        
        return {
            "filename": file.filename,
            "document_type": doc_type,
            "confidence_score": round(confidence, 2)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        try:
            os.remove(file_path)
            os.rmdir(temp_dir)
        except:
            pass

@app.post("/extract")
async def extract_entities(
    file: UploadFile = File(...),
    doc_type: Optional[str] = Form(default=None)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    content = await file.read()
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, file.filename)
    
    with open(file_path, 'wb') as f:
        f.write(content)
    
    try:
        ocr_processor = OCRProcessor()
        extracted_text, _ = ocr_processor.process_document(file_path)
        
        if not doc_type:
            classifier = DocumentClassifier()
            doc_type, _ = classifier.classify(extracted_text)
        
        entity_extractor = EntityExtractor()
        entities = entity_extractor.extract(extracted_text, doc_type)
        
        return {
            "filename": file.filename,
            "document_type": doc_type,
            "entities": entities,
            "text_preview": extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        try:
            os.remove(file_path)
            os.rmdir(temp_dir)
        except:
            pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
