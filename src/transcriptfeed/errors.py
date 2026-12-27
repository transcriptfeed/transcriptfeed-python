from __future__ import annotations

from typing import Any, Dict, List, Optional


class APIError(Exception):
    """Error raised when the TranscriptFeed API returns an HTTP 4xx/5xx response.

    ``credits_charged`` is ``0`` on confirmed non-billed errors and ``None`` on
    unconfirmed billing settlement responses (HTTP 503 and HTTP 409
    ``idempotency_settlement_pending``), where ``operation_id`` identifies the
    logical billing operation.
    """

    def __init__(
        self,
        status_code: int,
        message: str,
        *,
        code: str = "",
        request_id: str = "",
        credits_charged: Optional[float] = None,
        operation_id: Optional[str] = None,
        retry_after: Optional[float] = None,
        available_languages: Optional[List[str]] = None,
        details: Optional[Dict[str, Any]] = None,
        upgrade_url: Optional[str] = None,
        credits_remaining: Optional[float] = None,
        recommended_pack: Optional[str] = None,
        raw_body: str = "",
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        self.request_id = request_id
        self.credits_charged = credits_charged
        self.operation_id = operation_id
        self.retry_after = retry_after
        self.available_languages = available_languages
        self.details = details
        self.upgrade_url = upgrade_url
        self.credits_remaining = credits_remaining
        self.recommended_pack = recommended_pack
        self.raw_body = raw_body
        label = f"HTTP {status_code} ({code})" if code else f"HTTP {status_code}"
        super().__init__(f"transcriptfeed: {label}: {message}")
