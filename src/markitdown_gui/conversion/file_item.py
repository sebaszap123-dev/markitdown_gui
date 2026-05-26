from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path


class ConversionStatus(Enum):
    PENDING = auto()
    CONVERTING = auto()
    DONE = auto()
    ERROR = auto()


@dataclass
class FileItem:
    path: Path
    status: ConversionStatus = ConversionStatus.PENDING
    markdown: str = ""
    error_message: str = ""
    file_size_bytes: int = 0

    @property
    def display_name(self) -> str:
        return self.path.name

    @property
    def format_badge(self) -> str:
        ext = self.path.suffix.upper().lstrip(".")
        return ext if ext else "FILE"
