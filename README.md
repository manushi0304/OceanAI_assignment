Autonomous QA Agent 🤖

An intelligent QA agent that generates test cases and executable Selenium scripts from documentation and HTML files using a local RAG (Retrieval-Augmented Generation) pipeline.

🚀 Features

Knowledge Base Ingestion: Uploads .md, .txt, and .html files into a ChromaDB vector store.

Test Case Generation: Uses RAG to generate grounded test scenarios (Positive/Negative).

Selenium Script Generation: Auto-generates runnable Python Selenium scripts mapped to the actual HTML structure.

Local LLM: Powered by Qwen2.5-Coder-1.5B-Instruct (No external API keys required).

🛠️ Tech Stack

Backend: FastAPI

Frontend: Streamlit

AI/ML: HuggingFace Transformers, LangChain, ChromaDB

Automation: Selenium WebDriver

⚙️ Setup Instructions

1. Prerequisites

Python 3.10+ installed.

Git installed.

2. Installation

Clone the repository and install dependencies:

git clone <your-repo-url>
cd qa_agent_project
pip install -r requirements.txt


3. Running the Application

Step 1: Start the Backend

uvicorn api:app --host 127.0.0.1 --port 8000


Step 2: Start the Frontend (In a new terminal)

streamlit run ui.py


📂 Project Structure

api.py: FastAPI backend handling LLM logic and RAG pipeline.

ui.py: Streamlit frontend for file upload and interaction.

assets/: Temporary storage for uploaded documents.

vector_db/: Persistent vector storage for the knowledge base.

test_assets/: Sample files (checkout.html, product_specs.md) for testing.

🎥 Usage

Upload checkout.html and support docs (product_specs.md) in the sidebar.

Click Build Knowledge Base.

Go to Generate Test Cases tab and describe the feature to test.

Copy a generated test scenario.

Go to Generate Selenium Script tab, paste the scenario, and generate the code.