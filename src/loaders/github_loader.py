"""Load and index GitHub repositories."""

import os
from typing import List, Dict, Any
from pathlib import Path
import tempfile
import shutil


class GitHubLoader:
    """Load code from GitHub repositories."""

    def __init__(self, token: str = None, chunk_size: int = 1000, chunk_overlap: int = 200):
        """Initialize GitHub loader.

        Args:
            token: GitHub personal access token (optional but recommended)
            chunk_size: Maximum size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.token = token or os.getenv('GITHUB_TOKEN')
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Try to import github, but provide fallback
        try:
            from github import Github
            self.github = Github(self.token) if self.token else None
        except ImportError:
            self.github = None

        try:
            from git import Repo
            self.Repo = Repo
        except ImportError:
            self.Repo = None

    def load_repo(self, repo_url: str, branch: str = 'main') -> List[Dict[str, Any]]:
        """Load a GitHub repository.

        Args:
            repo_url: GitHub repository URL (e.g., https://github.com/owner/repo)
            branch: Branch to clone (default: main)

        Returns:
            List of document chunks from code files
        """
        # Parse repo URL
        if 'github.com/' not in repo_url:
            raise ValueError(f"Not a valid GitHub URL: {repo_url}")

        parts = repo_url.split('github.com/')[-1].split('/')
        if len(parts) < 2:
            raise ValueError(f"Invalid GitHub URL format: {repo_url}")

        owner, repo_name = parts[0], parts[1].replace('.git', '')

        # Create temp directory for cloning
        temp_dir = tempfile.mkdtemp()
        try:
            clone_url = f"https://github.com/{owner}/{repo_name}.git"

            # Add token if available
            if self.token:
                clone_url = f"https://{self.token}@github.com/{owner}/{repo_name}.git"

            # Clone repository
            if self.Repo is not None:
                print(f"Cloning {owner}/{repo_name}...")
                self.Repo.clone_from(clone_url, temp_dir, branch=branch)

            # Load files from cloned repo
            from .file_loader import FileLoader
            loader = FileLoader(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )

            documents = loader.load_directory(temp_dir, recursive=True)

            # Update metadata
            for doc in documents:
                doc['metadata'].update({
                    'type': 'github',
                    'repo': f"{owner}/{repo_name}",
                    'repo_url': repo_url,
                    'branch': branch,
                })
                # Convert local path to repo path
                rel_path = Path(doc['metadata']['source']).relative_to(temp_dir)
                doc['metadata']['path'] = str(rel_path)

            return documents

        finally:
            # Clean up temp directory
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

    def load_repos(self, repo_urls: List[str]) -> List[Dict[str, Any]]:
        """Load multiple GitHub repositories.

        Args:
            repo_urls: List of GitHub repository URLs

        Returns:
            List of all document chunks
        """
        all_documents = []
        for url in repo_urls:
            try:
                documents = self.load_repo(url)
                all_documents.extend(documents)
            except Exception as e:
                print(f"Warning: Failed to load {url}: {e}")

        return all_documents
