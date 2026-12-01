# allswap-python

MIT-licensed asynchronous and synchronous Python SDK for the [AllSwap Partner API v2](https://allswap.io/docs) (`https://allswap.io/docs/partner-v2.openapi.json`), built on **[HTTPX](https://www.python-httpx.org/)** (with optional `aiohttp` transport support) and bundled with a zero-API-key **49-chain address & memo/tag validator**.

## Features

- **`AsyncAllSwapClient`**: Built on `httpx.AsyncClient` with persistent connection pooling, context manager support, `Bearer` + `X-Key-Id` auth, and `Idempotency-Key` support.
- **`SyncAllSwapClient`**: Synchronous `httpx.Client` wrapper for scripts and CLI tools.
- **`AiohttpAllSwapClient`**: Optional `aiohttp.ClientSession`-backed async client (`pip install "allswap-sdk[aiohttp]"`).
- **Local 49-Chain Validator**: `validate_address(chain, address, memo=None)` & `list_supported_chains()` with EIP-55 warnings and Memo/Destination-Tag safety checks.

## Quick Start (HTTPX Async)

```python
import asyncio
from allswap_sdk import AsyncAllSwapClient, validate_address

async def main() -> None:
    check = validate_address("xrp", "rEb8TK3gBgk5auZkwc6sHnwrGVJH8DuaLh")
    print(check.valid, check.warnings)

    async with AsyncAllSwapClient(
        api_key="your-secret",
        key_id="ak_live_your_key_id",
    ) as client:
        assets = await client.list_assets()
        print(assets)

asyncio.run(main())
```

## Links

- Documentation: https://allswap.io/docs
- OpenAPI 3.1.0 Spec: https://allswap.io/docs/partner-v2.openapi.json
- Web Address Validator: https://allswap.io/tools/address-validator
- License: MIT
