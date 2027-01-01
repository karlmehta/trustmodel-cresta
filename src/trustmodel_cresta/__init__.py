"""TrustModel trust scoring for Cresta conversations."""
from .bridge import collector_config
from .scorer import score_conversation

__all__ = ["collector_config", "score_conversation"]
__version__ = "0.2.0"
