"""RAG Retriever for finding relevant context and generating answers."""

from typing import List, Dict, Any, Optional
import os


class RAGRetriever:
    """Retrieval-Augmented Generation system."""

    def __init__(self, vector_store, top_k: int = 5, score_threshold: float = 0.0):
        """Initialize RAG retriever.

        Args:
            vector_store: VectorStore instance
            top_k: Number of documents to retrieve
            score_threshold: Minimum similarity score
        """
        self.vector_store = vector_store
        self.top_k = top_k
        self.score_threshold = score_threshold

    def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant documents for a query.

        Args:
            query: Search query

        Returns:
            List of relevant documents with scores
        """
        results = self.vector_store.search(
            query=query,
            top_k=self.top_k,
            score_threshold=self.score_threshold
        )
        return results

    def retrieve_with_context(self, query: str) -> Dict[str, Any]:
        """Retrieve relevant documents and build context.

        Args:
            query: Search query

        Returns:
            Dictionary with results and formatted context
        """
        results = self.retrieve(query)

        # Build context string
        context_parts = []
        for i, result in enumerate(results, 1):
            source = result['metadata'].get('source', 'Unknown')
            doc_type = result['metadata'].get('type', 'unknown')
            score = result['score']

            context_parts.append(f"[Source {i}] {source} (score: {score:.3f}, type: {doc_type})")
            context_parts.append(result['content'])
            context_parts.append("")  # Empty line between sources

        context = "\n".join(context_parts)

        return {
            'query': query,
            'results': results,
            'context': context,
            'num_results': len(results)
        }

    def generate_prompt(self, query: str, context: str = None) -> str:
        """Generate a prompt for LLM with context.

        Args:
            query: User query
            context: Retrieved context (optional, will retrieve if not provided)

        Returns:
            Formatted prompt for LLM
        """
        if context is None:
            retrieval_result = self.retrieve_with_context(query)
            context = retrieval_result['context']

        prompt = f"""Based on the following context from your personal knowledge base, please answer the question.

Context:
{context}

Question: {query}

Answer:"""

        return prompt

    def query_with_sources(self, query: str) -> Dict[str, Any]:
        """Query the knowledge base and return answer with sources.

        Args:
            query: User query

        Returns:
            Dictionary with context, sources, and generated prompt
        """
        retrieval_result = self.retrieve_with_context(query)

        # Extract unique sources
        sources = {}
        for result in retrieval_result['results']:
            source = result['metadata'].get('source', 'Unknown')
            if source not in sources:
                sources[source] = {
                    'type': result['metadata'].get('type', 'unknown'),
                    'count': 0,
                    'best_score': 0
                }
            sources[source]['count'] += 1
            sources[source]['best_score'] = max(
                sources[source]['best_score'],
                result['score']
            )

        return {
            'query': query,
            'context': retrieval_result['context'],
            'prompt': self.generate_prompt(query, retrieval_result['context']),
            'sources': sources,
            'num_sources': len(sources),
            'num_chunks': retrieval_result['num_results']
        }

    def chat(self, query: str, conversation_history: List[Dict[str, str]] = None) -> str:
        """Chat with the knowledge base (returns prompt for LLM).

        Args:
            query: User query
            conversation_history: Previous conversation turns

        Returns:
            Prompt ready for LLM
        """
        retrieval_result = self.retrieve_with_context(query)

        # Build conversation context
        conversation_parts = []
        if conversation_history:
            conversation_parts.append("Previous conversation:")
            for turn in conversation_history:
                conversation_parts.append(f"Q: {turn.get('question', '')}")
                conversation_parts.append(f"A: {turn.get('answer', '')}")
            conversation_parts.append("")

        prompt = f"""You are a helpful assistant that answers questions based on the user's personal knowledge base.

{chr(10).join(conversation_parts) if conversation_parts else ''}

Relevant context from the knowledge base:
{retrieval_result['context']}

Question: {query}

Please provide a helpful answer based on the context above:"""

        return prompt
