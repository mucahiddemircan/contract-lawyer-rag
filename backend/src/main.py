from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .api_models import QuestionRequest, AnswerResponse
from .rag_engine import RAGEngine
import os

app = FastAPI(title="Sözleşme Avukatı RAG API")

# CORS ayarları - React frontend'in erişebilmesi için
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Geliştirme aşamasında her şeye izin veriyoruz
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# RAG Motorunu başlat
# Veri yollarını backend kök dizinine göre ayarlıyoruz
engine = RAGEngine(
    index_path=os.path.join(os.path.dirname(__file__), "..", "data", "contract_index.faiss"),
    chunks_path=os.path.join(os.path.dirname(__file__), "..", "data", "contract_chunks.pkl")
)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Sözleşme Avukatı RAG API çalışıyor"}

@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):
    try:
        answer, context = engine.get_answer(request.question, request.history)
        return AnswerResponse(answer=answer, context_used=context)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
