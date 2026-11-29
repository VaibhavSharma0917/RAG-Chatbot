# RAG Chatbot – Document-Based AI Assistant

A Retrieval-Augmented Generation (RAG) chatbot that answers questions using information retrieved from documents. It combines semantic search, vector embeddings, document retrieval, Cross-Encoder reranking, and Google Gemini to generate context-aware responses.

---

## Overview

This project implements a Retrieval-Augmented Generation (RAG) chatbot that allows users to interact with information contained in a PDF document through natural-language questions.

Instead of relying entirely on an LLM's pretrained knowledge, the chatbot retrieves relevant passages from the document, evaluates their relevance, and uses the retrieved information as context for generating answers.

The system integrates **ChromaDB** for persistent vector storage, **Sentence Transformers** for embedding generation, a **Cross-Encoder** for reranking retrieved passages, and **Google Gemini 2.5 Flash** for response generation.

The application is developed using Streamlit and currently works with a predefined PDF knowledge source.

---

## Features

- Document-based question answering
- Semantic search using vector embeddings
- PDF text extraction
- Recursive text chunking with overlap
- Persistent vector storage using ChromaDB
- Two-stage retrieval pipeline
- Cross-Encoder-based reranking
- Context-aware response generation using Google Gemini
- Source page metadata for retrieved document passages
- Interactive chatbot interface built with Streamlit
- Context-grounded responses to reduce hallucinations

---

## System Architecture

```mermaid
flowchart TD
    A[PDF Document] --> B[Text Extraction]
    B --> C[Recursive Text Chunking]
    C --> D[Embedding Generation]
    D --> E[(ChromaDB Vector Store)]

    F[User Query] --> G[Query Embedding]
    G --> H[Semantic Retrieval]
    H --> E

    E --> I[Retrieve Top 10 Chunks]
    I --> J[Cross-Encoder Reranking]
    J --> K[Select Top 3 Chunks]
    K --> L[Context Construction]
    L --> M[Gemini 2.5 Flash]
    M --> N[Generated Answer]
```

---

## RAG Pipeline

The chatbot follows a multi-stage Retrieval-Augmented Generation pipeline.

### 1. Document Loading

The source PDF is loaded and processed using PDF extraction utilities. Text and page information are extracted to preserve document context and source references.

### 2. Text Chunking

The extracted text is divided into smaller overlapping chunks using `RecursiveCharacterTextSplitter`.

| Parameter | Value |
|---|---|
| Chunk Size | 500 characters |
| Chunk Overlap | 50 characters |
| Chunking Strategy | Recursive Character Splitting |

Chunking enables the system to retrieve smaller and more focused sections of the document instead of processing the entire PDF at once.

### 3. Embedding Generation

Each document chunk is converted into a dense vector representation using the Sentence Transformer model:

`sentence-transformers/all-MiniLM-L6-v2`

These embeddings capture semantic information and allow the system to retrieve relevant content even when the wording of a query differs from the original document.

### 4. Vector Database Storage

The generated embeddings and corresponding document chunks are stored in **ChromaDB**.

The vector database uses persistent storage, allowing indexed document data to remain available across application restarts.

| Parameter | Value |
|---|---|
| Vector Database | ChromaDB |
| Collection Name | `rag_collection` |
| Embedding Dimension | 384 |

### 5. Semantic Retrieval

When a user submits a question, the query is converted into an embedding and compared with stored document embeddings.

The system retrieves the **Top 10 candidate chunks** based on semantic relevance.

### 6. Cross-Encoder Reranking

The retrieved candidate chunks are passed to a Cross-Encoder model:

`cross-encoder/ms-marco-MiniLM-L-12-v2`

The Cross-Encoder evaluates the query and document passage together to produce relevance scores.

The candidate chunks are rescored and reordered according to their relevance to the user's query.

### 7. Context Selection

After reranking, the system selects the **Top 3 most relevant chunks**.

These passages are used to construct the context supplied to the language model.

### 8. Prompt Construction

The retrieved document passages are incorporated into the prompt along with the user's question.

The model is instructed to generate a response using the provided context, helping keep the answer relevant to the indexed document.

### 9. Response Generation

The final context and user query are passed to **Google Gemini 2.5 Flash**.

Gemini generates a natural-language response using the retrieved information and document metadata.

---

## Retrieval Strategy

The project uses a two-stage retrieval strategy to improve the relevance of retrieved information.

| Stage | Technique | Description |
|---|---|---|
| Stage 1 | Semantic Vector Retrieval | Retrieves 10 candidate chunks using embedding similarity |
| Stage 2 | Cross-Encoder Reranking | Re-evaluates and reorders candidate chunks |
| Final Selection | Top-3 Context Selection | Selects the 3 most relevant passages for generation |

This approach combines the efficiency of vector-based retrieval with the relevance-scoring capability of a Cross-Encoder.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application and pipeline implementation |
| Streamlit | Web interface and interactive chatbot |
| Google Gemini 2.5 Flash | Large Language Model for response generation |
| ChromaDB | Persistent vector storage and retrieval |
| Sentence Transformers | Embedding generation |
| MiniLM | Semantic representation of text |
| Cross-Encoder | Retrieved document reranking |
| LangChain | Text splitting and RAG integration utilities |
| PyPDF | PDF text extraction |

---

## Models Used

### Embedding Model

**Model:** `sentence-transformers/all-MiniLM-L6-v2`

