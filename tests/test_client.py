from __future__ import annotations

import asyncio
import json

import httpx
import pytest

from transcriptfeed import APIError, AsyncTranscriptFeedClient, TranscriptFeedClient

SAMPLE_MONITOR = {
    "id": "mon_1",
    "channel_id": "UC_x5XG1OV2P6uZZ5FSM9Ttw",
    "channel_handle": "@GoogleDevelopers",
    "channel_title": "Google for Developers",
    "webhook_url": "https://example.com/hook",
    "signing_secret_prefix": "whsec_tf_ab",
    "signing_secret_version": 1,
    "destination_version": 1,
    "include_shorts": True,
    "auto_transcript": False,
    "transcript_lang": "en,auto",
    "chunk_tokens": None,
    "enabled": True,
    "poll_interval_minutes": 30,
    "last_polled_at": None,
    "next_poll_at": "2026-01-01T00:30:00Z",
    "last_error": None,
    "consecutive_failures": 0,
    "delivery_consecutive_failures": 0,
    "circuit_open_until": None,
    "created_at": "2026-01-01T00:00:00Z",
    "updated_at": "2026-01-01T00:00:00Z",
}


def handler(request: httpx.Request) -> httpx.Response:
    path = request.url.path
    method = request.method

    if path == "/v1/account" and method == "GET":
        assert request.headers.get("Authorization") == "Bearer tf_test"
        return httpx.Response(
            200,
            json={
                "person_id": "per_1",
                "email": "dev@example.com",
                "tier": "Starter",
                "account_tier": "standard",
                "balance_credits": 100,
                "balance_micro_credits": 100000,
                "lifetime_purchased_cents": 1000,
                "credits_expire": False,
                "trial_expires_at": None,
                "rate_limit": {"qps": 5, "concurrency": 6, "upstream_concurrency": 4},
                "stt_fallback_enabled": True,
                "stt_configured": True,
                "billing_exempt": False,
                "suspended": False,
            },
            headers={"X-Request-Id": "req_1", "X-Credits-Used": "0"},
        )

    if path == "/v1/youtube/transcript" and method == "GET":
        if request.url.params.get("format") == "markdown":
            return httpx.Response(
                200,
                text="# Demo\n\n[00:00] Hello",
                headers={"Content-Type": "text/markdown; charset=utf-8"},
            )
        if request.url.params.get("video") == "unconfirmed":
            return httpx.Response(
                503,
                json={
                    "error": {
                        "code": "settlement_unconfirmed",
                        "message": "Retry safely with same Idempotency-Key",
                        "request_id": "req_503",
                        "operation_id": "op_123",
                    }
                },
            )
        assert request.headers.get("Idempotency-Key") == "idem-1"
        assert request.url.params.get("chunk_tokens") == "512"
        assert request.url.params.get("include_segments") == "false"
        return httpx.Response(
            200,
            json={
                "video_id": "M7lc1UVf-VE",
                "title": "Demo",
                "channel": "Google for Developers",
                "language": "en",
                "transcript_source": "native_caption",
                "duration_seconds": 120,
                "format": "json",
                "chunks": [
                    {
                        "index": 0,
                        "start": 0,
                        "end": 30,
                        "timestamp_url": "https://www.youtube.com/watch?v=M7lc1UVf-VE&t=0s",
                        "approx_tokens": 18,
                        "text": "Hello",
                    }
                ],
                "cached": True,
                "credits_charged": 0.5,
            },
            headers={"Idempotent-Replayed": "true", "X-Cache": "HIT"},
        )

    if path == "/v1/youtube/transcripts/batch" and method == "POST":
        body = json.loads(request.content.decode())
        assert body["playlist"] == "PL123"
        assert body["limit"] == 10
        assert request.headers.get("Idempotency-Key") == "batch-1"
        return httpx.Response(
            200,
            json={
                "results": [
                    {
                        "video_id": "M7lc1UVf-VE",
                        "status": "ok",
                        "cached": True,
                        "credits_charged": 0.5,
                    }
                ],
                "summary": {"total": 1, "succeeded": 1, "failed": 0, "cached": 1},
                "format": "json",
                "source": {"type": "playlist", "id": "PL123"},
                "credits_charged": 0.5,
            },
        )

    if path == "/v1/youtube/video" and method == "GET":
        if request.url.params.get("video") == "limited":
            return httpx.Response(
                429,
                headers={"Retry-After": "4"},
                json={
                    "error": {
                        "code": "rate_limited",
                        "message": "Too many requests",
                        "request_id": "req_429",
                        "credits_charged": 0,
                        "recommended_pack": "growth_pack",
                    }
                },
            )
        return httpx.Response(
            200,
            json={
                "video_id": "M7lc1UVf-VE",
                "title": "Demo",
                "channel_id": "UC1",
                "channel_title": "Ch",
                "published_at": None,
                "duration_seconds": 120,
                "view_count": 1000,
                "available_languages": ["en"],
                "chapters": [],
                "cached": False,
                "credits_charged": 1,
            },
        )

    if path == "/v1/youtube/channel/latest":
        return httpx.Response(
            200,
            json={
                "channel_id": "UC1",
                "count": 1,
                "fetched_at": "2026-01-01T00:00:00Z",
                "items": [],
                "cached": False,
                "credits_charged": 0,
            },
        )

    if path == "/v1/youtube/channel/videos":
        return httpx.Response(
            200,
            json={
                "channel_id": "UC1",
                "items": [],
                "next_cursor": None,
                "has_more": False,
                "cached": False,
                "credits_charged": 1,
            },
        )

    if path == "/v1/youtube/playlist":
        return httpx.Response(
            200,
            json={
                "playlist_id": "PL123",
                "items": [],
                "next_cursor": None,
                "has_more": False,
                "cached": False,
                "credits_charged": 1,
            },
        )

    if path == "/v1/youtube/search":
        assert request.url.params.get("duration") == "long"
        return httpx.Response(
            200,
            json={
                "query": "rag",
                "items": [],
                "next_cursor": None,
                "has_more": False,
                "cached": False,
                "credits_charged": 1,
            },
        )

    if path == "/v1/youtube/comments":
        return httpx.Response(
            200,
            json={
                "video_id": "M7lc1UVf-VE",
                "sort": "top",
                "comments_disabled": True,
                "total_comment_count": 0,
                "items": [],
                "next_cursor": None,
                "has_more": False,
                "cached": False,
                "credits_charged": 0,
            },
        )

    if path == "/v1/monitors" and method == "GET":
        return httpx.Response(
            200,
            json={
                "items": [SAMPLE_MONITOR],
                "limits": {
                    "tier": "Starter",
                    "max_monitors": 5,
                    "min_poll_interval_minutes": 30,
                    "auto_transcript_allowed": True,
                },
                "active_count": 1,
                "total_count": 1,
            },
        )

    if path == "/v1/monitors" and method == "POST":
        return httpx.Response(
            201,
            json={"monitor": SAMPLE_MONITOR, "signing_secret": "whsec_tf_secret"},
        )

    if path == "/v1/monitors/mon_1" and method == "GET":
        return httpx.Response(200, json=SAMPLE_MONITOR)

    if path == "/v1/monitors/mon_1" and method == "PATCH":
        payload = json.loads(request.content.decode())
        assert "chunk_tokens" in payload and payload["chunk_tokens"] is None
        return httpx.Response(200, json=SAMPLE_MONITOR)

    if path == "/v1/monitors/mon_1" and method == "DELETE":
        return httpx.Response(204)

    if path == "/v1/monitors/mon_1/test" and method == "POST":
        return httpx.Response(
            202,
            json={
                "delivery": {
                    "id": "del_1",
                    "monitor_id": "mon_1",
                    "event_type": "monitor.test",
                    "video_id": None,
                    "destination_version": 1,
                    "status": "delivered",
                    "transcript_status": "not_requested",
                    "http_status": 200,
                    "attempts": 1,
                    "next_attempt_at": None,
                    "latency_ms": 20,
                    "error_message": None,
                    "payload_summary": {},
                    "created_at": "2026-01-01T00:00:00Z",
                    "delivered_at": "2026-01-01T00:00:00Z",
                    "terminal_at": "2026-01-01T00:00:00Z",
                },
                "delivered": True,
                "http_status": 200,
                "latency_ms": 20,
                "error_message": None,
            },
        )

    if path == "/v1/monitors/mon_1/deliveries" and method == "GET":
        return httpx.Response(
            200,
            json={"monitor_id": "mon_1", "items": [], "next_cursor": None, "has_more": False},
        )

    if path == "/v1/monitors/mon_1/rotate-secret" and method == "POST":
        return httpx.Response(
            200,
            json={"monitor": SAMPLE_MONITOR, "signing_secret": "whsec_tf_rotated"},
        )

    return httpx.Response(404, json={"error": {"code": "not_found", "message": path}})


