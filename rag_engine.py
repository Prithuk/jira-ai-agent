import json
from langchain_core.prompts import PromptTemplate
from langchain.schema import Document
from langchain_google_vertexai import ChatVertexAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS
from langchain.chains import RetrievalQA
import vertexai

def format_ticket(ticket):
    try:
        return f"- {ticket['key']} | {ticket['fields']['issuetype']['name']} | {ticket['fields']['summary']} | {ticket['fields']['status']['name']}"
    except Exception as e:
        return str(ticket)

def create_qa_chain(tickets):
    print('HIIIIIIII. . .. tickets', tickets)
    # Format all tickets (no slicing)
    summaries = [format_ticket(t) for t in tickets]
    print('summaries', summaries)

    # Split summaries into chunks to avoid long context issues
    chunks = []
    chunk_size = 100  # You can increase this if Gemini can handle more
    for i in range(0, len(summaries), chunk_size):
        chunk_text = "\n".join(summaries[i:i+chunk_size])
        chunks.append(Document(page_content=chunk_text))

    # Create embeddings and vectorstore
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    db = FAISS.from_documents(chunks, embeddings)

    # Gemini setup
    vertexai.init(project="ai-experiments-457518", location="us-central1")
    llm = ChatVertexAI(model_name="gemini-1.5-pro", temperature=0.3)

    # Correct PromptTemplate
    prompt_template = PromptTemplate.from_template(
        """You are a helpful Jira assistant. Use the following context from Jira tickets to answer the question.
If the answer is not found in the tickets, say you don't know.

Context:
{context}

Question:
{question}

Answer:"""
    )

    # Build RetrievalQA with custom prompt
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=db.as_retriever(search_kwargs={"k": 100}),
        chain_type="stuff",  # default chain type for combining context
        chain_type_kwargs={
            "prompt": prompt_template
        }
    )

    return qa_chain
