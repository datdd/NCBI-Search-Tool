# NCBI Search Tool

A Python CLI application to search the NCBI `nuccore` database, filter results by gene names via Regex, and stream metadata (including Authors and Journal) directly to a CSV file.

## Features

- **Robust Network Layer**: Built-in exponential backoff to handle NCBI timeouts gracefully.
- **Efficient Streaming**: Streams large batches of XML records sequentially to keep memory usage low.
- **Premium UI**: Features a beautiful terminal UI with progress bars, built with [Typer](https://typer.tiangolo.com/) and [Rich](https://rich.readthedocs.io/).
- **Regex Filtering**: Supports filtering records dynamically based on an external file of target genes.

## Prerequisites

- Python >= 3.9

## Installation

This project is packaged as a standard Python application.

1. Clone the repository and navigate into it:
   ```bash
   cd NCBI-Search-Tool
   ```
2. Install the package in editable mode (which automatically installs dependencies like `typer`, `rich`, and `biopython`):
   ```bash
   pip install -e .
   ```

## Usage

After installation, the CLI tool is available globally in your environment as `ncbi-search`.

To view all available options, run:
```bash
ncbi-search --help
```

### Arguments

| Argument | Short | Description | Default |
| :--- | :--- | :--- | :--- |
| `--term` | `-t` | The search term to query on NCBI. | `"cyrtodactylus cattienensis"` |
| `--email` | `-e` | Your email address (required by NCBI). | *Prompts if missing* |
| `--output` | `-o` | The output CSV filename. | `"results.csv"` |
| `--gene-file` | `-g` | Path to the gene list file for filtering. | `"gen_bank"` |
| `--limit` | `-l` | Limit the number of records to *process*. | *None (processes all)* |

### Examples

**1. Default Run:**
Searches for "cyrtodactylus cattienensis", filters using `gen_bank`, and saves to `results.csv`.
```bash
ncbi-search --email your.email@example.com
```

**2. Custom Search:**
Search for "Homo sapiens", limit to 50 records to save time, and save to `human.csv`.
```bash
ncbi-search --term "Homo sapiens" --output "human.csv" --limit 50 --email "your.email@example.com"
```

**3. Use a different gene list:**
```bash
ncbi-search --gene-file "my_genes.txt" --email "your.email@example.com"
```

## Output Format

The CLI generates a CSV file with the following columns:
- `accession`: Accession number (e.g., AB123456)
- `title`: Sequence description/title
- `length`: Sequence length in base pairs
- `update_date`: Last update date
- `authors`: List of authors
- `journal`: Journal citation
