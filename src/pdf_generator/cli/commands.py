"""CLI commands for the Privacy-Safe Educational PDF Generator."""

from __future__ import annotations

import io
import logging
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table as RichTable

from pdf_generator.core.config import AppConfig, get_config
from pdf_generator.core.orchestrator import GenerationOrchestrator, GenerationRequest
from pdf_generator.validation.validator import PDFValidator


console = Console()


def _setup_logging(verbose: bool) -> None:
    """Configure logging based on verbosity."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Enable debug logging.")
def cli(verbose: bool) -> None:
    """Privacy-Safe Educational PDF Generator.

    Generate original educational PDF documents without personal data or AI.
    """
    _setup_logging(verbose)


@cli.command()
@click.option("--subject", "-s", default=None, help="Subject area (e.g. mathematics, science).")
@click.option("--pages", "-p", default=None, type=int, help="Target number of pages.")
@click.option("--author-mode", "-a", type=click.Choice(["anonymous", "random", "custom"]), default="anonymous", help="Mode for generating author name.")
@click.option("--custom-author", default=None, help="Author name for metadata (used only if mode is 'custom').")
@click.option("--output", "-o", default=None, type=click.Path(), help="Output directory.")
@click.option("--style", default="default", help="Style preset name.")
@click.option("--keywords", "-k", default="", help="Comma-separated keywords.")
def generate(
    subject: str | None,
    pages: int | None,
    author_mode: str,
    custom_author: str | None,
    output: str | None,
    style: str,
    keywords: str,
) -> None:
    """Generate a new educational PDF document."""
    config = get_config()

    if author_mode == "custom" and not custom_author:
        console.print("[bold red]Error:[/bold red] --custom-author is required when --author-mode is 'custom'")
        sys.exit(1)

    request = GenerationRequest(
        subject=subject or config.default_subject,
        num_pages=pages or config.default_pages,
        author_mode=author_mode,
        custom_author=custom_author,
        style_preset=style,
        output_dir=Path(output) if output else config.output_dir,
        keywords=keywords,
    )

    console.print(
        Panel(
            f"[bold]Subject:[/bold] {request.subject}\n"
            f"[bold]Pages:[/bold] {request.num_pages}\n"
            f"[bold]Author Mode:[/bold] {request.author_mode}\n"
            f"[bold]Custom Author:[/bold] {request.custom_author}\n"
            f"[bold]Style:[/bold] {request.style_preset}",
            title="📄 Generating PDF",
            border_style="blue",
        )
    )

    orchestrator = GenerationOrchestrator(config)
    try:
        result = orchestrator.generate(request)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)
    finally:
        orchestrator.close()

    # Success output
    console.print()
    console.print(
        Panel(
            f"[bold green]✅ PDF Generated Successfully[/bold green]\n\n"
            f"[bold]Title:[/bold] {result.title}\n"
            f"[bold]File:[/bold] {result.file_path}\n"
            f"[bold]Pages:[/bold] {result.page_count}\n"
            f"[bold]Characters:[/bold] {result.char_count:,}\n"
            f"[bold]Size:[/bold] {result.file_size_bytes:,} bytes\n"
            f"[bold]Quality Score:[/bold] {result.quality_score:.1f}/100\n"
            f"[bold]Content Hash:[/bold] {result.content_hash[:16]}…\n"
            f"[bold]Document ID:[/bold] {result.document_id}",
            title="Generation Result",
            border_style="green",
        )
    )

    # Validation details
    console.print()
    console.print(result.validation.summary())

    # Score breakdown
    console.print()
    console.print(result.score_breakdown.summary())


@cli.command()
def subjects() -> None:
    """List available educational subjects."""
    config = get_config()
    orchestrator = GenerationOrchestrator(config)
    available = orchestrator.get_available_subjects()
    orchestrator.close()

    if not available:
        console.print("[yellow]No datasets found.[/yellow]")
        console.print(f"Add JSON datasets to: {config.datasets_dir}")
        return

    table = RichTable(title="Available Subjects")
    table.add_column("Subject", style="cyan")
    for s in available:
        table.add_row(s)
    console.print(table)


@cli.command()
@click.option("--limit", "-n", default=20, help="Number of records to show.")
@click.option("--subject", "-s", default=None, help="Filter by subject.")
def history(limit: int, subject: str | None) -> None:
    """Show generation history."""
    config = get_config()
    orchestrator = GenerationOrchestrator(config)
    records = orchestrator.get_history(limit=limit, subject=subject)
    orchestrator.close()

    if not records:
        console.print("[yellow]No generation history found.[/yellow]")
        return

    table = RichTable(title="Generation History")
    table.add_column("Title", style="cyan", max_width=40)
    table.add_column("Subject", style="green")
    table.add_column("Pages", justify="right")
    table.add_column("Score", justify="right")
    table.add_column("Size", justify="right")
    table.add_column("Created", style="dim")

    for doc in records:
        table.add_row(
            doc.title[:40],
            doc.subject,
            str(doc.page_count),
            f"{doc.quality_score:.1f}",
            f"{doc.file_size_bytes:,}",
            str(doc.created_at)[:19],
        )
    console.print(table)


@cli.command()
def stats() -> None:
    """Show generation statistics."""
    config = get_config()
    orchestrator = GenerationOrchestrator(config)
    tracker_stats = orchestrator.get_stats()
    orchestrator.close()

    console.print(
        Panel(
            f"[bold]Total Documents:[/bold] {tracker_stats.total_documents}\n"
            f"[bold]Avg Quality Score:[/bold] {tracker_stats.avg_quality_score:.1f}\n"
            f"[bold]Avg Page Count:[/bold] {tracker_stats.avg_page_count:.1f}\n"
            f"[bold]Total Size:[/bold] {tracker_stats.total_size_bytes:,} bytes\n"
            f"[bold]Duplicate Rejections:[/bold] {tracker_stats.duplicate_rejections}",
            title="📊 Generation Statistics",
            border_style="blue",
        )
    )

    if tracker_stats.documents_by_subject:
        table = RichTable(title="Documents by Subject")
        table.add_column("Subject", style="cyan")
        table.add_column("Count", justify="right")
        for subj, count in sorted(tracker_stats.documents_by_subject.items()):
            table.add_row(subj, str(count))
        console.print(table)


@cli.command()
@click.argument("pdf_path", type=click.Path(exists=True))
def validate(pdf_path: str) -> None:
    """Validate an existing PDF file."""
    path = Path(pdf_path)
    pdf_bytes = path.read_bytes()

    validator = PDFValidator()
    result = validator.validate(pdf_bytes)

    console.print(
        Panel(
            result.summary(),
            title=f"Validation: {path.name}",
            border_style="green" if result.passed else "red",
        )
    )


@cli.command()
@click.option("--host", default="127.0.0.1", help="API server host.")
@click.option("--port", default=8000, type=int, help="API server port.")
def serve(host: str, port: int) -> None:
    """Start the REST API server."""
    try:
        import uvicorn
        from pdf_generator.api.app import create_app
    except ImportError:
        console.print(
            "[bold red]Error:[/bold red] API dependencies not installed.\n"
            "Install with: pip install pdf-generator[api]"
        )
        sys.exit(1)

    console.print(
        Panel(
            f"Starting API server at http://{host}:{port}\n"
            f"API docs at http://{host}:{port}/docs",
            title="🚀 API Server",
            border_style="green",
        )
    )
    app = create_app()
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    cli()
