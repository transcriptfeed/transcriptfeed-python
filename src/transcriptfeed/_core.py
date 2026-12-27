from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Sequence
from urllib.parse import quote

import httpx

from .errors import APIError
from .types import ResponseMeta

DEFAULT_BASE_URL = "https://transcriptfeed.com"
VERSION = "0.1.0"
DEFAULT_USER_AGENT = f"transcriptfeed-python/{VERSION}"
_UNSET: Any = object()


def normalize_base_url(base_url: str) -> str:
    return base_url.strip().rstrip("/") or DEFAULT_BASE_URL


def build_headers(
    api_key: str,
    *,
    auth_mode: str = "bearer",
    user_agent: str = DEFAULT_USER_AGENT,
    idempotency_key: Optional[str] = None,
    extra_headers: Optional[Mapping[str, str]] = None,
) -> Dict[str, str]:
    headers: Dict[str, str] = {"User-Agent": user_agent}
    key = api_key.strip()
    if key:
        if auth_mode == "x-api-key":
            headers["X-API-Key"] = key
        else:
            headers["Authorization"] = f"Bearer {key}"
    if idempotency_key is not None and idempotency_key.strip():
        headers["Idempotency-Key"] = idempotency_key.strip()
    if extra_headers:
        headers.update(extra_headers)
    return headers


def compact_params(values: Mapping[str, Any]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for key, value in values.items():
        if value is None:
            continue
        if isinstance(value, bool):
            out[key] = "true" if value else "false"
        elif isinstance(value, str):
            stripped = value.strip()
            if stripped:
                out[key] = stripped
        else:
            out[key] = str(value)
    return out


def build_batch_payload(
    *,
    video_ids: Optional[Sequence[str]] = None,
    playlist: Optional[str] = None,
    channel: Optional[str] = None,
    tab: Optional[str] = None,
    sort: Optional[str] = None,
    limit: Optional[int] = None,
    lang: Optional[str] = None,
    format: Optional[str] = None,
    strip_noise: Optional[bool] = None,
    include_timestamps: Optional[bool] = None,
    chunk_tokens: Optional[int] = None,
    overlap_tokens: Optional[int] = None,
    include_segments: Optional[bool] = None,
    stt_fallback: Optional[bool] = None,
    max_stt_credits: Optional[float] = None,
    fresh: Optional[bool] = None,
) -> Dict[str, Any]:
    sources = sum(
        [
            bool(video_ids),
            bool(playlist and playlist.strip()),
            bool(channel and channel.strip()),
        ]
    )
    if sources != 1:
        raise ValueError("Exactly one of video_ids, playlist, or channel is required.")

    body: Dict[str, Any] = {}
    if video_ids:
        body["video_ids"] = list(video_ids)
    elif playlist and playlist.strip():
        body["playlist"] = playlist.strip()
    elif channel and channel.strip():
        body["channel"] = channel.strip()

    optional_fields: Dict[str, Any] = {
        "tab": tab,
        "sort": sort,
        "limit": limit,
        "lang": lang,
        "format": format,
        "strip_noise": strip_noise,
        "include_timestamps": include_timestamps,
        "chunk_tokens": chunk_tokens,
        "overlap_tokens": overlap_tokens,
        "include_segments": include_segments,
        "stt_fallback": stt_fallback,
        "max_stt_credits": max_stt_credits,
        "fresh": fresh,
    }
    for k, v in optional_fields.items():
        if v is not None:
            body[k] = v
    return body


def validate_monitor_id(monitor_id: str) -> str:
    cleaned = monitor_id.strip()
    if not cleaned:
        raise ValueError("monitor_id is required.")
    return quote(cleaned, safe="")


def _parse_int(raw: Optional[str]) -> Optional[int]:
    if not raw or not raw.strip():
        return None
    try:
        return int(raw.strip())
    except ValueError:
        return None


def _parse_float(raw: Optional[str]) -> Optional[float]:
    if not raw or not raw.strip():
        return None
    try:
        return float(raw.strip())
    except ValueError:
        return None


def parse_response_meta(headers: httpx.Headers) -> ResponseMeta:
    return ResponseMeta(
        request_id=headers.get("X-Request-Id", ""),
        cache=headers.get("X-Cache", ""),
        cache_age_seconds=_parse_int(headers.get("X-Cache-Age")),
        credits_used=_parse_float(headers.get("X-Credits-Used")),
        credits_remaining=_parse_float(headers.get("X-Credits-Remaining")),
        rate_limit_limit=_parse_int(headers.get("X-RateLimit-Limit")),
        rate_limit_remaining=_parse_int(headers.get("X-RateLimit-Remaining")),
        rate_limit_reset=_parse_int(headers.get("X-RateLimit-Reset")),
        idempotent_replayed=headers.get("Idempotent-Replayed", "").strip().lower()
        == "true",
        retry_after=_parse_float(headers.get("Retry-After")),
    )


def raise_for_response(response: httpx.Response) -> None:
    if response.status_code < 400:
        return

    raw_body = response.text
    code = ""
    message = ""
    request_id = response.headers.get("X-Request-Id", "")
    credits_charged: Optional[float] = None
    operation_id: Optional[str] = None
    retry_after = _parse_float(response.headers.get("Retry-After"))
    available_languages: Optional[list[str]] = None
    details: Optional[Dict[str, Any]] = None
    upgrade_url: Optional[str] = None
    credits_remaining: Optional[float] = None
    recommended_pack: Optional[str] = None

    try:
        parsed = response.json()
    except ValueError:
        parsed = None

    if isinstance(parsed, dict) and isinstance(parsed.get("error"), dict):
        err = parsed["error"]
        code = str(err.get("code") or "")
        message = str(err.get("message") or "")
        if err.get("request_id"):
            request_id = str(err["request_id"])
        if "credits_charged" in err and err["credits_charged"] is not None:
            credits_charged = float(err["credits_charged"])
        if err.get("operation_id") is not None:
            operation_id = str(err["operation_id"])
        if retry_after is None and err.get("retry_after_seconds") is not None:
            retry_after = float(err["retry_after_seconds"])
        if isinstance(err.get("available_languages"), list):
            available_languages = [str(x) for x in err["available_languages"]]
        if isinstance(err.get("details"), dict):
            details = err["details"]
        if err.get("upgrade_url") is not None:
            upgrade_url = str(err["upgrade_url"])
        if "credits_remaining" in err and err["credits_remaining"] is not None:
            credits_remaining = float(err["credits_remaining"])
        if err.get("recommended_pack") is not None:
            recommended_pack = str(err["recommended_pack"])

    if credits_charged is None:
        credits_charged = _parse_float(response.headers.get("X-Credits-Used"))
    if credits_remaining is None:
        credits_remaining = _parse_float(response.headers.get("X-Credits-Remaining"))

    if not message:
        message = raw_body.strip() or response.reason_phrase or f"HTTP {response.status_code}"

    raise APIError(
        response.status_code,
        message,
        code=code,
        request_id=request_id,
        credits_charged=credits_charged,
        operation_id=operation_id,
        retry_after=retry_after,
        available_languages=available_languages,
        details=details,
        upgrade_url=upgrade_url,
        credits_remaining=credits_remaining,
        recommended_pack=recommended_pack,
        raw_body=raw_body,
    )


def decode_body(response: httpx.Response, *, expect_json: bool = True) -> Any:
    if response.status_code == 204 or not response.content:
        return None
    if not expect_json:
        return response.text
    content_type = response.headers.get("Content-Type", "").lower()
    if "application/json" not in content_type:
        return response.text
    return response.json()
