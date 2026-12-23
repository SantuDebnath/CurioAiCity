from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True, slots=True)
class Article:
    id: str
    title: str
    url: str
    source: str
    published_at: datetime

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("Article title cannot be empty")

