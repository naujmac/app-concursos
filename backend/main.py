from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import os
from scraper import get_open_concursos, get_concurso_details, get_provas_anteriores

app = FastAPI(title="Concursos API")

# Configure CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConcursoURL(BaseModel):
    url: str

class DownloadRequest(BaseModel):
    url: str
    filename: str

@app.get("/")
def read_root():
    return {"message": "Concursos API is running"}

@app.get("/api/concursos")
def fetch_concursos():
    try:
        concursos = get_open_concursos()
        return {"concursos": concursos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/concurso-details")
def fetch_concurso_details(request: ConcursoURL):
    try:
        details = get_concurso_details(request.url)
        return details
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/search")
def search_concursos(q: str):
    try:
        # Search open ones
        all_open = get_open_concursos()
        # Filter open ones by query
        query_lower = q.lower()
        matched_open = [c for c in all_open if query_lower in c['title'].lower()]
        
        # Search past exams
        past_exams = get_provas_anteriores(q)
        
        return {
            "open": matched_open,
            "provas": past_exams
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/download")
def download_pdf(request: DownloadRequest):
    """Faz o download de um PDF do edital/prova e salva localmente"""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(request.url, headers=headers, stream=True)
        
        if response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to download file")
            
        downloads_dir = os.path.join(os.path.dirname(__file__), "downloads")
        os.makedirs(downloads_dir, exist_ok=True)
        
        # Simple sanitize filename
        safe_filename = "".join([c for c in request.filename if c.isalpha() or c.isdigit() or c==' ']).rstrip()
        filepath = os.path.join(downloads_dir, f"{safe_filename}.pdf")
        
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                
        return {"message": "Download completed", "filepath": filepath}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
