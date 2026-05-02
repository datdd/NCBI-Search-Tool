import csv
import os
from .models import SequenceRecord

class CSVExporter:
    def __init__(self, output_file: str):
        self.output_file = output_file
        self.fieldnames = ['accession', 'title', 'length', 'update_date', 'authors', 'journal']
        self._init_file()

    def _init_file(self):
        # Create or overwrite the file with headers
        with open(self.output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.fieldnames)
            writer.writeheader()

    def append(self, record: SequenceRecord):
        # Append single record to file
        with open(self.output_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.fieldnames)
            writer.writerow({
                'accession': record.accession,
                'title': record.title,
                'length': record.length,
                'update_date': record.update_date,
                'authors': record.authors,
                'journal': record.journal
            })
