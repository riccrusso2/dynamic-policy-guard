from .base import RedactionStrategy
from .redact import RedactStrategy
from .keep import KeepStrategy
from .hash import HashStrategy
from .mask import MaskLast4Strategy


class StrategyRegistry:
    strategies: dict[str, RedactionStrategy] = {
        "REDACT": RedactStrategy(),
        "HASH": HashStrategy(),
        "MASK_LAST_4": MaskLast4Strategy(),
        "KEEP": KeepStrategy(),
    }
    
    @classmethod
    def get_strategy(cls, name: str) -> RedactionStrategy:
        strategy = cls.strategies.get(name.upper())
        if strategy is None:
            available = ", ".join(cls.strategies.keys())
            raise ValueError(
                f"strategia non conosciuta '{name}"
            )
        return strategy
    
    @classmethod
    def liststrategies(cls) -> list[str]:
        return list(cls.strategies.keys())