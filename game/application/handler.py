from abc import ABC, abstractmethod

from game.application.command import Command


class Handler(ABC):
    usage: dict[str, str]

    def __init__(self, next_handler: "Handler | None" = None) -> None:
        self._next = next_handler

    def handle(self, line: str) -> Command:
        words = line.split()
        if not words:
            raise ValueError("Введите команду. Справка: help")
        verb = words[0]
        if verb in self.usage:
            return self.parse(words)
        if self._next is not None:
            return self._next.handle(line)
        raise ValueError(f"Неизвестная команда: {verb}")

    @abstractmethod
    def parse(self, words: list[str]) -> Command:
        ...
