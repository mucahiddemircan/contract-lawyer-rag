import os
import pickle
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Embedding (Vektör) Modeli
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Gemini Client Kurulumu
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY bulunamadı!")

client = genai.Client(api_key=api_key)

class RAGEngine:
    def __init__(self, index_path="data/contract_index.faiss", chunks_path="data/contract_chunks.pkl"):
        try:
            self.index = faiss.read_index(index_path)
            with open(chunks_path, "rb") as f:
                self.chunks = pickle.load(f)
        except Exception as e:
            print(f"UYARI: Veritabanı yüklenemedi: {e}")
            self.index = None
            self.chunks = []

    def get_answer(self, user_question: str, chat_history: list):
        if not self.index:
            return "Veritabanı hazır değil.", []

        # 1. Soruyu Geçmişe Göre Yeniden Düzenleme (Contextualization) - Türkçe Prompt
        search_query = user_question
        if chat_history:
            history_summary = "\n".join([f"{m.role}: {m.content}" for m in chat_history[-3:]])
            rewrite_prompt = f"Aşağıdaki konuşma geçmişine dayanarak:\n{history_summary}\n\nKullanıcının son sorusunu bağımsız bir arama sorgusu olacak şekilde Türkçe olarak yeniden yaz: {user_question}\nBağımsız Sorgu:"
            
            try:
                rewrite_res = client.models.generate_content(
                    model='gemini-1.5-flash',
                    contents=rewrite_prompt
                )
                search_query = rewrite_res.text.strip()
            except:
                search_query = user_question

        # 2. Vektör Arama
        question_embedding = embedding_model.encode([search_query])
        k = 3
        distances, indices = self.index.search(np.array(question_embedding), k)
        retrieved_chunks = [self.chunks[i] for i in indices[0]]
        context = "\n ---- \n".join(retrieved_chunks)
        
        # 3. Final Prompt ve Cevap - Türkçe Sistem Mesajı
        prompt = f"""
        Sen Demircan Tech tarafından geliştirilmiş, uzman bir kurumsal yapay zeka asistanısın. 
        Aşağıdaki sözleşme metnine (bağlama) dayanarak kullanıcının sorusunu cevapla.
        
        ÖNEMLİ KURALLAR:
        1. Cevabını HER ZAMAN Türkçe ver.
        2. Sadece sana verilen bağlamdaki bilgileri kullan. Eğer bilgi orada yoksa "Sözleşmede bu konuda bir bilgi bulamadım" de.
        3. Konuşma geçmişini kullanarak "o", "bu", "tazminat miktarı" gibi referansları anla.
        4. Bağlam İngilizce olsa bile sen Türkçe açıkla.

        Bağlam (Sözleşme Metni): 
        {context}

        Kullanıcının Sorusu:
        {user_question}

        Cevap:
        """
        
        try:
            contents = []
            for msg in chat_history:
                contents.append(types.Content(role=msg.role, parts=[types.Part(text=msg.content)]))
            contents.append(types.Content(role="user", parts=[types.Part(text=prompt)]))

            response = client.models.generate_content(
                model='gemini-1.5-flash',
                contents=contents,
                config=types.GenerateContentConfig(temperature=0.2)
            )
            answer_text = response.text.strip()
        except Exception as e:
            answer_text = f"Bir hata oluştu: {str(e)}"
        
        return answer_text, retrieved_chunks
