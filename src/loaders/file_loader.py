"""Load documents from local files."""

import os
from pathlib import Path
from typing import List, Dict, Any

try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain_community.document_loaders import (
        TextLoader,
        PyPDFLoader,
        UnstructuredMarkdownLoader,
    )
except ImportError:
    # Fallback without langchain
    TextLoader = None
    PyPDFLoader = None
    UnstructuredMarkdownLoader = None


class FileLoader:
    """Load and chunk documents from local files."""

    SUPPORTED_FORMATS = {
        '.txt', '.md', '.markdown',  # Text files
        '.py', '.js', '.ts', '.java', '.cpp', '.c', '.h',  # Code files
        '.json', '.yaml', '.yml',  # Config files
        '.pdf',  # PDF files
    }

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """Initialize file loader.

        Args:
            chunk_size: Maximum size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        if TextLoader is not None:
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
                length_function=len,
            )
        else:
            self.text_splitter = None

    def load_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Load a single file and split into chunks.

        Args:
            file_path: Path to the file

        Returns:
            List of document chunks with metadata
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported file format: {path.suffix}")

        # Extract text based on file type
        if path.suffix.lower() == '.pdf':
            text = self._extract_pdf_text(path)
        else:
            # Simple text extraction for other files
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()

        # Create chunks
        chunks = self._split_text(text)

        # Add metadata
        documents = []
        for i, chunk in enumerate(chunks):
            documents.append({
                'content': chunk,
                'metadata': {
                    'source': str(path),
                    'filename': path.name,
                    'extension': path.suffix,
                    'chunk_id': i,
                    'type': 'file',
                }
            })

        return documents

    def _extract_pdf_text(self, pdf_path: Path) -> str:
        """Extract text from PDF file.

        Args:
            pdf_path: Path to PDF file

        Returns:
            Extracted text content
        """
        try:
            import PyPDF2
        except ImportError:
            raise ImportError("PyPDF2 is required to read PDF files. Install with: pip install PyPDF2")

        text_content = []

        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                # Get number of pages
                num_pages = len(pdf_reader.pages)
                print(f"  Extracting text from {num_pages} pages...")

                # Extract text from each page
                for page_num in range(num_pages):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()

                    if text.strip():
                        text_content.append(f"[Page {page_num + 1}]\n{text}")

            return "\n\n".join(text_content)

        except Exception as e:
            raise ValueError(f"Failed to extract text from PDF: {e}")

    def load_directory(self, directory: str, recursive: bool = True) -> List[Dict[str, Any]]:
        """Load all supported files from a directory.

        Args:
            directory: Path to the directory
            recursive: Whether to search recursively

        Returns:
            List of all document chunks
        """
        path = Path(directory)
        all_documents = []

        if recursive:
            files = [f for f in path.rglob('*') if f.is_file()]
        else:
            files = [f for f in path.glob('*') if f.is_file()]

        # Filter by supported formats
        files = [f for f in files if f.suffix.lower() in self.SUPPORTED_FORMATS]

        for file_path in files:
            try:
                documents = self.load_file(str(file_path))
                all_documents.extend(documents)
            except Exception as e:
                print(f"Warning: Failed to load {file_path}: {e}")

        return all_documents

    def _split_text(self, text: str) -> List[str]:
        """Split text into chunks.

        Args:
            text: Text to split

        Returns:
            List of text chunks
        """
        if self.text_splitter is not None:
            # Use langchain splitter
            from langchain.schema import Document
            docs = self.text_splitter.split_text(text)
            return docs

        # Simple chunking fallback
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - self.chunk_overlap

        return chunks