def test_sync_client_all_endpoints() -> None:
    transport = httpx.MockTransport(handler)
    with TranscriptFeedClient("tf_test", http_client=httpx.Client(transport=transport)) as client:
        acct = client.get_account()
        assert acct["balance_credits"] == 100
        assert client.last_response_meta is not None
        assert client.last_response_meta.request_id == "req_1"

        tr = client.get_transcript(
            "M7lc1UVf-VE",
            lang="en,auto",
            format="json",
            strip_noise=True,
            chunk_tokens=512,
            overlap_tokens=64,
            include_segments=False,
            idempotency_key="idem-1",
        )
        assert isinstance(tr, dict) and tr["credits_charged"] == 0.5
        assert client.last_response_meta.idempotent_replayed is True

        md = client.get_transcript("M7lc1UVf-VE", format="markdown")
        assert isinstance(md, str) and md.startswith("# Demo")

        with pytest.raises(ValueError):
            client.batch_transcripts(video_ids=["a"], playlist="PL123")

        batch = client.batch_transcripts(playlist="PL123", limit=10, idempotency_key="batch-1")
        assert batch["summary"]["succeeded"] == 1

        assert client.get_video("M7lc1UVf-VE")["duration_seconds"] == 120
        assert client.get_channel_latest("@GoogleDevelopers")["credits_charged"] == 0
        assert client.list_channel_videos("UC1", tab="videos", sort="latest")["has_more"] is False
        assert client.get_playlist("PL123", limit=50)["playlist_id"] == "PL123"
        assert client.search_videos("rag", duration="long")["query"] == "rag"
        assert client.get_comments("M7lc1UVf-VE")["comments_disabled"] is True

        assert client.list_monitors()["active_count"] == 1
        created = client.create_monitor(channel="@demo", webhook_url="https://example.com/hook")
        assert created["signing_secret"] == "whsec_tf_secret"
        assert client.get_monitor("mon_1")["id"] == "mon_1"
        assert client.update_monitor("mon_1", chunk_tokens=None)["id"] == "mon_1"
        assert client.test_monitor("mon_1")["delivered"] is True
        assert client.list_monitor_deliveries("mon_1", limit=10)["monitor_id"] == "mon_1"
        assert client.rotate_monitor_secret("mon_1")["signing_secret"] == "whsec_tf_rotated"
        assert client.delete_monitor("mon_1") is None

        with pytest.raises(APIError) as rate_exc:
            client.get_video("limited")
        assert rate_exc.value.status_code == 429
        assert rate_exc.value.credits_charged == 0
        assert rate_exc.value.retry_after == 4.0
        assert rate_exc.value.recommended_pack == "growth_pack"

        with pytest.raises(APIError) as pending_exc:
            client.get_transcript("unconfirmed")
        assert pending_exc.value.status_code == 503
        assert pending_exc.value.credits_charged is None
        assert pending_exc.value.operation_id == "op_123"


def test_async_client_and_x_api_key() -> None:
    async def run() -> None:
        def alt_handler(request: httpx.Request) -> httpx.Response:
            assert request.headers.get("X-API-Key") == "tf_async"
            assert "Authorization" not in request.headers
            return httpx.Response(200, json={"items": [], "limits": {"tier": "Trial", "max_monitors": 1, "min_poll_interval_minutes": 180, "auto_transcript_allowed": False}, "active_count": 0, "total_count": 0})

        async with AsyncTranscriptFeedClient(
            "tf_async",
            auth_mode="x-api-key",
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(alt_handler)),
        ) as client:
            res = await client.list_monitors()
            assert res["limits"]["tier"] == "Trial"

        async with AsyncTranscriptFeedClient(
            "tf_test",
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
        ) as client:
            acct = await client.get_account()
            assert acct["tier"] == "Starter"
            tr = await client.get_transcript(
                "M7lc1UVf-VE",
                chunk_tokens=512,
                include_segments=False,
                idempotency_key="idem-1",
            )
            assert isinstance(tr, dict) and tr["cached"] is True
            assert (await client.get_channel_latest("@GoogleDevelopers"))["credits_charged"] == 0
            assert await client.delete_monitor("mon_1") is None

    asyncio.run(run())
