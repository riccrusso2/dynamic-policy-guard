import hashlib
from .base import RedactionStrategy

class HashStrategy(RedactionStrategy):
    
    @property
    def name(self) -> str:
        return "HASH"
    
    def apply(self, value: str) -> str:
        hash_obj = hashlib.sha256(value.encode('utf-8'))
        hash_hex = hash_obj.hexdigest()
        return f"[HASH:{hash_hex}]"

