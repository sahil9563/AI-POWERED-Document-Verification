import streamlit as st
import json
import os
from pathlib import Path
from modules.ocr_processor import OCRProcessor
from modules.classifier import DocumentClassifier
from modules.entity_extractor import EntityExtractor
from modules.reasoning_engine import ReasoningEngine
from modules.explainability import ExplainabilityVisualizer
from utils.helpers import save_uploaded_file, load_image, convert_pdf_to_images

st.set_page_config(
    page_title="AI Document Understanding System",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🤖 End-to-End AI Document Understanding System")
st.markdown("""
This intelligent system can automatically extract, understand, and make decisions based on unstructured business documents.
Upload an invoice, resume, or report to see AI-powered analysis in action.
""")

if 'processed_results' not in st.session_state:
    st.session_state.processed_results = None

if 'batch_results' not in st.session_state:
    st.session_state.batch_results = []

with st.sidebar:
    st.header("📤 Document Upload")
    
    upload_mode = st.radio("Upload Mode", ["Single Document", "Batch Processing"], horizontal=True)
    
    if 'previous_mode' not in st.session_state:
        st.session_state.previous_mode = upload_mode
    
    if st.session_state.previous_mode != upload_mode:
        st.session_state.batch_results = []
        st.session_state.processed_results = None
        st.session_state.previous_mode = upload_mode
    
    if upload_mode == "Single Document":
        uploaded_file = st.file_uploader(
            "Choose a document",
            type=['pdf', 'png', 'jpg', 'jpeg', 'tiff'],
            help="Upload invoice, resume, or business report"
        )
        uploaded_files = [uploaded_file] if uploaded_file else []
    else:
        uploaded_files = st.file_uploader(
            "Choose multiple documents",
            type=['pdf', 'png', 'jpg', 'jpeg', 'tiff'],
            help="Upload multiple documents for batch processing",
            accept_multiple_files=True
        )
        if not uploaded_files:
            uploaded_files = []
    
    st.markdown("---")
    st.subheader("⚙️ Processing Options")
    enable_explainability = st.checkbox("Enable Explainability", value=True)
    show_confidence = st.checkbox("Show Confidence Scores", value=True)
    
    if upload_mode == "Single Document":
        process_button = st.button("🚀 Process Document", type="primary", use_container_width=True)
    else:
        process_button = st.button(f"🚀 Process {len(uploaded_files)} Documents", type="primary", use_container_width=True, disabled=len(uploaded_files)==0)

def process_single_document(file, enable_explainability):
    file_path = save_uploaded_file(file)
    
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
    
    return {
        "filename": file.name,
        "document_type": doc_type,
        "fields_extracted": entities,
        "decision": decision,
        "confidence_score": round(classification_confidence, 2),
        "reasoning_details": reasoning_details,
        "explainability_map": heatmap_path,
        "extracted_text": extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text
    }

if upload_mode == "Batch Processing" and len(uploaded_files) > 0:
    if process_button:
        st.markdown("---")
        st.header("📊 Batch Processing")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        batch_results = []
        total_files = len(uploaded_files)
        success_count = 0
        failure_count = 0
        
        for idx, file in enumerate(uploaded_files):
            try:
                status_text.info(f"Processing {idx + 1}/{total_files}: {file.name} ({success_count} successful, {failure_count} failed)")
                result = process_single_document(file, enable_explainability)
                batch_results.append(result)
                success_count += 1
            except Exception as e:
                batch_results.append({
                    "filename": file.name,
                    "error": str(e),
                    "status": "failed"
                })
                failure_count += 1
            finally:
                progress_bar.progress((idx + 1) / total_files)
        
        st.session_state.batch_results = batch_results
        status_text.success(f"✅ Batch processing complete! {success_count} successful, {failure_count} failed out of {total_files} documents.")
        progress_bar.empty()

elif upload_mode == "Single Document" and len(uploaded_files) > 0 and uploaded_files[0] is not None:
    uploaded_file = uploaded_files[0]
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📄 Uploaded Document")
        file_path = save_uploaded_file(uploaded_file)
        
        if uploaded_file.type == "application/pdf":
            st.info("PDF detected - Converting to images for processing...")
            images = convert_pdf_to_images(file_path)
            if images:
                st.image(images[0], caption="Page 1 Preview", use_container_width=True)
                if len(images) > 1:
                    st.caption(f"Document has {len(images)} pages")
        else:
            image = load_image(file_path)
            st.image(image, caption="Uploaded Document", use_container_width=True)
    
    with col2:
        st.subheader("📊 Processing Status")
        status_placeholder = st.empty()
        
        if process_button:
            with st.spinner("Processing document..."):
                try:
                    status_placeholder.info("🔍 Step 1/5: Extracting text with OCR...")
                    results = process_single_document(uploaded_file, enable_explainability)
                    st.session_state.processed_results = results
                    status_placeholder.success("✅ Processing complete!")
                except Exception as e:
                    status_placeholder.error(f"❌ Error: {str(e)}")
                    st.exception(e)

if st.session_state.processed_results:
    st.markdown("---")
    st.header("📈 Analysis Results")
    
    results = st.session_state.processed_results
    
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Summary", "📝 Extracted Data", "🧠 Decision Analysis", "🎨 Explainability"])
    
    with tab1:
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Document Type", results["document_type"].upper())
        with col_b:
            st.metric("Confidence Score", f"{results['confidence_score']:.2%}")
        with col_c:
            decision_color = "🟢" if results["decision"] == "Valid" else "🟡" if results["decision"] == "Warning" else "🔴"
            st.metric("Decision", f"{decision_color} {results['decision']}")
        
        st.subheader("Extracted Text Preview")
        st.text_area("", results["extracted_text"], height=150, disabled=True)
    
    with tab2:
        st.subheader("Structured Fields")
        st.json(results["fields_extracted"])
        
        if st.button("💾 Download JSON Output"):
            json_str = json.dumps(results, indent=2)
            st.download_button(
                label="Download JSON",
                data=json_str,
                file_name=f"document_analysis_{results['document_type']}.json",
                mime="application/json"
            )
    
    with tab3:
        st.subheader("Decision Making Process")
        st.write(f"**Final Decision:** {results['decision']}")
        st.write("**Reasoning Details:**")
        for key, value in results["reasoning_details"].items():
            st.write(f"- **{key}:** {value}")
    
    with tab4:
        if results.get("explainability_map"):
            st.subheader("Explainability Heatmap")
            st.image(results["explainability_map"], caption="Highlighted regions show which parts influenced the AI's decision", use_container_width=True)
            st.info("🎯 Brighter regions indicate areas that had more influence on the classification and entity extraction.")
        else:
            st.info("Explainability is disabled. Enable it in the sidebar to see visual explanations.")

if st.session_state.batch_results:
    st.markdown("---")
    st.header("📊 Batch Processing Results")
    
    successful = [r for r in st.session_state.batch_results if "error" not in r]
    failed = [r for r in st.session_state.batch_results if "error" in r]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Processed", len(st.session_state.batch_results))
    with col2:
        st.metric("Successful", len(successful))
    with col3:
        st.metric("Failed", len(failed))
    
    batch_json = json.dumps(st.session_state.batch_results, indent=2)
    st.download_button(
        label="💾 Download All Results as JSON",
        data=batch_json,
        file_name="batch_analysis_results.json",
        mime="application/json",
        use_container_width=True
    )
    
    st.subheader("Document Results")
    
    for idx, result in enumerate(st.session_state.batch_results):
        with st.expander(f"📄 {result.get('filename', f'Document {idx+1}')} - {result.get('document_type', 'Unknown').upper() if 'error' not in result else 'ERROR'}"):
            if "error" in result:
                st.error(f"Processing failed: {result['error']}")
            else:
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("Type", result["document_type"].upper())
                with col_b:
                    st.metric("Confidence", f"{result['confidence_score']:.2%}")
                with col_c:
                    decision_color = "🟢" if result["decision"] == "Valid" else "🟡" if result["decision"] == "Warning" else "🔴"
                    st.metric("Decision", f"{decision_color} {result['decision']}")
                
                st.json(result["fields_extracted"])
                
                if result.get("explainability_map"):
                    st.image(result["explainability_map"], caption="Explainability Heatmap", use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.markdown("""
### About This System
- **OCR**: Tesseract engine
- **NLP**: spaCy + Custom models
- **Classification**: Hybrid ML approach
- **Reasoning**: Rule-based + Pattern matching
- **Batch**: Multi-document processing
""")
