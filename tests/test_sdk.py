"""Tests for AsyncAllSwapClient, SyncAllSwapClient, and local 49-chain validator."""

from __future__ import annotations

import json
import httpx
import pytest

from allswap_sdk import (
    AllSwapAPIError,
    AsyncAllSwapClient,
    SyncAllSwapClient,
    list_supported_chains,
    validate_address,
)


def _async_transport() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v2/assets" and request.method == "GET":
            return httpx.Response(200, json={"assets": [{"assetId": "btc:btc", "symbol": "BTC"}]})
        if request.url.path == "/v2/quote-previews" and request.method == "POST":
            body = json.loads(request.content.decode())
            assert body["fromAssetId"] == "btc:btc"
            assert request.headers.get("authorization") == "Bearer sec-123"
            assert request.headers.get("x-key-id") == "ak_test_1"
            return httpx.Response(200, json={"quoteKind": "PREVIEW", "amountOutExpected": "15.2"})
        if request.url.path == "/v2/orders" and request.method == "POST":
            assert request.headers.get("idempotency-key") == "idem-99"
            return httpx.Response(202, json={"orderId": "ord_42", "status": "ACCEPTED"})
        if request.url.path == "/v2/orders/ord_42" and request.method == "GET":
            return httpx.Response(200, json={"orderId": "ord_42", "status": "COMPLETED"})
        return httpx.Response(404, json={"error": "not_found"})

    return httpx.MockTransport(handler)


@pytest.mark.asyncio
async def test_async_httpx_client_lifecycle_and_errors() -> None:
    async with AsyncAllSwapClient(
        api_key="sec-123",
        key_id="ak_test_1",
        transport=_async_transport(),
    ) as client:
        assets = await client.list_assets()
        assert assets["assets"][0]["symbol"] == "BTC"

        preview = await client.preview_quote(
            from_asset_id="btc:btc",
            to_asset_id="eth:eth",
            amount="0.5",
        )
        assert preview["amountOutExpected"] == "15.2"

        order = await client.create_order(
            quote_id="q_1",
            client_intent_key="intent-1",
            idempotency_key="idem-99",
        )
        assert order["orderId"] == "ord_42"

        status = await client.get_order("ord_42")
        assert status["status"] == "COMPLETED"

        with pytest.raises(AllSwapAPIError) as exc_info:
            await client.get_order("missing")
        assert exc_info.value.status_code == 404


def test_sync_client_and_validator() -> None:
    with SyncAllSwapClient(transport=_async_transport()) as client:
        assets = client.list_assets()
        assert assets["assets"][0]["assetId"] == "btc:btc"

    assert len(list_supported_chains()) >= 46
    xrp = validate_address("xrp", "rEb8TK3gBgk5auZkwc6sHnwrGVJH8DuaLh")
    assert xrp.valid is True
    assert xrp.memo_policy == "recommended"
    assert len(xrp.warnings) == 1
