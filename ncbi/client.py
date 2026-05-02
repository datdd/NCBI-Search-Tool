import time
from Bio import Entrez
from typing import Tuple, Generator, Any

class NCBIClient:
    def __init__(self, email: str, max_retries: int = 3, batch_size: int = 100):
        Entrez.email = email
        self.max_retries = max_retries
        self.batch_size = batch_size

    def search(self, term: str) -> Tuple[int, str, str]:
        """Search NCBI Nuccore and return count, webenv, and query_key."""
        for attempt in range(self.max_retries):
            try:
                handle = Entrez.esearch(db="nuccore", term=term, usehistory="y")
                results = Entrez.read(handle)
                handle.close()
                count = int(results["Count"])
                return count, results["WebEnv"], results["QueryKey"]
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise Exception(f"Failed to search NCBI after {self.max_retries} attempts: {e}")
                time.sleep(2 ** attempt)

    def fetch_batches(self, count: int, webenv: str, query_key: str) -> Generator[Any, None, None]:
        """Fetch records in batches and yield them."""
        for start in range(0, count, self.batch_size):
            end = min(count, start + self.batch_size)
            yield self._fetch_with_retry(start, webenv, query_key)

    def _fetch_with_retry(self, start: int, webenv: str, query_key: str) -> Any:
        for attempt in range(self.max_retries):
            try:
                handle = Entrez.efetch(
                    db="nuccore", rettype="gb", retmode="xml",
                    retstart=start, retmax=self.batch_size,
                    webenv=webenv, query_key=query_key
                )
                records = Entrez.read(handle)
                handle.close()
                return records
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise Exception(f"Failed to fetch batch starting at {start}: {e}")
                time.sleep(2 ** attempt)
