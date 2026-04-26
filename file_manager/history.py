"""
History module - saves and loads operation history to/from CSV file.
Demonstrates file reading and writing requirement.
"""

import csv
import os
from datetime import datetime
from pathlib import Path


class History:
    """
    Manages operation history using a CSV file.
    Demonstrates composition: FileManager HAS-A History object.
    """

    def __init__(self, filepath: str = "history.csv"):
        self.__filepath = Path(filepath)
        self.__records = []
        self._load()

    def _load(self):
        """Load existing history from CSV file."""
        if self.__filepath.exists():
            try:
                with open(self.__filepath, newline="", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    self.__records = list(reader)
            except Exception:
                self.__records = []

    def add(self, operation: str, details: str, status: str = "success"):
        """Record a new operation."""
        record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operation": operation,
            "details": details,
            "status": status,
        }
        self.__records.append(record)
        self._save()

    def _save(self):
        """Write all records to CSV file."""
        fieldnames = ["timestamp", "operation", "details", "status"]
        with open(self.__filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.__records)

    def get_all(self) -> list:
        """Return all history records."""
        return list(self.__records)

    def clear(self):
        """Clear all history."""
        self.__records = []
        self._save()

    def __len__(self):
        return len(self.__records)
