# Jira AI Assistant

An AI-powered assistant to interact with Jira data using **Google Vertex AI (Gemini 1.5 Pro)**, **LangChain**, and **FAISS**.  
This project enables users to query Jira tickets in natural language and get accurate responses based on real-time Jira data.

---

## Project Flow

1. **User Interaction**  
   - User selects a Jira project and types a natural language question in the **Streamlit UI**.

2. **Data Retrieval**  
   - The app connects to the **Jira REST API**.  
   - Fetches all tickets (Stories, Bugs, Tasks, Epics, etc.) from the selected project.  
   - Each ticket is formatted into a simple string:  
     ```
     - KEY | IssueType | Summary | Status
     ```

3. **Processing & Storage**  
   - Ticket summaries are split into chunks to avoid context length issues.  
   - Each chunk is converted into embeddings using **HuggingFace sentence-transformers (`all-MiniLM-L6-v2`)**.  
   - Embeddings are stored in **FAISS**, a fast similarity search database.

4. **AI-Powered Querying**  
   - The user’s question is sent to **LangChain RetrievalQA**.  
   - FAISS retrieves the **most relevant ticket chunks**.  
   - Retrieved context + user question are sent to **Gemini 1.5 Pro** (Vertex AI).  
   - Gemini generates an accurate and concise answer based only on the retrieved ticket data.

5. **Result Display**  
   - The final answer is displayed in the **Streamlit UI**.  
   - Optionally, relevant tickets can also be shown as supporting context.

---

## Tech Stack

- **Frontend:** Streamlit  
- **Backend:** Python  
- **LLM:** Google Vertex AI – Gemini 1.5 Pro  
- **RAG Engine:** LangChain + FAISS  
- **Embeddings:** HuggingFace (`all-MiniLM-L6-v2`)  
- **Data Source:** Jira REST API  

---



## Installation  

### 1. Clone repository  
```bash
git clone https://github.com/your-username/jira-ai-assistant.git
cd jira-ai-assistant
```

### 2. Install dependencies  
```bash
pip install -r requirements.txt
```

### 3. Set up environment  
Create `.env` file with:  
```bash
JIRA_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-api-token
GCP_PROJECT=your-gcp-project-id
GCP_LOCATION=us-central1
```

### 4. Run the app  
```bash
streamlit run app.py
```

## Access  
Open http://localhost:8501 in your browser  

## Security  
-  Never commit `.env` to version control  
-  Use secrets manager for production  



