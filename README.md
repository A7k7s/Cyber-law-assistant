# Cyber Law Assistant

## Description

Cyber Law Assistant is a Retrieval-Augmented Generation (RAG) application that helps users understand provisions of the Information Technology Act, 2000 through natural language queries. The system retrieves relevant legal sections using semantic search and generates structured, user-friendly explanations using a Large Language Model (LLM).

Users can ask scenario-based cyber law questions, request explanations of specific legal sections, or inquire about punishments and penalties under the Act.

---

## Tech Stack

- Python
- LangChain
- FAISS Vector Database
- Hugging Face Embeddings (all-MiniLM-L6-v2)
- Google Gemini 2.5 Flash
- Python Dotenv

---

## Setup

### Clone the Repository

```bash
git clone <repository-url>
cd Cyber-Law-Assistant
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment (Windows)

```bash
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

### Run the Application

```bash
python app.py
```

---

## Example Queries

### Scenario Queries

- Someone hacked my Instagram account
- Someone created a fake social media account in my name
- Someone leaked customer data
- Someone sent phishing emails

### Section Queries

- Explain Section 3
- Explain Section 43A
- What does Section 69 say?

### Punishment Queries

- What is the punishment under Section 66C?
- Penalty for identity theft
- Punishment for cyber terrorism

---

## Disclaimer

This project is intended for educational and legal awareness purposes only. It does not constitute legal advice and should not be relied upon for legal decisions. Users should consult qualified legal professionals for legal guidance and verification of legal information.
