# Multimodal RAG Application: Architecture & Flow

## 1. Project Overview
This project is a **Multimodal Retrieval-Augmented Generation (RAG)** system. Traditional RAG systems only deal with text, but this application allows users to upload PDF documents *and* images. Users can ask questions about their PDFs, and optionally provide an image in their query. The AI uses the uploaded documents as context and can visually analyze the image to generate a highly accurate, context-aware response.

---

## 2. Technical Stack (Tools Used & Why)

### Backend Services
*   **FastAPI (Python):** 
    *   *Why?* It is an extremely fast, lightweight, and modern API framework for Python. It provides native asynchronous (`async/await`) support, which is perfect for I/O-bound tasks like calling external LLM APIs and processing files.
*   **LangChain:** 
    *   *Why?* The industry-standard framework for building LLM applications. It provides ready-to-use, robust abstractions for Document Loading (`PyPDFLoader`), Text Splitting (`RecursiveCharacterTextSplitter`), and Vector Stores (`Chroma`), drastically reducing boilerplate code.
*   **ChromaDB:** 
    *   *Why?* An open-source, lightweight vector database that runs locally (persisted to `./chroma_db`). It allows fast semantic search without the operational overhead of setting up and paying for an external database server like Pinecone or Weaviate.
*   **Google Gemini (`gemini-2.5-flash` & `gemini-embedding-001`):** 
    *   *Why?* Gemini models are natively multimodal. They can process text and images simultaneously, which is essential for this application. The `flash` model provides near-instant inference speeds, while the embeddings model provides high-quality dense vector representations for the PDF text chunks.

### Frontend Interface
*   **Next.js (React 19):** 
    *   *Why?* A powerful React framework that handles routing, server-side rendering, and optimized production builds out-of-the-box. It provides a robust and scalable foundation for modern web apps.
*   **Tailwind CSS & Framer Motion:** 
    *   *Why?* Tailwind allows for rapid styling using utility classes, making it easy to create a responsive and modern UI without context-switching between CSS and JS files. Framer Motion provides smooth, physics-based animations to create a premium user experience.
*   **Axios:** 
    *   *Why?* A promise-based HTTP client that simplifies making API requests from the frontend to our FastAPI backend.
*   **Lucide React:** 
    *   *Why?* A library of lightweight, customizable SVG icons that seamlessly integrate with React and Tailwind.

---

## 3. Project Flow (Request-Response Lifecycle)

The application has two primary pipelines: **Ingestion** (uploading data) and **Retrieval/Generation** (asking questions).

### A. Document Upload Flow (Ingestion Pipeline)
1.  **User Action:** The user uploads a PDF document via the Next.js frontend interface.
2.  **API Call:** The frontend sends a `POST /upload` request (using `multipart/form-data`) to the FastAPI backend.
3.  **Storage & Loading:** The backend saves the file locally in the `/uploads` directory. Langchain's `PyPDFLoader` reads the file and extracts its raw text content.
4.  **Chunking:** The extracted text is passed to a `RecursiveCharacterTextSplitter`. It breaks the document into smaller chunks (1000 characters with a 200-character overlap). The overlap ensures that sentences or context aren't harshly cut off between chunks.
5.  **Embedding & Indexing:** The chunks are passed to Google's `gemini-embedding-001` model to generate mathematical vector representations (embeddings). These embeddings, along with the original text chunks, are stored in the local **ChromaDB** vector database.

### B. Chat / Query Flow (Retrieval & Generation Pipeline)
1.  **User Action:** The user types a question in the chat interface. Optionally, the user can attach an image.
2.  **API Call:** The frontend converts the image to a Base64 string (if provided) and sends a `POST /ask` request with the `query` and `image` JSON payload to the backend.
3.  **Retrieval:** The backend queries ChromaDB. It uses the embedding model to vectorize the user's text question and performs a semantic similarity search (K-Nearest Neighbors) to retrieve the top 4 most relevant text chunks from the previously uploaded PDFs.
4.  **Prompt Assembly:** The backend combines the user's question, the retrieved context chunks, and the image into a single `HumanMessage` prompt. It explicitly instructs the LLM to only answer based on the provided context.
5.  **Generation:** The prompt is sent to `ChatGoogleGenerativeAI (gemini-2.5-flash)`. The LLM synthesizes an answer based strictly on the retrieved text context and the visual features of the image.
6.  **Response:** The generated text answer is returned to the frontend and displayed to the user in the chat window.

---

## 4. Interview-Ready Explanation

*If an interviewer asks:* **"Walk me through the architecture of your Multimodal App."**

**You should respond:**

> "I built a Multimodal RAG (Retrieval-Augmented Generation) application that allows users to interact with their PDF documents and images simultaneously. 
> 
> For the client side, I built a highly responsive and animated UI using **Next.js, Tailwind CSS, and Framer Motion**. 
> 
> The backend is a microservice built with **FastAPI and Python**. The core intelligence pipeline is powered by **LangChain** and **Google's Gemini models**. 
> 
> The architecture is split into two phases: Ingestion and Retrieval. 
> During **Ingestion**, when a user uploads a PDF, the backend extracts the text, chunks it using a sliding window approach, and generates embeddings using Google's embedding model. These embeddings are stored in a local **ChromaDB** vector store.
> 
> During **Retrieval**, when a user asks a question—which can include an uploaded image—the backend vectorizes the question and retrieves the most semantically relevant text chunks from ChromaDB. It then constructs a multimodal prompt containing the text context, the user's query, and the Base64-encoded image. This prompt is fed into **Gemini 2.5 Flash**, which acts as the generator. Because Gemini is natively multimodal, it understands both the document's text context and the provided image, resulting in a highly accurate, context-aware response.
> 
> This architecture provides a fast, cost-effective, and highly accurate retrieval-augmented generation pipeline."
