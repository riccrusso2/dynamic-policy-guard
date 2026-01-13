from abc import ABC, abstractmethod


class RedactionStrategy(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @abstractmethod
    def apply(self, value: str) -> str:
        pass
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}')"