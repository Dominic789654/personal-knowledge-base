# 🧠 Personal AI Knowledge Base

Your second brain powered by RAG (Retrieval-Augmented Generation). Index your local files, web pages, and GitHub repositories, then search and query them with semantic similarity.

## ✨ Features

- 📁 **Local Files**: Index Markdown, PDF, code files, and more
- 🌐 **Web Pages**: Save and search web content
- 🐙 **GitHub Repos**: Clone and index your GitHub repositories
- 🔍 **Semantic Search**: Find relevant content with natural language queries
- 💬 **Contextual Answers**: Get answers with source citations
- 📊 **Statistics**: Track your knowledge base growth

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
cd personal-knowledge-base

# Install dependencies
pip install -r requirements.txt

# Optional: Set up GitHub token (for indexing private repos)
cp .env.example .env
# Edit .env and add your GITHUB_TOKEN
```

### Usage

```bash
# Add local files
python src/cli/main.py add-file ~/Documents/notes

# Add web pages
python src/cli/main.py add-web https://example.com/article

# Add GitHub repositories
python src/cli/main.py add-github https://github.com/owner/repo

# Search your knowledge base
python src/cli/main.py search "how to install python"

# Ask questions with context
python src/cli/main.py ask "What did I learn about machine learning?"

# View statistics
python src/cli/main.py stats
```

## 📚 Commands

| Command | Description |
|---------|-------------|
| `add-file <path>` | Add files from a local directory |
| `add-web <urls...>` | Add web pages by URL |
| `add-github <urls...>` | Add GitHub repositories |
| `search <query>` | Search with semantic similarity |
| `ask <query>` | Get contextual answer with sources |
| `stats` | Show knowledge base statistics |
| `clear` | Clear all documents |

## 🏗️ Architecture

```
personal-knowledge-base/
├── src/
│   ├── loaders/        # Document loaders (file, web, GitHub)
│   ├── storage/        # Vector store with embeddings
│   ├── rag/            # RAG retrieval system
│   └── cli/            # Command-line interface
├── data/
│   ├── documents/      # Local document storage
│   └── vectordb/       # Vector database
└── config.yaml         # Configuration file
```

## 🎯 Use Cases

- **Personal Notes**: Search through your note collection
- **Code Snippets**: Find relevant code from your projects
- **Research Papers**: Index and query PDFs
- **Documentation**: Search across multiple repos
- **Web Archive**: Save and search useful articles

## 🔧 Configuration

Edit `config.yaml` to customize:

- Chunk size and overlap
- Embedding model
- Retrieval parameters (top_k, threshold)
- GitHub repositories
- Storage paths

## 🤝 Integration

The knowledge base can be integrated with:

- **ChatGPT/Claude API**: Use the generated prompts
- **Local LLMs**: Run with Ollama or similar
- **Note-taking apps**: Import from Obsidian, Notion
- **Automation**: Schedule regular updates

## 📝 Example Workflow

```bash
# 1. Add your notes
python src/cli/main.py add-file ~/Documents/notes

# 2. Add useful web pages
python src/cli/main.py add-web \
  https://docs.python.org/3/ \
  https://github.com/guides/

# 3. Add your code
python src/cli/main.py add-github \
  https://github.com/yourusername/project1

# 4. Search everything
python src/cli/main.py search "python async await"

# 5. Ask questions
python src/cli/main.py ask "How do I use async/await in Python?"
```

## 🎓 How It Works

1. **Ingestion**: Load documents from various sources
2. **Chunking**: Split documents into manageable pieces
3. **Embedding**: Convert text to vector representations
4. **Storage**: Save vectors and metadata
5. **Retrieval**: Find similar content with cosine similarity
6. **Generation**: Build prompts for LLMs with context

## 🛠️ Tech Stack

- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **Storage**: Pickle-based vector store
- **CLI**: Click + Rich
- **PDF**: PyPDF2
- **GitHub**: PyGithub + GitPython

## 🚀 Future Enhancements

- [ ] Support for more file formats (DOCX, PPTX)
- [ ] Web scraping with depth
- [ ] Automatic updates from watched sources
- [ ] Deduplication of similar content
- [ ] Multi-modal (images, audio)
- [ ] API server mode
- [ ] Web UI
- [ ] Integration with Obsidian/Notion APIs

## 📄 License

MIT

## 🙏 Credits

Built with:
- LangChain
- Sentence Transformers
- ChromaDB concepts
- Love for knowledge management 📚
