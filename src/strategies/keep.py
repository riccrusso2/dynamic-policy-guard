from .base import RedactionStrategy



class KeepStrategy(RedactionStrategy):
    
    @property
    def name(self) -> str:
        return "KEEP"
    
    def apply(self, value: str) -> str:
        return value

