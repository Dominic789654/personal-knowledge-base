"""CLI interface for Personal AI Knowledge Base."""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint
import os
import sys

# Add src to path
src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from storage import VectorStore
from loaders import FileLoader, WebLoader, GitHubLoader
from rag import RAGRetriever

console = Console()


@click.group()
def cli():
    """Personal AI Knowledge Base - Your second brain with RAG!"""
    pass


@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--recursive', '-r', is_flag=True, default=True, help='Search recursively')
def add_file(path, recursive):
    """Add files from a local directory or file to your knowledge base."""
    console.print(f"[bold blue]Loading files from:[/bold blue] {path}")

    loader = FileLoader()

    # Check if path is a file or directory
    from pathlib import Path
    path_obj = Path(path)

    if path_obj.is_file():
        # Load single file
        try:
            documents = loader.load_file(path)
        except Exception as e:
            console.print(f"[red]Error loading file:[/red] {e}")
            return
    else:
        # Load directory
        documents = loader.load_directory(path, recursive=recursive)

    if documents:
        vector_store = VectorStore()
        vector_store.add_documents(documents)

        # Count unique files
        unique_files = len(set(d['metadata']['source'] for d in documents))
        console.print(f"[bold green]✓[/bold green] Added {len(documents)} chunks from {unique_files} file{'s' if unique_files > 1 else ''}")
    else:
        console.print("[yellow]No supported files found[/yellow]")


@cli.command()
@click.argument('urls', nargs=-1)
def add_web(urls):
    """Add web pages to your knowledge base."""
    if not urls:
        console.print("[yellow]No URLs provided[/yellow]")
        return

    console.print(f"[bold blue]Loading {len(urls)} web pages...[/bold blue]")

    loader = WebLoader()
    documents = []

    for url in urls:
        try:
            doc = loader.load_url(url)
            documents.append(doc)
            console.print(f"[green]✓[/green] Loaded: {doc['metadata'].get('title', url)}")
        except Exception as e:
            console.print(f"[red]✗[/red] Failed to load {url}: {e}")

    if documents:
        vector_store = VectorStore()
        vector_store.add_documents(documents)


@cli.command()
@click.argument('repo_urls', nargs=-1)
@click.option('--token', '-t', help='GitHub token (or set GITHUB_TOKEN env var)')
def add_github(repo_urls, token):
    """Add GitHub repositories to your knowledge base."""
    if not repo_urls:
        console.print("[yellow]No repository URLs provided[/yellow]")
        return

    console.print(f"[bold blue]Cloning {len(repo_urls)} repositories...[/bold blue]")

    loader = GitHubLoader(token=token)

    for url in repo_urls:
        try:
            documents = loader.load_repo(url)
            if documents:
                vector_store = VectorStore()
                vector_store.add_documents(documents)
                console.print(f"[green]✓[/green] Added {len(documents)} chunks from {url}")
        except Exception as e:
            console.print(f"[red]✗[/red] Failed to load {url}: {e}")


@cli.command()
@click.argument('query')
@click.option('--top-k', '-k', default=5, help='Number of results')
@click.option('--threshold', '-t', default=0.0, help='Minimum similarity score')
def search(query, top_k, threshold):
    """Search your knowledge base."""
    vector_store = VectorStore()

    results = vector_store.search(
        query=query,
        top_k=top_k,
        score_threshold=threshold
    )

    if not results:
        console.print("[yellow]No results found[/yellow]")
        return

    console.print(f"\n[bold]Found {len(results)} results for:[/bold] {query}\n")

    for i, result in enumerate(results, 1):
        source = result['metadata'].get('source', 'Unknown')
        doc_type = result['metadata'].get('type', 'unknown')
        score = result['score']

        console.print(f"[bold cyan]{i}.[/bold cyan] [yellow]{source}[/yellow] ({doc_type})")
        console.print(f"   [dim]Score: {score:.3f}[/dim]")

        # Show snippet
        content = result['content'][:200]
        if len(result['content']) > 200:
            content += "..."
        console.print(f"   [dim]{content}[/dim]\n")


@cli.command()
@click.argument('query')
@click.option('--top-k', '-k', default=5, help='Number of results to retrieve')
def ask(query, top_k):
    """Ask a question and get context with sources."""
    vector_store = VectorStore()
    retriever = RAGRetriever(vector_store, top_k=top_k)

    result = retriever.query_with_sources(query)

    # Display results
    console.print(Panel.fit(f"[bold]{query}[/bold]", title="Question"))

    console.print(f"\n[bold]Found {result['num_chunks']} chunks from {result['num_sources']} sources[/bold]\n")

    # Show sources table
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Source", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Chunks", justify="right")
    table.add_column("Best Score", justify="right")

    for source, info in result['sources'].items():
        table.add_row(
            source,
            info['type'],
            str(info['count']),
            f"{info['best_score']:.3f}"
        )

    console.print(table)

    # Show context (truncated)
    console.print(f"\n[bold]Context:[/bold]")
    context_lines = result['context'].split('\n')[:20]
    for line in context_lines:
        console.print(line)
    total_lines = len(result['context'].split('\n'))
    if total_lines > 20:
        console.print(f"[dim]... ({total_lines - 20} more lines)[/dim]")

    # Show generated prompt
    console.print(f"\n[bold]Generated prompt for LLM:[/bold]")
    console.print(Panel(result['prompt'], height=20))


@cli.command()
def stats():
    """Show knowledge base statistics."""
    vector_store = VectorStore()
    stats = vector_store.get_stats()

    console.print("\n[bold]Knowledge Base Statistics[/bold]\n")

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", justify="right")

    table.add_row("Total Documents", f"{stats['total_documents']:,}")
    table.add_row("Total Embeddings", f"{stats['total_embeddings']:,}")
    table.add_row("Storage Location", stats['persist_directory'])

    console.print(table)

    if stats['types']:
        console.print(f"\n[bold]Documents by Type:[/bold]")
        for doc_type, count in sorted(stats['types'].items()):
            console.print(f"  {doc_type}: {count:,}")


@cli.command()
@click.confirmation_option(prompt='Are you sure you want to clear the knowledge base?')
def clear():
    """Clear all documents from the knowledge base."""
    vector_store = VectorStore()
    vector_store.delete()
    console.print("[bold green]✓[/bold green] Knowledge base cleared")


if __name__ == '__main__':
    cli()
