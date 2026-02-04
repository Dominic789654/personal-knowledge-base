"""Load and process web pages."""

from typing import List, Dict, Any
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import html2text


class WebLoader:
    """Load and extract content from web pages."""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """Initialize web loader.

        Args:
            chunk_size: Maximum size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.html_converter = html2text.HTML2Text()
        self.html_converter.ignore_links = False
        self.html_converter.ignore_images = False

    def load_url(self, url: str) -> Dict[str, Any]:
        """Load a single web page.

        Args:
            url: URL to load

        Returns:
            Document with content and metadata
        """
        # Validate URL
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError(f"Invalid URL: {url}")

        # Fetch the page
        try:
            response = requests.get(url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
            })
            response.raise_for_status()
        except requests.RequestException as e:
            raise ValueError(f"Failed to fetch URL: {e}")

        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(['script', 'style', 'nav', 'footer', 'header']):
            script.decompose()

        # Extract title
        title = soup.find('title')
        title = title.get_text() if title else url

        # Convert to markdown
        html_content = str(soup.get_text())
        markdown_content = self.html_converter.handle(html_content)

        # Create chunks
        chunks = self._split_text(markdown_content)

        return {
            'content': markdown_content,
            'chunks': chunks,
            'metadata': {
                'source': url,
                'title': title,
                'type': 'web',
                'url': url,
                'domain': parsed.netloc,
            }
        }

    def load_urls(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Load multiple web pages.

        Args:
            urls: List of URLs to load

        Returns:
            List of documents with chunks
        """
        results = []
        for url in urls:
            try:
                doc = self.load_url(url)
                results.append(doc)
            except Exception as e:
                print(f"Warning: Failed to load {url}: {e}")

        return results

    def _split_text(self, text: str) -> List[str]:
        """Split text into chunks.

        Args:
            text: Text to split

        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            if chunk.strip():  # Only add non-empty chunks
                chunks.append(chunk)
            start = end - self.chunk_overlap

        return chunks
