import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TimeElapsedColumn, BarColumn, TextColumn
from typing import Optional

from .client import NCBIClient
from .filters import RecordFilter
from .exporter import CSVExporter
from .models import SequenceRecord

app = typer.Typer(help="NCBI Search Tool")
console = Console()

def extract_details(raw_record) -> SequenceRecord:
    authors = "N/A"
    journal = "N/A"
    if 'GBSeq_references' in raw_record and raw_record['GBSeq_references']:
        first_ref = raw_record['GBSeq_references'][0]
        if 'GBReference_authors' in first_ref:
            authors = ", ".join(first_ref['GBReference_authors'])
        journal = first_ref.get('GBReference_journal', 'N/A')

    return SequenceRecord(
        accession=raw_record.get('GBSeq_primary-accession', 'N/A'),
        title=raw_record.get('GBSeq_definition', 'N/A'),
        length=str(raw_record.get('GBSeq_length', 'N/A')),
        update_date=raw_record.get('GBSeq_update-date', 'N/A'),
        authors=authors,
        journal=journal
    )

@app.command()
def search(
    term: str = typer.Option("cyrtodactylus cattienensis", "--term", "-t", help="Search term for NCBI Nuccore"),
    gene_file: str = typer.Option("gen_bank", "--gene-file", "-g", help="File containing gene list for filtering"),
    output: str = typer.Option("results.csv", "--output", "-o", help="Output CSV file path"),
    limit: Optional[int] = typer.Option(None, "--limit", "-l", help="Max number of processed records"),
    email: str = typer.Option(..., "--email", "-e", help="Entrez email address", prompt="Enter your email for NCBI API"),
):
    """
    Search NCBI Nuccore, filter by gene patterns, and stream to CSV.
    """
    client = NCBIClient(email=email)
    record_filter = RecordFilter(gene_file=gene_file)
    exporter = CSVExporter(output_file=output)

    with console.status(f"[bold green]Searching NCBI Nuccore for '{term}'...") as status:
        try:
            count, webenv, query_key = client.search(term)
        except Exception as e:
            console.print(f"[bold red]Error:[/] {e}")
            raise typer.Exit(code=1)

    if count == 0:
        console.print("[yellow]No records found.[/yellow]")
        return

    console.print(f"[bold blue]Found {count} records. Starting fetch...[/bold blue]")

    processed_count = 0
    match_count = 0
    
    total_to_fetch = limit if limit is not None else count

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Fetching...", total=total_to_fetch)

        try:
            for batch in client.fetch_batches(count, webenv, query_key):
                for raw_record in batch:
                    if limit is not None and processed_count >= limit:
                        break

                    processed_count += 1

                    record = extract_details(raw_record)
                    if record_filter.match(record):
                        exporter.append(record)
                        match_count += 1
                        
                    progress.update(task, advance=1, description=f"[cyan]Processed {processed_count}/{total_to_fetch} | Matches: {match_count}")

                if limit is not None and processed_count >= limit:
                    break
        except Exception as e:
            console.print(f"\n[bold red]Fetch Error:[/] {e}")
            raise typer.Exit(code=1)

    console.print("[bold green]Done![/bold green]")
    console.print(f"Processed: {processed_count} | Matches: {match_count}")
    console.print(f"Results saved to [bold]{output}[/bold]")

def main():
    app()

if __name__ == "__main__":
    main()
