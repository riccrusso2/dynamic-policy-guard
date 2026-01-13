

import hashlib
from .base import RedactionStrategy


class MaskLast4Strategy(RedactionStrategy):
    """
    Mostra solo gli ultimi 4 caratteri, maschera il resto.
    """
    
    @property
    def name(self) -> str:
        return "MASK_LAST_4"
    
    def apply(self, value: str) -> str:
        if len(value) <= 4:
            return value
        
        last_4 = value[-4:]
        masked_part = "*" * (len(value) - 4)
        return f"{masked_part}{last_4}"
