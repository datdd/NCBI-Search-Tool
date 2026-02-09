# NCBI Search Tool

A Python script to search the NCBI `nuccore` database, filter results by gene names, and export details (including Authors and Journal) to a CSV file.

## Prerequisites

-   Python 3.x
-   `biopython` library

## Installation

1.  **Install dependencies**:
    ```bash
    pip install biopython
    ```

2.  **Prepare gene list**:
    Create a file named `gen_bank` (or any other name) containing the list of gene names to filter by, one per line.
    
    Example `gen_bank`:
    ```text
    nd2
    cox1
    nd1
    ```

## Usage

Run the script from the command line:

```bash
python main.py [arguments]
```

### Arguments

| Argument | Description | Default |
| :--- | :--- | :--- |
| `--term` | The search term to query on NCBI. | "cyrtodactylus cattienensis" |
| `--email` | Your email address (required by NCBI). | "ngohanhhus@gmail.com" |
| `--output` | The output CSV filename. | "results.csv" |
| `--gene-file` | Path to the gene list file for filtering. | "gen_bank" |
| `--limit` | Limit the number of records to *process*. | None (processes all) |

### Examples

**1. Default Run:**
Searches for "cyrtodactylus cattienensis", filters using `gen_bank`, and saves to `results.csv`.
```bash
python main.py
```

**2. Custom Search:**
Search for "Homo sapiens", limit to 50 records to save time, and save to `human.csv`.
```bash
python main.py --term "Homo sapiens" --output "human.csv" --limit 50 --email "your.email@example.com"
```

**3. Use a different gene list:**
```bash
python main.py --gene-file "my_genes.txt"
```

## Output

The script generates a CSV file with the following columns:
-   `accession`: Accession number (e.g., AB123456)
-   `title`: Sequence description/title
-   `length`: Sequence length in base pairs
-   `update_date`: Last update date
-   `authors`: List of authors
-   `journal`: Journal citation
