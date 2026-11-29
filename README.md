# College Bus RAG Chatbot

A Retrieval-Augmented Generation (RAG) based chatbot designed to provide college bus-related information through natural language conversations.

The chatbot uses college bus data to retrieve relevant information and generate context-aware responses, making it easier for students to access bus routes, schedules, and other transportation details.

##  Features

- **AI-Powered Chatbot:** Ask college bus-related questions using natural language.
- **Retrieval-Augmented Generation (RAG):** Generates responses using retrieved information from the available bus data.
- **Semantic Search:** Retrieves relevant information using vector embeddings.
- **Vector Database:** Stores and retrieves document embeddings using ChromaDB.
- **LLM Integration:** Uses Groq API for response generation.
- **Context-Aware Responses:** Uses retrieved context to answer user queries.

##  Tech Stack

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- FastAPI
- Uvicorn

### RAG Framework
- LangChain
- LangChain Core
- LangChain Community
- LangChain Chroma

### Large Language Model (LLM)
- **Provider:** Groq
- **Integration:** LangChain Groq
- **Model:** `openai/gpt-oss-20b`
- **Temperature:** 0

### Embedding Model
- Sentence Transformers
- Hugging Face
- **Model:** `sentence-transformers/all-MiniLM-L6-v2`

### Vector Database
- ChromaDB

### Environment Management
- python-dotenv

##  RAG Architecture

The chatbot follows a Retrieval-Augmented Generation workflow:

1. **Data Processing:** College bus information is processed for retrieval.
2. **Embedding Generation:** Sentence Transformers converts text into vector embeddings.
3. **Vector Storage:** ChromaDB stores the embeddings.
4. **User Query:** The user asks a question through the chatbot interface.
5. **Retrieval:** LangChain retrieves relevant information from ChromaDB.
6. **Response Generation:** The retrieved context is passed to the Groq LLM.
7. **Final Response:** The chatbot generates a context-aware answer.

##  Project Structure

```text
college-bus-rag-chatbot/
│
├── app/
│   └── Backend application files
│
├── frontend/
│   └── HTML, CSS and JavaScript files
│
├── requirements.txt
├── .gitignore
└── README.md
```

##  Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/KaviaShakthi/college-bus-rag-chatbot.git
```

### 2. Navigate to the project directory

```bash
cd college-bus-rag-chatbot
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file and configure the required API credentials.

Keep API keys private. Do not upload your `.env` file to GitHub.

##  Project Objective

The objective of this project is to simplify access to college transportation information through an AI-powered conversational interface.

Instead of manually searching through bus information, students can interact with the chatbot and retrieve relevant information through natural language queries.

##  Future Enhancements

- Improve retrieval accuracy.
- Enhance conversational capabilities.
- Expand transportation information coverage.
- Improve the chatbot user interface.
- Add additional features for student convenience.

## Author

**Kavia Shakthi S**

GitHub: [KaviaShakthi](https://github.com/KaviaShakthi)

---

If you find this project interesting, consider giving the repository a star!