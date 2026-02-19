"""Commands for saving, finding, and sharing snippets."""

from __future__ import annotations

import click
from rich.console import Console
from rich.table import Table

from clipstash.store import SnippetStore

console = Console()

# Snippets are stored in the current working directory.
STORE_PATH = "clipstash_snippets.json"


@click.group()
@click.version_option(version="0.1.0", prog_name="clipstash")
def cli() -> None:
    """clipstash - save, tag, search, and organize code snippets from your terminal."""


@cli.command()
@click.argument("content")
@click.option("--title", "-t", required=True, help="Title for the snippet.")
@click.option("--tag", "-g", multiple=True, help="Tags (can use multiple times).")
def add(content: str, title: str, tag: tuple[str, ...]) -> None:
    """Save a new snippet.

    Example: clipstash add "git reset --soft HEAD~1" -t "undo commit" -g git
    """
    store = SnippetStore(STORE_PATH)
    snippet = store.add(title=title, content=content, tags=list(tag))
    console.print(f"[green]saved:[/green] {snippet}")


@cli.command(name="list")
@click.option("--tag", "-g", default=None, help="Filter by tag.")
def list_snippets(tag: str | None) -> None:
    """List all saved snippets.

    Example: clipstash list --tag python
    """
    store = SnippetStore(STORE_PATH)

    if tag:
        snippets = store.list_by_tag(tag)
    else:
        snippets = store.list_all()

    if not snippets:
        console.print("[yellow]no snippets found[/yellow]")
        return

    table = Table(title="your snippets")
    table.add_column("ID", style="cyan", width=4)
    table.add_column("Title", style="white")
    table.add_column("Tags", style="green")
    table.add_column("Created", style="dim")

    for s in snippets:
        tags_str = ", ".join(s.tags) if s.tags else "-"
        table.add_row(str(s.id), s.title, tags_str, s.created_at)

    console.print(table)


@cli.command()
@click.argument("query")
def search(query: str) -> None:
    """Search snippets by title, content, or tag.

    Example: clipstash search "git reset"
    """
    store = SnippetStore(STORE_PATH)
    results = store.search(query)

    if not results:
        console.print(f"[yellow]no results for '{query}'[/yellow]")
        return

    for s in results:
        console.print(f"\n[cyan][{s.id}][/cyan] [bold]{s.title}[/bold]")
        console.print(f"  {s.content}")
        if s.tags:
            console.print(f"  [green]tags: {', '.join(s.tags)}[/green]")


@cli.command()
@click.argument("snippet_id", type=int)
def show(snippet_id: int) -> None:
    """Show a specific snippet by ID.

    Example: clipstash show 3
    """
    store = SnippetStore(STORE_PATH)
    snippet = store.get(snippet_id)

    if not snippet:
        console.print(f"[red]snippet {snippet_id} not found[/red]")
        return

    console.print(f"\n[bold]{snippet.title}[/bold]")
    console.print(f"[dim]{snippet.created_at}[/dim]")
    if snippet.tags:
        console.print(f"[green]tags: {', '.join(snippet.tags)}[/green]")
    console.print(f"\n{snippet.content}")


@cli.command()
@click.argument("snippet_id", type=int)
def delete(snippet_id: int) -> None:
    """Delete a snippet by ID.

    Example: clipstash delete 3
    """
    store = SnippetStore(STORE_PATH)

    if store.delete(snippet_id):
        console.print(f"[green]deleted snippet {snippet_id}[/green]")
    else:
        console.print(f"[red]snippet {snippet_id} not found[/red]")


@cli.command()
@click.argument("snippet_id", type=int)
def copy(snippet_id: int) -> None:
    """Copy a snippet's content to clipboard.

    Example: clipstash copy 3
    """
    store = SnippetStore(STORE_PATH)
    snippet = store.get(snippet_id)

    if not snippet:
        console.print(f"[red]snippet {snippet_id} not found[/red]")
        return

    try:
        import pyperclip

        pyperclip.copy(snippet.content)
        console.print(f"[green]copied to clipboard:[/green] {snippet.title}")
    except Exception:
        # pyperclip can fail in some terminal environments
        console.print("[yellow]clipboard not available, here's the content:[/yellow]")
        console.print(snippet.content)


@cli.command()
@click.option("--title", "-t", required=True, help="Title for the snippet.")
@click.option("--tag", "-g", multiple=True, help="Tags.")
def paste(title: str, tag: tuple[str, ...]) -> None:
    """Save clipboard contents as a snippet.

    Example: clipstash paste -t "my snippet" -g python
    """
    try:
        import pyperclip

        content = pyperclip.paste()
    except Exception:
        console.print("[red]clipboard not available[/red]")
        return

    if not content.strip():
        console.print("[yellow]clipboard is empty[/yellow]")
        return

    store = SnippetStore(STORE_PATH)
    snippet = store.add(title=title, content=content, tags=list(tag))
    console.print(f"[green]saved from clipboard:[/green] {snippet}")


@cli.command(name="export")
@click.argument("filepath")
def export_snippets(filepath: str) -> None:
    """Export all snippets to a JSON file.

    Example: clipstash export my_snippets.json
    """
    store = SnippetStore(STORE_PATH)
    count = store.export_to(filepath)
    console.print(f"[green]exported {count} snippets to {filepath}[/green]")


@cli.command(name="import")
@click.argument("filepath")
def import_snippets(filepath: str) -> None:
    """Import snippets from a JSON file.

    Example: clipstash import my_snippets.json
    """
    store = SnippetStore(STORE_PATH)
    count = store.import_from(filepath)
    console.print(f"[green]imported {count} snippets from {filepath}[/green]")
