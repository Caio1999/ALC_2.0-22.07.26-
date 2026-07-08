from abc import ABC, abstractmethod
from typing import List
from src.core.schema_models import CoreRecord

class BaseParser(ABC):
    @abstractmethod
    def parse(self, path: str) -> List[CoreRecord]:
        """Parse a raw file and return a list of CoreRecords."""
        pass