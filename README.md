# transcriptfeed-python

Official Python SDK (sync + async via `httpx`) for the [TranscriptFeed](https://transcriptfeed.com) YouTube Transcript API (v1.0.0).

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/transcriptfeed/transcriptfeed-python/blob/main/notebooks/youtube_transcript_rag_pipeline.ipynb)

- Homepage: <https://transcriptfeed.com>
- API Docs & OpenAPI 3.1: <https://transcriptfeed.com/docs>
- Pricing: <https://transcriptfeed.com/pricing>
- MCP Server Guide: <https://transcriptfeed.com/mcp-guide>
- Dify Marketplace Plugin: <https://marketplace.dify.ai/plugin/transcriptfeed/transcriptfeed>

> TranscriptFeed is an independent API service unaffiliated with Google LLC or YouTube.

## Installation

Install directly from GitHub (`v0.1.0`) or via PyPI once published:

```bash
pip install "git+https://github.com/transcriptfeed/transcriptfeed-python.git@v0.1.0"
```

Requires Python 3.10+.

## Quickstart (Sync & Async)

```python
import os
from transcriptfeed import TranscriptFeedClient

with TranscriptFeedClient(os.environ["TRANSCRIPTFEED_API_KEY"]) as client:
    transcript = client.get_transcript(
        "M7lc1UVf-VE",
        lang="en,auto",
        format="json",
        strip_noise=True,
        chunk_tokens=512,
        overlap_tokens=64,
        include_segments=False,
        idempotency_key="ingest-M7lc1UVf-VE-v1",
    )
    print(transcript["title"], len(transcript["chunks"]), transcript["credits_charged"])
```

Async usage with `AsyncTranscriptFeedClient`:

```python
import asyncio
import os
from transcriptfeed import AsyncTranscriptFeedClient

async def main() -> None:
    async with AsyncTranscriptFeedClient(os.environ["TRANSCRIPTFEED_API_KEY"]) as client:
        latest = await client.get_channel_latest("@GoogleDevelopers", include_shorts=False)
        for item in latest["items"][:5]:
            print(item["video_id"], item["title"])

asyncio.run(main())
```

## Covered Endpoints

- `get_account()` — `GET /v1/account` (`0 cr`)
- `get_transcript()` — `GET /v1/youtube/transcript` (`1 cr` live / `0.5 cr` cached; returns dict for JSON or `str` for `markdown`/`srt`/`text`)
- `batch_transcripts()` — `POST /v1/youtube/transcripts/batch` (mutually exclusive `video_ids`, `playlist`, or `channel`; `0 cr` discovery)
- `get_video()` — `GET /v1/youtube/video` (`1 cr` live / `0.5 cr` cached)
- `get_channel_latest()` — `GET /v1/youtube/channel/latest` (`0 cr` direct RSS)
- `list_channel_videos()` — `GET /v1/youtube/channel/videos` (`1 cr` live / `0.5 cr` cached)
- `get_playlist()` — `GET /v1/youtube/playlist` (`1 cr` live / `0.5 cr` cached)
- `search_videos()` — `GET /v1/youtube/search` (`1 cr` live / `0.5 cr` cached)
- `get_comments()` — `GET /v1/youtube/comments` (`1 cr` live / `0.5 cr` cached; `0 cr` when comments disabled)
- `list_monitors()`, `create_monitor()`, `get_monitor()`, `update_monitor()`, `delete_monitor()`, `test_monitor()`, `list_monitor_deliveries()`, `rotate_monitor_secret()` — `/v1/monitors` (Beta, `0.125 cr/poll`)

Pass `auth_mode="x-api-key"` to authenticate with `X-API-Key` (the default is `Authorization: Bearer`). Pass `idempotency_key="..."` on `get_transcript` and `batch_transcripts` for 24-hour idempotent replay.

## Error Handling

Non-2xx responses raise `APIError` with `status_code`, `code`, `message`, `request_id`, `credits_charged`, `operation_id`, `retry_after`, `available_languages`, `details`, `upgrade_url`, `credits_remaining`, and `recommended_pack`.

- On confirmed non-billed 4xx/5xx responses, `credits_charged == 0`.
- On unconfirmed billing settlement responses (HTTP `503` or HTTP `409 idempotency_settlement_pending`), `credits_charged` is `None` and `operation_id` is populated. Retry safely using the same `idempotency_key`.

## Pricing Summary

- **Trial:** `100 cr` for 90 days, no card required.
- **Non-expiring PAYG packs:** `$10 / 5K cr` (`$2.00/1K`), `$35 / 25K cr` (`$1.40/1K`), `$110 / 100K cr` (`$1.10/1K`), `$450 / 500K cr` (`$0.90/1K`).
- **Cache hits:** `0.5 cr` (50% discount).
- **Direct RSS & confirmed errors:** `0 cr` on confirmed 4xx/5xx errors and direct `GET /v1/youtube/channel/latest` lookups (within daily caps).
- **Opt-in Whisper STT fallback:** `6 cr/min` (`0.1 cr/s`, 10s minimum, up to 45 min) on paid accounts.
- **Channel Monitors (Beta):** `0.125 cr/poll`.

## Google Colab Notebook

Open [notebooks/youtube_transcript_rag_pipeline.ipynb](notebooks/youtube_transcript_rag_pipeline.ipynb) directly in Colab for transcript fetching, chapter-aware RAG chunking, batch playlist extraction, and 0-cr RSS polling.

## Development

```bash
uv run --extra dev pytest -v
```

## License

MIT
