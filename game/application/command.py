from abc import ABC, abstractmethod

from game.application.game_facade import GameFacade


class Command(ABC):
    @abstractmethod
    def execute(self, receiver: GameFacade) -> str:
        ...
