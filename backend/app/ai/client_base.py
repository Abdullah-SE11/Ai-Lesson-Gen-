from __future__ import annotations

from abc import ABC, abstractmethod

from app.ai.types import GenerateInput, GenerateOutput


class AIClient(ABC):
    @abstractmethod
    async def generate(self, inp: GenerateInput) -> GenerateOutput:
        raise NotImplementedError

