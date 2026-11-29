from abc import ABC, abstractmethod

from game.application.command import Command


class Handler(ABC):
    def __init__(self, next_handler: "Handler | None" = None) -> None:
        self._next = next_handler

    @abstractmethod
    def handle(self, line: str) -> Command:
        ...
