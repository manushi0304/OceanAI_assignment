import os
import shutil
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
# --- UPDATED IMPORTS FOR NEW LANGCHAIN VERSIONS ---
from langchain_huggingface import HuggingFacePipeline, HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, BSHTMLLoader
from langchain_core.prompts import PromptTemplate

from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
import gc
# --- CONFIGURATION ---
# Using Qwen2.5-Coder-1.5B-Instruct (Great for code, fast on CPU)
MODEL_ID = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
DB_DIR = "./vector_db"
ASSET_DIR = "./assets"

app = FastAPI()

# --- 1. LOAD LOCAL HUGGING FACE MODEL ---
print("Loading Local HF Model... this may take a moment.")
try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID, 
        torch_dtype=torch.float32, # Use torch.float16 if you have a GPU
        device_map="auto",
        trust_remote_code=True
    )

    # Create HF Pipeline
    # Create HF Pipeline
    pipe = pipeline(
        "text-generation", 
        model=model, 
        tokenizer=tokenizer, 
        max_new_tokens=2048, 
        temperature=0.6,       # CHANGED: Increased from 0.2 to 0.6 for uniqueness
        top_p=0.9,             # CHANGED: Adjusted to 0.9 for stability
        repetition_penalty=1.1, # NEW: Prevents "infinite loading" loops
        return_full_text=False  
    )
    llm = HuggingFacePipeline(pipeline=pipe)
    print("Model loaded successfully.")
except Exception as e:
    print(f"Error loading model: {e}")

# Initialize Embeddings
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# --- 2. INGESTION LOGIC ---
def process_documents():
    print("--- STARTING DOCUMENT PROCESSING ---")
    documents = []
    
    try:
        # Load Markdown/Text files
        for filename in os.listdir(ASSET_DIR):
            file_path = os.path.join(ASSET_DIR, filename)
            
            if filename.endswith(".md") or filename.endswith(".txt"):
                loader = TextLoader(file_path, encoding="utf-8") 
                documents.extend(loader.load())
            elif filename.endswith(".html"):
                loader = BSHTMLLoader(file_path)
                documents.extend(loader.load())
        
        print(f"Loaded {len(documents)} documents.")

        if not documents:
            return False

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = text_splitter.split_documents(documents)
        print(f"Split into {len(chunks)} chunks.")

        # --- THE FIX FOR WINDOWS FILE LOCK ---
        if os.path.exists(DB_DIR):
            try:
                # 1. Force Python to release file handles
                gc.collect()
                # 2. Try to delete the folder
                shutil.rmtree(DB_DIR)
                print("Cleared old DB directory.")
            except PermissionError:
                print("⚠️ Windows File Lock detected. Clearing collection via API instead...")
                # 3. If locked, connect to DB and delete the collection content instead
                try:
                    db_temp = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
                    db_temp.delete_collection() 
                    print("Cleared old collection successfully.")
                except Exception as e:
                    print(f"Warning - Could not clear collection: {e}")
        
        # Create DB
        Chroma.from_documents(documents=chunks, embedding=embeddings, persist_directory=DB_DIR)
        print("Vector DB created successfully.")
        return True

    except Exception as e:
        print(f"!!! CRITICAL ERROR IN PROCESS_DOCUMENTS: {e}")
        return False

# --- API ENDPOINTS ---

@app.post("/upload_files/")
async def upload_files(files: List[UploadFile] = File(...)):
    """Uploads docs and builds Knowledge Base [cite: 91-94]"""
    if not os.path.exists(ASSET_DIR):
        os.makedirs(ASSET_DIR)
    
    # Clean old assets to keep the folder fresh
    for f in os.listdir(ASSET_DIR):
        os.remove(os.path.join(ASSET_DIR, f))

    saved_files = []
    for file in files:
        file_location = f"{ASSET_DIR}/{file.filename}"
        with open(file_location, "wb+") as file_object:
            file_object.write(file.file.read())
        saved_files.append(file.filename)
    
    # Trigger Ingestion
    success = process_documents()
    if success:
        return {"message": "Files uploaded and Knowledge Base built successfully!", "files": saved_files}
    else:
        raise HTTPException(status_code=400, detail="No valid documents found to ingest or ingestion failed.")

