"""Async (HTTPX / optional aiohttp) and sync clients for AllSwap Partner API v2."""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://api.allswap.io"


class AllSwapAPIError(RuntimeError):
    """Raised when the AllSwap Partner API v2 returns a 4xx/5xx HTTP response."""

    def __init__(self, status_code: int, detail: Any) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"AllSwap API error ({status_code}): {detail}")


class _BaseClient:
    """Shared request-building and error-handling logic for AllSwap Partner API v2."""

    def __init__(
        self,
        *,
        base_url: str = DEFAULT_BASE_URL,
        api_key: str | None = None,
        key_id: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key if api_key is not None else os.getenv("ALLSWAP_API_KEY")
        self.key_id = key_id if key_id is not None else os.getenv("ALLSWAP_KEY_ID")
        self.timeout = timeout

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        if self.key_id:
            headers["X-Key-Id"] = self.key_id
        if extra:
            headers.update(extra)
        return headers

    @staticmethod
    def _clean_params(params: dict[str, Any] | None) -> dict[str, Any] | None:
        cleaned = {k: v for k, v in (params or {}).items() if v is not None}
        return cleaned or None

    @staticmethod
    def _preview_payload(
        from_asset_id: str,
        to_asset_id: str,
        amount: str,
        payment_mode: str | None,
        swap_type: str | None,
        slippage_bps: int | None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "fromAssetId": from_asset_id,
            "toAssetId": to_asset_id,
            "amount": amount,
        }
        if payment_mode is not None:
            payload["paymentMode"] = payment_mode
        if swap_type is not None:
            payload["swapType"] = swap_type
        if slippage_bps is not None:
            payload["slippageBps"] = slippage_bps
        return payload

    @staticmethod
    def _quote_payload(
        from_asset_id: str,
        to_asset_id: str,
        amount: str,
        recipient: dict[str, Any],
        client_intent_key: str,
        payment_mode: str | None,
        swap_type: str | None,
        slippage_bps: int | None,
    ) -> dict[str, Any]:
        payload = _BaseClient._preview_payload(
            from_asset_id, to_asset_id, amount, payment_mode, swap_type, slippage_bps
        )
        payload["recipient"] = recipient
        payload["clientIntentKey"] = client_intent_key
        return payload

    @staticmethod
    def _parse_httpx_response(response: httpx.Response) -> Any:
        if response.status_code >= 400:
            try:
                detail: Any = response.json()
            except ValueError:
                detail = response.text
            raise AllSwapAPIError(response.status_code, detail)
        return response.json()


class AsyncAllSwapClient(_BaseClient):
    """Asynchronous AllSwap Partner API v2 client built on ``httpx.AsyncClient``."""

    def __init__(
        self,
        *,
        base_url: str = DEFAULT_BASE_URL,
        api_key: str | None = None,
        key_id: str | None = None,
        timeout: float = 30.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        super().__init__(base_url=base_url, api_key=api_key, key_id=key_id, timeout=timeout)
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            transport=transport,
        )

    async def __aenter__(self) -> AsyncAllSwapClient:
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the underlying ``httpx.AsyncClient``."""
        await self._client.aclose()

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> Any:
        response = await self._client.request(
            method,
            path,
            params=self._clean_params(params),
            json=json_body,
            headers=self._headers(extra_headers),
        )
        return self._parse_httpx_response(response)

    async def list_assets(self) -> Any:
        """GET /v2/assets - List supported swap assets."""
        return await self._request("GET", "/v2/assets")

    async def preview_quote(
        self,
        *,
        from_asset_id: str,
        to_asset_id: str,
        amount: str,
        payment_mode: str | None = None,
        swap_type: str | None = None,
        slippage_bps: int | None = None,
    ) -> Any:
        """POST /v2/quote-previews - Preview a non-binding swap quote."""
        return await self._request(
            "POST",
            "/v2/quote-previews",
            json_body=self._preview_payload(
                from_asset_id, to_asset_id, amount, payment_mode, swap_type, slippage_bps
            ),
        )

    async def create_quote(
        self,
        *,
        from_asset_id: str,
        to_asset_id: str,
        amount: str,
        recipient: dict[str, Any],
        client_intent_key: str,
        payment_mode: str | None = None,
        swap_type: str | None = None,
        slippage_bps: int | None = None,
    ) -> Any:
        """POST /v2/quotes - Create a READY quote."""
        return await self._request(
            "POST",
            "/v2/quotes",
            json_body=self._quote_payload(
                from_asset_id,
                to_asset_id,
                amount,
                recipient,
                client_intent_key,
                payment_mode,
                swap_type,
                slippage_bps,
            ),
        )

    async def create_order(
        self,
        *,
        quote_id: str,
        client_intent_key: str,
        idempotency_key: str | None = None,
    ) -> Any:
        """POST /v2/orders - Create an order from a READY quote."""
        extra = {"Idempotency-Key": idempotency_key} if idempotency_key else None
        return await self._request(
            "POST",
            "/v2/orders",
            json_body={"quoteId": quote_id, "clientIntentKey": client_intent_key},
            extra_headers=extra,
        )

    async def get_order(self, order_id: str) -> Any:
        """GET /v2/orders/{orderId} - Retrieve order status."""
        return await self._request("GET", f"/v2/orders/{order_id}")

    async def list_orders(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        status: str | None = None,
        client_intent_key: str | None = None,
    ) -> Any:
        """GET /v2/orders - List partner orders."""
        return await self._request(
            "GET",
            "/v2/orders",
            params={
                "limit": limit,
                "cursor": cursor,
                "status": status,
                "clientIntentKey": client_intent_key,
            },
        )


class SyncAllSwapClient(_BaseClient):
    """Synchronous AllSwap Partner API v2 client built on ``httpx.Client``."""

    def __init__(
        self,
        *,
        base_url: str = DEFAULT_BASE_URL,
        api_key: str | None = None,
        key_id: str | None = None,
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        super().__init__(base_url=base_url, api_key=api_key, key_id=key_id, timeout=timeout)
        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            transport=transport,
        )

    def __enter__(self) -> SyncAllSwapClient:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying ``httpx.Client``."""
        self._client.close()

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> Any:
        response = self._client.request(
            method,
            path,
            params=self._clean_params(params),
            json=json_body,
            headers=self._headers(extra_headers),
        )
        return self._parse_httpx_response(response)

    def list_assets(self) -> Any:
        """GET /v2/assets - List supported swap assets."""
        return self._request("GET", "/v2/assets")

    def preview_quote(
        self,
        *,
        from_asset_id: str,
        to_asset_id: str,
        amount: str,
        payment_mode: str | None = None,
        swap_type: str | None = None,
        slippage_bps: int | None = None,
    ) -> Any:
        """POST /v2/quote-previews - Preview a non-binding swap quote."""
        return self._request(
            "POST",
            "/v2/quote-previews",
            json_body=self._preview_payload(
                from_asset_id, to_asset_id, amount, payment_mode, swap_type, slippage_bps
            ),
        )

    def get_order(self, order_id: str) -> Any:
        """GET /v2/orders/{orderId} - Retrieve order status."""
        return self._request("GET", f"/v2/orders/{order_id}")
