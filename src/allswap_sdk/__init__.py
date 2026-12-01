"""AllSwap Partner API v2 Python SDK (HTTPX) and 49-chain address validator."""

from .client import (
    DEFAULT_BASE_URL,
    AllSwapAPIError,
    AsyncAllSwapClient,
    SyncAllSwapClient,
)
from .validator import (
    CHAIN_SPECS,
    AddressValidationResult,
    ChainSpec,
    list_supported_chains,
    resolve_chain,
    validate_address,
)

__all__ = [
    "AllSwapAPIError",
    "AddressValidationResult",
    "AsyncAllSwapClient",
    "CHAIN_SPECS",
    "ChainSpec",
    "DEFAULT_BASE_URL",
    "SyncAllSwapClient",
    "list_supported_chains",
    "resolve_chain",
    "validate_address",
]

__version__ = "0.1.0"
