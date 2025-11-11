import requests
import json

API_BASE_URL = "http://localhost:8000"

def process_single_document(file_path, enable_explainability=True):
    url = f"{API_BASE_URL}/process"
    
    with open(file_path, 'rb') as f:
        files = {'file': (file_path.split('/')[-1], f)}
        data = {'enable_explainability': enable_explainability}
        
        response = requests.post(url, files=files, data=data)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error: {response.status_code}")
            print(response.json())
            return None

def process_batch_documents(file_paths, enable_explainability=True):
    url = f"{API_BASE_URL}/batch"
    
    files = []
    for file_path in file_paths:
        with open(file_path, 'rb') as f:
            files.append(('files', (file_path.split('/')[-1], f.read())))
    
    data = {'enable_explainability': enable_explainability}
    
    response = requests.post(url, files=files, data=data)
    
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error: {response.status_code}")
        print(response.json())
        return None

def classify_document(file_path):
    url = f"{API_BASE_URL}/classify"
    
    with open(file_path, 'rb') as f:
        files = {'file': (file_path.split('/')[-1], f)}
        
        response = requests.post(url, files=files)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error: {response.status_code}")
            print(response.json())
            return None

def extract_entities(file_path, doc_type=None):
    url = f"{API_BASE_URL}/extract"
    
    with open(file_path, 'rb') as f:
        files = {'file': (file_path.split('/')[-1], f)}
        data = {}
        if doc_type:
            data['doc_type'] = doc_type
        
        response = requests.post(url, files=files, data=data)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error: {response.status_code}")
            print(response.json())
            return None

if __name__ == "__main__":
    print("=== AI Document Understanding API Client Examples ===\n")
    
    print("1. Processing single document...")
    result = process_single_document("sample_documents/sample_invoice.txt")
    if result:
        print(json.dumps(result, indent=2))
    
    print("\n2. Classifying document...")
    result = classify_document("sample_documents/sample_resume.txt")
    if result:
        print(json.dumps(result, indent=2))
    
    print("\n3. Extracting entities...")
    result = extract_entities("sample_documents/sample_report.txt")
    if result:
        print(json.dumps(result, indent=2))
    
    print("\n4. Batch processing multiple documents...")
    files = [
        "sample_documents/sample_invoice.txt",
        "sample_documents/sample_resume.txt",
        "sample_documents/sample_report.txt"
    ]
    result = process_batch_documents(files, enable_explainability=False)
    if result:
        print(f"Total: {result['total']}, Successful: {result['successful']}, Failed: {result['failed']}")
