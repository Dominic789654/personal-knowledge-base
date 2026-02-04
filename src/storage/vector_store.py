"""Vector store for document embeddings and similarity search."""

import os
from typing import List, Dict, Any, Optional
from pathlib import Path
import pickle


class VectorStore:
    """Simple vector store with embeddings and similarity search."""

    def __init__(self, persist_directory: str = './data/vectordb'):
        """Initialize vector store.

        Args:
            persist_directory: Directory to persist the vector store
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        self.documents: List[Dict[str, Any]] = []
        self.embeddings: List[List[float]] = []
        self.embedding_model = None

        # Try to load existing store
        self._load()

    def _load_embedding_model(self):
        """Load the sentence transformer model."""
        if self.embedding_model is not None:
            return

        try:
            from sentence_transformers import SentenceTransformer
            print("Loading embedding model...")
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("Embedding model loaded!")
        except ImportError:
            print("Warning: sentence-transformers not installed. Run: pip install sentence-transformers")
            raise

    def _load(self):
        """Load existing vector store from disk."""
        docs_path = self.persist_directory / 'documents.pkl'
        embs_path = self.persist_directory / 'embeddings.pkl'

        if docs_path.exists() and embs_path.exists():
            with open(docs_path, 'rb') as f:
                self.documents = pickle.load(f)
            with open(embs_path, 'rb') as f:
                self.embeddings = pickle.load(f)
            print(f"Loaded {len(self.documents)} documents from vector store")

    def _save(self):
        """Save vector store to disk."""
        docs_path = self.persist_directory / 'documents.pkl'
        embs_path = self.persist_directory / 'embeddings.pkl'

        with open(docs_path, 'wb') as f:
            pickle.dump(self.documents, f)
        with open(embs_path, 'wb') as f:
            pickle.dump(self.embeddings, f)

    def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        """Add documents to the vector store.

        Args:
            documents: List of documents with 'content' and 'metadata' keys
        """
        if not documents:
            return

        # Ensure embedding model is loaded
        self._load_embedding_model()

        print(f"Generating embeddings for {len(documents)} documents...")

        for doc in documents:
            content = doc.get('content', '')
            metadata = doc.get('metadata', {})

            # Generate embedding
            embedding = self.embedding_model.encode(content).tolist()

            # Add chunks if available
            chunks = doc.get('chunks', [])
            if chunks:
                for i, chunk in enumerate(chunks):
                    chunk_embedding = self.embedding_model.encode(chunk).tolist()
                    chunk_metadata = metadata.copy()
                    chunk_metadata['chunk_id'] = i

                    self.documents.append({
                        'content': chunk,
                        'metadata': chunk_metadata
                    })
                    self.embeddings.append(chunk_embedding)
            else:
                # Add whole document
                self.documents.append({
                    'content': content,
                    'metadata': metadata
                })
                self.embeddings.append(embedding)

        # Save to disk
        self._save()
        print(f"Added {len(documents)} documents to vector store")

    def search(
        self,
        query: str,
        top_k: int = 5,
        score_threshold: float = 0.0
    ) -> List[Dict[str, Any]]:
        """Search for similar documents.

        Args:
            query: Search query
            top_k: Number of results to return
            score_threshold: Minimum similarity score (0-1)

        Returns:
            List of documents with similarity scores
        """
        if not self.documents:
            return []

        # Ensure embedding model is loaded
        self._load_embedding_model()

        # Generate query embedding
        query_embedding = self.embedding_model.encode(query)

        # Calculate similarities
        import numpy as np
        scores = self._cosine_similarity(query_embedding, self.embeddings)

        # Sort by score
        sorted_indices = np.argsort(scores)[::-1]

        # Filter by threshold and get top_k
        results = []
        for idx in sorted_indices[:top_k]:
            score = float(scores[idx])
            if score >= score_threshold:
                results.append({
                    'content': self.documents[idx]['content'],
                    'metadata': self.documents[idx]['metadata'],
                    'score': score
                })

        return results

    def _cosine_similarity(self, query_vector: List[float], doc_vectors: List[List[float]]) -> List[float]:
        """Calculate cosine similarity between query and all documents.

        Args:
            query_vector: Query embedding vector
            doc_vectors: List of document embedding vectors

        Returns:
            List of similarity scores
        """
        import numpy as np

        query = np.array(query_vector)
        docs = np.array(doc_vectors)

        # Cosine similarity: dot product of normalized vectors
        query_norm = query / (np.linalg.norm(query) + 1e-9)
        doc_norms = docs / (np.linalg.norm(docs, axis=1, keepdims=True) + 1e-9)

        similarities = np.dot(doc_norms, query_norm)
        return similarities.tolist()

    def delete(self) -> None:
        """Delete all documents from the vector store."""
        self.documents = []
        self.embeddings = []
        self._save()

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store.

        Returns:
            Dictionary with statistics
        """
        # Count documents by type
        type_counts = {}
        for doc in self.documents:
            doc_type = doc['metadata'].get('type', 'unknown')
            type_counts[doc_type] = type_counts.get(doc_type, 0) + 1

        return {
            'total_documents': len(self.documents),
            'total_embeddings': len(self.embeddings),
            'types': type_counts,
            'persist_directory': str(self.persist_directory)
        }
