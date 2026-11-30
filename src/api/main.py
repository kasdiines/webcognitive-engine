"""API REST de WebCognitive Engine."""
import json
from pathlib import Path
import chromadb
import requests
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.vectorstore.store import (
    COLLECTION_NAME,
    DB_PATH,
    build_vector_store,
)
from src.rag.pipeline import answer_question


app = FastAPI(
    title="WebCognitive Engine API",
    description=(
        "API locale d'indexation documentaire, "
        "de recherche sémantique et de génération RAG."
    ),
    version="1.0.0",
)

# Chemins du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"
ANALYTICS_PAGE = FRONTEND_DIR / "analytics.html"
ANALYTICS_DATA = PROJECT_ROOT / "data" / "analytics" / "analytics_data.json"


# ==================================================
# Modèle de données pour le chat
# ==================================================

class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Question à poser au moteur RAG",
    )
    top_k: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Nombre de passages à récupérer",
    )


# ==================================================
# Route 1 : Accueil
# ==================================================

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/app/")


# ==================================================
# Route 2 : Santé de la base vectorielle
# ==================================================

@app.get("/health", tags=["Général"])
def health():
    """Vérifie que ChromaDB est accessible."""
    try:
        client = chromadb.PersistentClient(path=str(DB_PATH))
        collection = client.get_collection(name=COLLECTION_NAME)

        return {
            "status": "healthy",
            "database": "ChromaDB",
            "collection": COLLECTION_NAME,
            "segments": collection.count(),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Base vectorielle indisponible : {exc}",
        ) from exc


# ==================================================
# Route 3 : Indexation des documents
# ==================================================

@app.post("/index", tags=["Indexation"])
def index_documents():
    """Lance l'indexation des documents et de leurs vecteurs."""
    try:
        return build_vector_store()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Échec de l'indexation : {exc}",
        ) from exc


# ==================================================
# Route 4 : Chat RAG
# ==================================================

@app.post("/chat", tags=["RAG"])
def chat(request: ChatRequest):
    """Répond à une question à partir des documents indexés."""
    try:
        result = answer_question(
            question=request.question,
            top_k=request.top_k,
        )
        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Erreur de communication avec Ollama : {exc}",
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur du pipeline RAG : {exc}",
        ) from exc


# ==================================================
# Étape 7 : tableau de bord analytique
# ==================================================

@app.get("/analytics", tags=["Analyse exploratoire"], include_in_schema=False)
def analytics_dashboard():
    """Affiche le tableau de bord analytique du corpus."""
    if not ANALYTICS_PAGE.exists():
        raise HTTPException(
            status_code=404,
            detail="Le fichier frontend/analytics.html est introuvable.",
        )

    return FileResponse(path=str(ANALYTICS_PAGE), media_type="text/html")


@app.get("/analytics/data", tags=["Analyse exploratoire"])
def analytics_data():
    """Renvoie les statistiques du corpus calculées par analyze_corpus.py."""
    if not ANALYTICS_DATA.exists():
        raise HTTPException(
            status_code=404,
            detail=(
                "Statistiques introuvables. "
                "Lance d'abord : python analyze_corpus.py --figures"
            ),
        )

    return JSONResponse(json.loads(ANALYTICS_DATA.read_text(encoding="utf-8")))


# ==================================================
# Fichiers statiques du frontend
# (à placer en dernier, après toutes les routes)
# ==================================================

app.mount(
    "/app",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend",
)