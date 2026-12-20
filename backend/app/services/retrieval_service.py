
from pathlib import Path
from fastapi import HTTPException

from app.services.project_service import get_project
from app.core.config import EXTRACTED_PATH

from app.retrieval.chunker import chunk_project
from app.retrieval.embedding_service import (
    generate_embeddings,
    generate_query_embedding,
)
from app.retrieval.vector_store import (
    store_chunks,
    search_chunks,
)


def index_project(project_id: str) -> dict:
    """
    Chunk a project, generate embeddings,
    and store them in ChromaDB.
    """

    metadata = get_project(project_id)
    project_root = Path(metadata["extracted_path"]).resolve()

    if not project_root.is_relative_to(EXTRACTED_PATH.resolve()):
        raise HTTPException(
            status_code=400,
            detail="Invalid project storage path."
        )

    if not project_root.exists():
        raise HTTPException(
            status_code=404,
            detail="Project directory not found."
        )

    chunks = chunk_project(project_root)

    if chunks:
        embeddings = generate_embeddings([
            chunk["content"] for chunk in chunks
        ])
    else:
        embeddings = []

    result = store_chunks(
        project_id=project_id,
        chunks=chunks,
        embeddings=embeddings,
    )

    return {
        "project_id": project_id,
        "indexing_status": "completed",
        "total_chunks": len(chunks),
        **result,
    }


def retrieve_code(
    project_id: str,
    query: str,
    top_k: int = 5,
) -> dict:
    """
    Retrieve code chunks semantically related to a query.
    """

    get_project(project_id)

    if not query.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty."
        )

    query_embedding = generate_query_embedding(query)

    results = search_chunks(
        project_id=project_id,
        query_embedding=query_embedding,
        top_k=top_k,
    )

    return {
        "project_id": project_id,
        "query": query,
        "total_results": len(results),
        "results": results,
    }
