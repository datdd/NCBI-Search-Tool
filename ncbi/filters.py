import os
import re
from typing import Optional
from .models import SequenceRecord

class RecordFilter:
    def __init__(self, gene_file: str):
        self.pattern = self._load_patterns(gene_file)

    def _load_patterns(self, file_path: str) -> Optional[re.Pattern]:
        if not os.path.exists(file_path):
            return None
        with open(file_path, "r") as f:
            genes = [line.strip() for line in f if line.strip()]
        if genes:
            return re.compile(f"({'|'.join(re.escape(g) for g in genes)})", re.IGNORECASE)
        return None

    def match(self, record: SequenceRecord) -> bool:
        """Check if the record matches the gene pattern. If no pattern is loaded, everything matches."""
        if self.pattern is None:
            return True
        return bool(self.pattern.search(record.title))
