import os
import fitz # PyMuPDF
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import pickle

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def chunk_text(text, max_length=500):
    chunks = []
    current = ""
    for line in text.split("\n"):
        if len(current) + len(line) < max_length:
            current += " " + line.strip()
        else:
            chunks.append(current.strip())
            current = line.strip()
    if current:
        chunks.append(current.strip())
    return chunks

if __name__ == "__main__":
    # Yolları src klasörüne göre ayarlıyoruz (üst dizindeki data klasörü)
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    os.makedirs(data_dir, exist_ok=True)
    pdf_file_path = os.path.join(data_dir, "demircan_tech_contract.pdf")
    
    if not os.path.exists(pdf_file_path):
        print(f"HATA: {pdf_file_path} bulunamadı!")
        exit(1)

    print("PDF okunuyor...")
    text = extract_text_from_pdf(pdf_file_path)
    chunks = chunk_text(text, max_length=500)
    
    print("Embedding'ler oluşturuluyor (Bu biraz sürebilir)...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(chunks)
    
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings))
    
    faiss.write_index(index, os.path.join(data_dir, "contract_index.faiss"))
    with open(os.path.join(data_dir, "contract_chunks.pkl"), "wb") as f:
        pickle.dump(chunks, f)
        
    print(f"Faiss index ve chunklar başarıyla {data_dir} klasörüne kaydedildi!")