Used to convert document chunks and queries into dense vector representations for semantic similarity search.

### Reranking Model

**Model:** `cross-encoder/ms-marco-MiniLM-L-12-v2`

Used to evaluate retrieved query-document pairs and reorder candidate chunks according to their relevance scores.

### Language Model

**Model:** Google Gemini 2.5 Flash

Used to generate context-aware natural-language answers based on the retrieved document passages.

---

## Project Structure

```text
RAG-Chatbot/
│
├── RAG_CHATBOT/
│   ├── streamlit_app.py
│   ├── rag_chatbot_pipeline.py
│   ├── lic.pdf
│   ├── rag_db/
│   └── .streamlit/
│
├── RAG_CHATBOT_Presentation.pdf
├── Running_Procedure.txt
├── README.md
└── .gitignore
```

---

## Installation and Setup

### Prerequisites

- Python 3.10+
- pip
- Google Gemini API key
- Internet connection for API access and initial model downloads

### 1. Clone the Repository

```bash
git clone https://github.com/VaibhavSharma0917/RAG-Chatbot.git
```

Navigate to the project directory:

```bash
cd RAG-Chatbot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install streamlit pypdf google-generativeai sentence-transformers langchain-text-splitters langchain-huggingface langchain-chroma langchain-core
```

---

## API Configuration

The application requires a Google Gemini API key.

### 1. Obtain an API Key

Generate your Gemini API key through Google AI Studio.

### 2. Configure Streamlit Secrets

Create the following file inside the application directory:

```text
RAG_CHATBOT/.streamlit/secrets.toml
```

Add your API key:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Replace `YOUR_GEMINI_API_KEY` with your actual API key.

> Never commit your API key, secrets file, or credentials to GitHub.

---

## Running the Application

Navigate to the application folder:

```bash
cd RAG_CHATBOT
```

Start the Streamlit application:

```bash
streamlit run streamlit_app.py
```

The application will be available locally at:

```text
http://localhost:8501
```

---

## Usage

1. Start the Streamlit application.
2. Open the chatbot in your browser.
3. Enter a question related to the indexed PDF document.
4. The system retrieves relevant document passages using semantic search.
5. Retrieved passages are reranked using the Cross-Encoder.
6. The top 3 passages are provided to Gemini.
7. Gemini generates a context-aware answer using the retrieved information.

---

## Current Knowledge Base

The current implementation uses a predefined PDF document.

| Property | Details |
|---|---|
| Source Document | LIC PDF |
| File Name | `lic.pdf` |
| Document Pages | 34 |
| Indexed Chunks | 207 |
| Chunk Size | 500 characters |
| Chunk Overlap | 50 characters |
| Initial Retrieval | Top 10 chunks |
| Final Context | Top 3 reranked chunks |

---

## Key Design Decisions

### Why Retrieval-Augmented Generation?

A traditional LLM generates answers primarily from its pretrained knowledge, which may be incomplete, outdated, or unrelated to a specific document.

RAG retrieves relevant information from an external knowledge source at query time and uses it to provide context to the LLM.

This helps the chatbot:

- Answer domain-specific questions
- Use information from the indexed document
- Reduce dependence on pretrained knowledge alone
- Improve contextual relevance
- Ground answers in retrieved information

### Why Vector Embeddings?

Traditional keyword search relies heavily on matching exact words.

Embedding-based retrieval represents text semantically, allowing the system to retrieve passages with similar meanings even when different words are used in the query and document.

### Why Cross-Encoder Reranking?

Vector search efficiently retrieves candidate passages, but the initial ranking may not always identify the most relevant context.

The Cross-Encoder performs a second-stage relevance evaluation on the query and candidate passages, helping prioritize the most useful information before generation.

### Why ChromaDB?

ChromaDB provides persistent vector storage and similarity search, allowing document embeddings to be stored and retrieved without regenerating the entire knowledge base every time the application runs.

---

## Limitations

- The current implementation is configured around a predefined PDF document.
- Dynamic document uploading is not currently implemented.
- Responses depend on the quality and coverage of the indexed document.
- Retrieval may fail to identify relevant passages when information is poorly represented in the document.
- The quality of generated responses depends on retrieval accuracy and the language model.
- Initial model downloads may require additional time and internet connectivity.
- Gemini API access requires a valid API key and internet connection.

---

## Future Improvements

- Support for dynamic PDF uploads
- Support for multiple document formats such as DOCX and TXT
- Multi-document knowledge-base management
- Chat history and conversational memory
- Improved source citation and reference visualization
- Hybrid retrieval combining keyword search and semantic search
- Retrieval evaluation and performance benchmarking
- Cloud deployment
- Improved user interface and document management features

---

## Learning Outcomes

Through the development of this project, the following concepts were explored and implemented:

- Retrieval-Augmented Generation (RAG)
- Natural Language Processing
- Semantic Search
- Text Chunking Strategies
- Vector Embeddings
- Vector Databases
- Similarity Search
- Cross-Encoder Reranking
- Context Construction
- LLM Integration
- Prompt Engineering
- Document-Based Question Answering

---

## Author

**Vaibhav Sharma**

---

## Acknowledgements

This project was developed as part of practical learning and exploration of Retrieval-Augmented Generation, Large Language Models, semantic retrieval, vector databases, and AI-powered document question-answering systems.

---

⭐ If you find this project interesting, consider giving the repository a star!
