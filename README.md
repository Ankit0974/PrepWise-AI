# PrepWise AI 📚

**An AI-powered PDF Learning Assistant built using Retrieval-Augmented Generation (RAG), LangChain, FAISS, and Groq LLMs.**

PrepWise AI helps students understand and learn from their educational documents by allowing them to upload PDFs and ask questions in natural language.

Instead of manually searching through lengthy documents, users can interact with their uploaded content and receive contextual answers generated using relevant document information.

## 🚀 Live Demo

**[Try PrepWise AI](https://prepwise-ai-production-275f67e7.up.railway.app/)**

> **Deployment Notice:** The live demo is hosted on Railway. If the application is unavailable, the free deployment credits may have been exhausted. You can still run the application locally using the Docker image provided below.

## ✨ Features

- **PDF Upload:** Upload educational PDFs and interact with their content.
- **Intelligent Document Processing:** Extract text from PDFs using PyMuPDF, with Tesseract OCR as a fallback.
- **Text Chunking:** Split extracted document content into smaller, overlapping chunks.
- **Semantic Search:** Find relevant information using Sentence Transformers and FAISS.
- **Contextual Question Answering:** Generate answers using retrieved document context and Groq LLMs.
- **Query Rewriting:** Improve retrieval for follow-up questions using conversation history.
- **Streaming Responses:** Display generated answers progressively.
- **Source References:** Display relevant retrieved document sections with page information.
- **Conversation History:** Maintain context across follow-up questions.

## 🧠 How It Works

PrepWise AI follows a Retrieval-Augmented Generation (RAG) pipeline.

1. **PDF Upload:** The user uploads a PDF document.
2. **Text Extraction:** PyMuPDF extracts document text. OCR is used when a page does not contain extractable text.
3. **Text Chunking:** The extracted content is divided into smaller chunks using Recursive Character Text Splitting.
4. **Embedding Generation:** Sentence Transformers converts text chunks into numerical embeddings.
5. **Vector Storage:** FAISS stores the embeddings and enables efficient similarity search.
6. **Query Processing:** The user's question is rewritten when necessary to improve retrieval.
7. **Retrieval:** FAISS retrieves the most relevant document chunks.
8. **Answer Generation:** Groq LLM generates a contextual response using the retrieved information.
9. **Streaming:** The answer is streamed to the user through the Streamlit interface.

## 🏗️ Architecture

```text
                User
                  |
                  v
          Streamlit Frontend
                  |
                  v
             PDF Upload
                  |
                  v
          PDF Text Extraction
          (PyMuPDF + OCR)
                  |
                  v
             Text Chunking
                  |
                  v
          Embedding Generation
       (all-MiniLM-L6-v2)
                  |
                  v
             FAISS Index
                  |
                  |
        User asks a question
                  |
                  v
            Query Rewriting
                  |
                  v
          Semantic Retrieval
                  |
                  v
          Relevant Text Chunks
                  |
                  v
           Groq LLM (RAG)
                  |
                  v
          Streaming Response
                  |
                  v
                User
```

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM Framework | LangChain |
| LLM Provider | Groq |
| Language Model | openai/gpt-oss-20b |
| Embedding Model | sentence-transformers/all-MiniLM-L6-v2 |
| Vector Database | FAISS |
| PDF Processing | PyMuPDF |
| OCR | Tesseract |
| Containerization | Docker |
| Deployment | Railway |

## 📂 Project Structure

```text
PrepWise-AI/
│
├── backend/
│   ├── models/
│   │   └── syllabus_schema.py
│   │
│   ├── rag/
│   │   ├── chunker.py
│   │   ├── embeddings.py
│   │   ├── generator.py
│   │   ├── pipeline.py
│   │   └── vector_store.py
│   │
│   ├── services/
│   │   ├── document_classifier.py
│   │   ├── pdf_processor.py
│   │   └── syllabus_analyzer.py
│   │
│   └── tests/
│
├── frontend/
│   └── app.py
│
├── data/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── packages.txt
├── .dockerignore
└── .gitignore
```

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.12
- Git
- Groq API Key
- Tesseract OCR
- Docker (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/Ankit0974/PrepWise-AI.git

cd PrepWise-AI
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate it:

**Linux / macOS**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Tesseract OCR

**Ubuntu / Debian**

```bash
sudo apt update
sudo apt install tesseract-ocr
```

### 5. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from the [Groq Console](https://console.groq.com/keys).

**Important:** Never commit your `.env` file or expose your API key publicly.

### 6. Run the Application

```bash
streamlit run frontend/app.py
```

Open your browser:

```text
http://localhost:8501
```

## 🐳 Run Using Docker

If you don't want to install Python dependencies manually, you can run PrepWise AI using the published Docker image.

**Docker Hub Image:**

`ankitroy01/prepwise-ai:latest`

### Option 1: Pull and Run

Pull the image:

```bash
docker pull ankitroy01/prepwise-ai:latest
```

Run the container:

```bash
docker run -d \
  --name prepwise-ai \
  -p 8501:8501 \
  -e PORT=8501 \
  -e GROQ_API_KEY=your_groq_api_key \
  ankitroy01/prepwise-ai:latest
```

Open:

```text
http://localhost:8501
```

### Option 2: Docker Compose

Clone the repository and configure your `.env` file with your Groq API key.

Start the application:

```bash
docker compose up -d --build
```

Stop the application:

```bash
docker compose down
```

## 🔑 API Configuration

PrepWise AI uses Groq API for LLM inference.

You need a valid Groq API key to generate answers.

The API key must be supplied through the `GROQ_API_KEY` environment variable.

The Docker image does not include your personal API key.

## 📌 Future Improvements

- Improve retrieval accuracy and document understanding.
- Support additional document formats.
- Improve handling of tables and complex PDF layouts.
- Add document summarization capabilities.
- Enhance source attribution and answer verification.
- Improve conversation management.

## 👨‍💻 Author

**Ankit Roy**

B.Tech – Artificial Intelligence and Data Science

Poornima University

- **GitHub:** [Ankit0974](https://github.com/Ankit0974)
- **Project Repository:** [PrepWise AI](https://github.com/Ankit0974/PrepWise-AI)
- **Docker Hub:** [ankitroy01/prepwise-ai](https://hub.docker.com/r/ankitroy01/prepwise-ai)

---

⭐ If you find this project useful, consider giving it a star!
