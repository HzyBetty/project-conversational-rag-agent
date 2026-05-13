# GitHub Documentation Assistant (Conversational RAG Agent)

An AI assistant that turns GitHub’s technical documentation into an interactive, task-oriented experience using a custom RAG pipeline.

## Overview
Processes up to 230 pages of official GitHub docs to:
- Answer questions with grounded, context-aware responses  
- Help users complete admin tasks via natural language  

## Features
- **Conversational RAG:** Semantic search + Llama 3.1 8B for accurate answers  
- **Intent Routing:** Detects whether users need information or actions  
- **Built-in Tools:**
  - Support Ticket Creator (multi-turn input → structured request)
  - Billing Plan Checker (mock database lookup)
  - Security Reviewer (2FA check + safety score)
- **Multi-Turn Memory:** Maintains context using Streamlit  

## Tech Stack
- LLM: Llama 3.1 8B (Groq)  
- Vector DB: ChromaDB  
- Embeddings: all-MiniLM-L6-v2  
- Backend: Python, BeautifulSoup4, JSON  
- Frontend: Streamlit  

## Reliability
- Temperature = 0 for deterministic outputs  
- Responses grounded in source documentation  
- Input sanitization for sensitive data  
- Caching for performance and API efficiency  
