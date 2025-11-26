import streamlit as st
import requests
import json

# Backend URL
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Autonomous QA Agent", layout="wide")
st.title("🤖 Autonomous QA Agent")
st.markdown("Generate Test Cases and Selenium Scripts from Documentation")

# [cite_start]--- SIDEBAR: FILE UPLOAD [cite: 91-94] ---
st.sidebar.header("1. Knowledge Base")
uploaded_files = st.sidebar.file_uploader(
    "Upload Specs (.md, .txt) & HTML (.html)", 
    accept_multiple_files=True
)

if st.sidebar.button("Build Knowledge Base"):
    if uploaded_files:
        files_to_send = [("files", (f.name, f, f.type)) for f in uploaded_files]
        with st.spinner("Ingesting documents and embedding vectors..."):
            try:
                res = requests.post(f"{API_URL}/upload_files/", files=files_to_send)
                if res.status_code == 200:
                    st.sidebar.success("Knowledge Base Built Successfully!")
                else:
                    st.sidebar.error("Failed to build KB.")
            except Exception as e:
                st.sidebar.error(f"Connection Error: {e}")
    else:
        st.sidebar.warning("Please upload files first.")

# --- MAIN AREA ---
tab1, tab2 = st.tabs(["Generate Test Cases", "Generate Selenium Script"])

# [cite_start]--- TAB 1: TEST CASE GENERATOR [cite: 105-106] ---
with tab1:
    st.header("2. Test Case Generation Agent")
    user_query = st.text_input("Describe what you want to test:", "Generate positive test cases for the discount code feature.")
    
    if st.button("Generate Test Cases"):
        with st.spinner("Consulting the Agent..."):
            payload = {"query": user_query}
            try:
                res = requests.post(f"{API_URL}/generate_test_cases/", json=payload)
                if res.status_code == 200:
                    data = res.json()
                    response_content = data["response"]
                    
                    # --- FIX: ROBUST CHECKING FOR LIST VS DICT ---
                    
                    # Case A: It is already a List of dictionaries (The format you shared)
                    if isinstance(response_content, list):
                        st.table(response_content)
                        
                    # Case B: It is a Dictionary wrapper (e.g. {"test_cases": [...]})
                    elif isinstance(response_content, dict) and "test_cases" in response_content:
                        st.table(response_content["test_cases"])
                        
                    # Case C: It is a String (Fallback parsing)
                    elif isinstance(response_content, str):
                        try:
                            # Try to parse string to JSON
                            parsed_json = json.loads(response_content)
                            if isinstance(parsed_json, list):
                                st.table(parsed_json)
                            elif isinstance(parsed_json, dict) and "test_cases" in parsed_json:
                                st.table(parsed_json["test_cases"])
                            else:
                                st.write(response_content)
                        except:
                            st.write(response_content)
                    else:
                        st.write(response_content)

                else:
                    st.error(f"Error generating cases. Status: {res.status_code}")
            except Exception as e:
                st.error(f"Connection Error: {e}")

# [cite_start]--- TAB 2: SCRIPT GENERATOR [cite: 123-125] ---
with tab2:
    st.header("3. Selenium Script Agent")
    tc_input = st.text_area("Paste a specific Test Case Scenario here:", "Apply discount code 'SAVE15' and verify total is reduced by 15%.")
    
    if st.button("Generate Selenium Script"):
        with st.spinner("Coding the script based on checkout.html..."):
            payload = {"test_case_description": tc_input}
            try:
                res = requests.post(f"{API_URL}/generate_script/", json=payload)
                if res.status_code == 200:
                    data = res.json()
                    st.markdown("### Generated Python Code")
                    st.code(data["script"], language="python")
                else:
                    st.error("Error generating script.")
            except Exception as e:
                st.error(f"Connection Error: {e}")