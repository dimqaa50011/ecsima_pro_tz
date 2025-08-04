from abc import ABC
from typing import ClassVar


class BaseTenderParser(ABC):
    base_url: ClassVar[str]

    async def start(self, max_tenders: int): ...
