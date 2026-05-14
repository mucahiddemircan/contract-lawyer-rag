# Contract Lawyer RAG

Contract Lawyer RAG is a specialized Retrieval-Augmented Generation (RAG) system designed to analyze legal documents and answer user queries based on provided contract context. The system leverages Google Gemini 1.5 Flash for language processing and FAISS for efficient vector similarity search.

## Features

- Context-aware contract analysis using Gemini 1.5 Flash.
- Efficient document retrieval using FAISS vector database.
- Support for multi-turn conversations with contextual memory.
- Localized interface and system prompts for Turkish language support.
- Decoupled FastAPI backend and React frontend architecture.

## Architecture

The system consists of two main components:
1. **Backend**: A FastAPI application that handles document processing, embedding generation, and interaction with the Gemini API.
2. **Frontend**: A React application built with Vite, providing a modern chat interface for interacting with the RAG engine.

## Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- Google Gemini API Key
- `uv` package manager (recommended for backend)

## Installation

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

3. Configure environment variables:
   Create a `.env` file in the `backend` directory and add your Gemini API key:
   ```text
   GEMINI_API_KEY=your_api_key_here
   ```

4. Start the backend server:
   ```bash
   uv run uvicorn src.main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

## Data Preparation

To index a new contract:
1. Place the PDF file in the `backend/data/` directory.
2. Update the file path in `backend/src/build_vector_db.py`.
3. Run the indexing script:
   ```bash
   cd backend
   uv run python src/build_vector_db.py
   ```

## Security

Ensure that the `.env` file is never committed to version control. The project includes a pre-configured `.gitignore` file that excludes environment files and local dependency directories.

## Developer

Developed by Mucahid Demircan.
