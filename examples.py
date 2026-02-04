"""Example usage of Personal AI Knowledge Base."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from storage import VectorStore
from loaders import FileLoader, WebLoader, GitHubLoader
from rag import RAGRetriever


def example_file_loading():
    """Example: Load local files."""
    print("=" * 50)
    print("Example 1: Loading Local Files")
    print("=" * 50)

    loader = FileLoader(chunk_size=1000, chunk_overlap=200)

    # Load files from current directory
    documents = loader.load_directory('./src', recursive=True)

    print(f"Loaded {len(documents)} chunks from files")

    # Add to vector store
    vector_store = VectorStore()
    vector_store.add_documents(documents)


def example_web_loading():
    """Example: Load web pages."""
    print("\n" + "=" * 50)
    print("Example 2: Loading Web Pages")
    print("=" * 50)

    loader = WebLoader()

    # Load a web page
    urls = [
        'https://www.python.org/doc/',
    ]

    for url in urls:
        try:
            doc = loader.load_url(url)
            print(f"Loaded: {doc['metadata']['title']}")

            # Add to vector store
            vector_store = VectorStore()
            vector_store.add_documents([doc])
        except Exception as e:
            print(f"Error loading {url}: {e}")


def example_search():
    """Example: Search the knowledge base."""
    print("\n" + "=" * 50)
    print("Example 3: Searching Knowledge Base")
    print("=" * 50)

    vector_store = VectorStore()

    # Search for something
    query = "How to load files?"
    results = vector_store.search(query, top_k=3)

    print(f"\nQuery: {query}")
    print(f"Found {len(results)} results\n")

    for i, result in enumerate(results, 1):
        print(f"{i}. {result['metadata']['source']}")
        print(f"   Score: {result['score']:.3f}")
        print(f"   Content: {result['content'][:100]}...\n")


def example_rag():
    """Example: Use RAG to answer questions."""
    print("\n" + "=" * 50)
    print("Example 4: RAG Question Answering")
    print("=" * 50)

    vector_store = VectorStore()
    retriever = RAGRetriever(vector_store, top_k=3)

    query = "How do I use the file loader?"
    result = retriever.query_with_sources(query)

    print(f"\nQuestion: {query}")
    print(f"Found {result['num_chunks']} chunks from {result['num_sources']} sources")

    print("\nSources:")
    for source, info in result['sources'].items():
        print(f"  - {source} ({info['count']} chunks, best score: {info['best_score']:.3f})")

    print("\nGenerated Prompt (for LLM):")
    print("-" * 50)
    print(result['prompt'][:500] + "...")


def example_stats():
    """Example: Show knowledge base statistics."""
    print("\n" + "=" * 50)
    print("Example 5: Knowledge Base Statistics")
    print("=" * 50)

    vector_store = VectorStore()
    stats = vector_store.get_stats()

    print(f"\nTotal Documents: {stats['total_documents']}")
    print(f"Total Embeddings: {stats['total_embeddings']}")
    print(f"Storage Location: {stats['persist_directory']}")

    if stats['types']:
        print("\nDocuments by Type:")
        for doc_type, count in sorted(stats['types'].items()):
            print(f"  {doc_type}: {count}")


if __name__ == '__main__':
    # Run examples
    try:
        # 1. Load some files
        example_file_loading()

        # 2. Load web pages (optional, requires internet)
        # example_web_loading()

        # 3. Search
        example_search()

        # 4. RAG
        example_rag()

        # 5. Stats
        example_stats()

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
