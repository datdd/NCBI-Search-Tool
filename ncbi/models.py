from dataclasses import dataclass

@dataclass
class SequenceRecord:
    accession: str
    title: str
    length: str
    update_date: str
    authors: str
    journal: str