class TestRequest(BaseModel):
    query: str

@app.post("/generate_test_cases/")
async def generate_test_cases(request: TestRequest):
    """Generates Test Cases using RAG"""
    db = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    retriever = db.as_retriever(search_kwargs={"k": 3})
    
    docs = retriever.invoke(request.query)
    context = "\n\n".join([d.page_content for d in docs])
    
    # PROMPT 1: TEST CASE GENERATOR
    test_case_prompt = """
    You are a QA Specialist. Based STRICTLY on the context provided, generate a test case plan in JSON format.
    Do not hallucinate features.
    
    Context:
    {context}
    
    User Request: {query}
    
    Output Format:
    [
      {{
        "Test_ID": "TC-001",
        "Feature": "Feature Name",
        "Test_Scenario": "Description",
        "Expected_Result": "Result",
        "Grounded_In": "Source Document Name"
      }}
    ]
    """
    
    prompt = PromptTemplate(template=test_case_prompt, input_variables=["context", "query"])
    chain = prompt | llm
    
    response = chain.invoke({"context": context, "query": request.query})
    
    # Clean Output: Remove markdown code blocks if present
    cleaned_response = response.strip()
    if "```json" in cleaned_response:
        cleaned_response = cleaned_response.split("```json")[1].split("```")[0].strip()
    elif "```" in cleaned_response:
        cleaned_response = cleaned_response.split("```")[1].split("```")[0].strip()
        
    return {"response": cleaned_response}

class ScriptRequest(BaseModel):
    test_case_description: str

@app.post("/generate_script/")
async def generate_script(request: ScriptRequest):
    """Generates Selenium Scripts using HTML + Docs"""
    
    # 1. Retrieve HTML content directly
    html_content = ""
    for f in os.listdir(ASSET_DIR):
        if f.endswith(".html"):
            with open(os.path.join(ASSET_DIR, f), "r", encoding="utf-8") as html_file:
                html_content = html_file.read()
    
    # 2. Retrieve Logic Context from DB
    db = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    retriever = db.as_retriever(search_kwargs={"k": 2})
    docs = retriever.invoke(request.test_case_description)
    doc_context = "\n".join([d.page_content for d in docs])

    # PROMPT 2: SELENIUM SCRIPT GENERATOR
    prompt_template = """
    You are a Python Selenium Expert. Write a complete, runnable Selenium script for the following test case.
    
    HTML Source Code (Use for Selectors):
    {html_content}
    
    Logic Rules (Context):
    {doc_context}
    
    Test Case to Automate:
    {test_case}
    
    Requirements:
    - Use 'webdriver.Chrome()'
    - Use 'webdriver_manager' to automatically handle the driver installation.
    - Example import: `from webdriver_manager.chrome import ChromeDriverManager`
    - Example service: `service=Service(ChromeDriverManager().install())`
    - Use explicit waits (WebDriverWait)
    - Return ONLY the Python code block.
    """
    
    prompt = PromptTemplate(template=prompt_template, input_variables=["html_content", "doc_context", "test_case"])
    chain = prompt | llm
    
    response = chain.invoke({
        "html_content": html_content[:4000], # Truncate to fit context window
        "doc_context": doc_context, 
        "test_case": request.test_case_description
    })
    
    # Clean Output: Remove markdown code blocks if present
    cleaned_response = response.strip()
    if "```python" in cleaned_response:
        cleaned_response = cleaned_response.split("```python")[1].split("```")[0].strip()
    elif "```" in cleaned_response:
        cleaned_response = cleaned_response.split("```")[1].split("```")[0].strip()
        
    return {"script": cleaned_response}