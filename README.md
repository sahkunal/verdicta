# Verdicta ⚖️ 

### Indian Legal Intelligence & Research Engine 

**Every answer. Every source. Traceable.**

Verdicta is an AI-powered legal research assistant designed to make Indian case law and legal information easier to access and understand.

It uses Retrieval-Augmented Generation (RAG) to search through Indian court judgments, retrieve relevant legal passages, and generate evidence-based answers with references to their original sources.

## 🎯 Objective

The goal of Verdicta is to simplify legal research by allowing users to ask legal questions in plain English and receive clear, structured answers supported by relevant Indian judgments and legal sources.

## ✨ Planned Features

- **Natural Language Queries:** Ask legal questions in simple English.
- **Legal Document Retrieval:** Search relevant Indian Supreme Court and High Court judgments.
- **Evidence-Based Answers:** Generate responses grounded in retrieved legal documents.
- **Citation Verification:** Verify case references, paragraph numbers, and quoted passages.
- **Source Traceability:** Link answers to their supporting judgments and paragraphs.
- **Reliable Abstention:** Indicate when sufficient supporting evidence is not available.

## 🧠 How It Works

Verdicta follows a Retrieval-Augmented Generation (RAG) pipeline:

1. User submits a legal question.
2. The system retrieves relevant legal documents.
3. Relevant passages are ranked and selected.
4. An LLM generates an answer using the retrieved evidence.
5. A citation verification layer checks the references.
6. The final answer is presented with supporting sources.

## 🛠️ Planned Tech Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI |
| Dependency Management | uv |
| Database | PostgreSQL |
| Vector Search | pgvector |
| Embeddings | BGE |
| Reranking | BGE Reranker |
| LLM | Groq API |
| Document Processing | PyMuPDF |
| OCR | Tesseract |
| Testing | Pytest |

## 📁 Project Structure

```text
verdicta/
├── app/
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── schemas/
│   ├── ingestion/
│   ├── retrieval/
│   ├── generation/
│   ├── verification/
│   ├── services/
│   └── main.py
├── data/
│   ├── raw/
│   └── processed/
├── scripts/
├── tests/
├── docs/
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## 🚧 Development Status

**Currently in initial development.**

The project is being built incrementally, starting with backend setup, legal document ingestion, and the core RAG pipeline.

## ⚠️ Disclaimer

Verdicta is intended for legal research and educational purposes. It is not a substitute for professional legal advice, and its responses should be independently verified before being relied upon.

---

*Built to make legal knowledge more accessible, transparent, and traceable.*
