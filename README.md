# 🤖 Autonomous QA Agent

An intelligent, fully local Quality Assurance automation assistant that transforms documentation and HTML structure into **test cases** and **executable Selenium scripts** using a Retrieval-Augmented Generation (RAG) pipeline and a lightweight local LLM.

This project eliminates manual QA scripting by grounding all generated tests in your real HTML and documentation, ensuring accuracy and reliability—without relying on external APIs.

---

## 🚀 Key Features

### 🔍 Knowledge Base Ingestion
- Upload `.md`, `.txt`, and `.html` files.
- Automatically ingested and embedded into **ChromaDB**.
- Forms the foundation for accurate, context-aware RAG responses.

### 🧪 Automated Test Case Generation
- Generates **Positive** and **Negative** test scenarios.
- All scenarios are grounded in uploaded documentation and HTML structure.

### 🤖 Selenium Script Auto-Generation
- Converts test scenarios into **runnable Python Selenium WebDriver scripts**.
- Automatically maps selectors to the actual HTML uploaded.
- Saves significant time otherwise spent writing boilerplate automation code.

### 🧠 Local LLM (No API Keys Required)
- Powered by **Qwen2.5-Coder-1.5B-Instruct**.
- Fully local, offline, and cost-effective.
- Strong reasoning and code-generation capabilities.

---

## 🛠️ Tech Stack

| Component | Technology |
|----------|------------|
| Backend | FastAPI |
| Frontend | Streamlit |
| AI/ML | HuggingFace Transformers, LangChain, ChromaDB |
| Automation | Selenium WebDriver |
| Local Model | Qwen2.5-Coder-1.5B-Instruct |

---

## ⚙️ Setup Instructions

### 1. Prerequisites
- Python **3.10+**
- Git installed  
- (Optional) Virtual environment recommended

---

### 2. Installation

```bash
git clone <your-repo-url>
cd qa_agent_project
pip install -r requirements.txt
