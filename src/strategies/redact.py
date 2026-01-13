from .base import RedactionStrategy


class RedactStrategy(RedactionStrategy):
    
    @property
    def name(self) -> str:
        return "REDACT"
    
    def apply(self, value: str) -> str:
        return "[REDACTED]"
