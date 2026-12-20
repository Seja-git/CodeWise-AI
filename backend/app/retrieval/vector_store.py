
import chromadb

from app.core.config import VECTOR_DB_PATH


def get_chroma_client(project_id: str):
    """
    Create a persistent ChromaDB client for a project.
    """

    safe_id = project_id.replace("-", "_")
    database_path = VECTOR_DB_PATH / safe_id

    database_path.mkdir(parents=True, exist_ok=True)

    return chromadb.PersistentClient(
        path=str(database_path)
    )


def get_collection(project_id: str):
    client = get_chroma_client(project_id)

    collection_name = (
        "project_" + project_id.replace("-", "_")
    )

    return client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )


def store_chunks(
    project_id: str,
    chunks: list[dict],
    embeddings: list[list[float]],
):
    client = get_chroma_client(project_id)

    collection_name = (
        "project_" + project_id.replace("-", "_")
    )

    # Re-indexing replaces the previous index.
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass

    collection = client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    if not chunks:
        return {
            "stored_chunks": 0,
            "collection": collection_name,
        }

    collection.add(
        ids=[chunk["id"] for chunk in chunks],
        documents=[chunk["content"] for chunk in chunks],
        embeddings=embeddings,
        metadatas=[
            {
                "file_path": chunk["file_path"],
                "start_line": chunk["start_line"],
                "end_line": chunk["end_line"],
                "language": chunk["language"],
                "chunk_index": chunk["chunk_index"],
            }
            for chunk in chunks
        ],
    )

    return {
        "stored_chunks": len(chunks),
        "collection": collection_name,
    }


def search_chunks(
    project_id: str,
    query_embedding: list[float],
    top_k: int = 5,
):
    collection = get_collection(project_id)

    if collection.count() == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    matches = []

    for index, document in enumerate(results["documents"][0]):
        matches.append({
            "content": document,
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index],
        })

    return matches
