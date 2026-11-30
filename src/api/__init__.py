
"""API REST de WebCognitive Engine."""

import chromadb
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.rag.pipeline import answer_question
from src.vectorstore.store import (
    COLLECTION_NAME,
    DB_PATH,
    build_vector_store,
)

app = FastAPI(
    title="WebCognitive Engine API",
    description=(
        "API locale de recherche documentaire, "
        "d'indexation vectorielle et de génération RAG."
    ),
    version="1.0.0",
)


# --------------------------------------------------
# Modèle de données pour le chat RAG
# --------------------------------------------------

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


# --------------------------------------------------
# Route d'accueil
# --------------------------------------------------

@app.get("/", tags=["Général"])
def home():
    """Vérifie que l'API répond."""
    return {
        "status": "online",
        "message": "WebCognitive Engine API fonctionne.",
        "docs": "/docs",
    }


# --------------------------------------------------
# Vérification de la base vectorielle
# --------------------------------------------------

@app.get("/health", tags=["Général"])
def health():
    """Vérifie la disponibilité de ChromaDB."""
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


# --------------------------------------------------
# Indexation des documents
# --------------------------------------------------

@app.post("/index", tags=["Indexation"])
def index_documents():
    """Construit ou actualise la base vectorielle."""
    try:
        return build_vector_store()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Échec de l'indexation : {exc}",
        ) from exc


# --------------------------------------------------
# Chat sémantique avec le pipeline RAG local
# --------------------------------------------------

@app.post("/chat", tags=["RAG"])
def chat(request: ChatRequest):
    """Répond à une question à partir des documents indexés."""
    try:
        return answer_question(
            question=request.question,
            top_k=request.top_k,
        )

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
