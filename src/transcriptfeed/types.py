from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Literal, Optional, TypedDict

TranscriptFormat = Literal["json", "markdown", "srt", "text"]
ChannelTab = Literal["videos", "shorts", "streams"]
ChannelSort = Literal["latest", "popular", "oldest"]
SearchType = Literal["video", "shorts"]
SearchSort = Literal["relevance", "views"]
SearchUploadDate = Literal["hour", "today", "week", "month", "year"]
SearchDuration = Literal["short", "medium", "long"]
CommentsSort = Literal["top", "newest"]


@dataclass(frozen=True)
class ResponseMeta:
    """Standard metadata headers returned by TranscriptFeed API responses."""

    request_id: str = ""
    cache: str = ""
    cache_age_seconds: Optional[int] = None
    credits_used: Optional[float] = None
    credits_remaining: Optional[float] = None
    rate_limit_limit: Optional[int] = None
    rate_limit_remaining: Optional[int] = None
    rate_limit_reset: Optional[int] = None
    idempotent_replayed: bool = False
    retry_after: Optional[float] = None


class AccountRateLimit(TypedDict, total=False):
    qps: int
    concurrency: int
    upstream_concurrency: int


class AccountInfoResponse(TypedDict, total=False):
    person_id: str
    email: str
    tier: str
    account_tier: Literal["standard", "internal", "enterprise"]
    balance_credits: float
    balance_micro_credits: int
    unsettled_debt_credits: float
    unsettled_debt_micro_credits: int
    lifetime_purchased_cents: int
    qualifying_180d_cents: int
    entitlement_window_days: int
    paid_baseline_active: bool
    daily_free_rss_limit: int
    credits_expire: bool
    trial_expires_at: Optional[str]
    rate_limit: AccountRateLimit
    stt_fallback_enabled: bool
    stt_configured: bool
    billing_exempt: bool
    suspended: bool


class TranscriptCue(TypedDict):
    start: float
    duration: float
    text: str


class VideoChapter(TypedDict):
    title: str
    start_seconds: float


class TranscriptChunk(TypedDict, total=False):
    index: int
    start: float
    end: float
    timestamp_url: str
    approx_tokens: int
    chapter_title: str
    text: str


class TranscriptResponse(TypedDict, total=False):
    video_id: str
    title: str
    channel: str
    channel_id: str
    language: str
    requested_language: str
    transcript_source: Literal["native_caption", "auto_caption", "stt_fallback"]
    duration_seconds: int
    format: TranscriptFormat
    segments: List[TranscriptCue]
    chunks: List[TranscriptChunk]
    content: str
    available_languages: List[str]
    chapters: List[VideoChapter]
    cached: bool
    cache_age_seconds: int
    stt_billed_seconds: int
    credits_charged: float


class BatchItemError(TypedDict, total=False):
    code: str
    message: str
    available_languages: List[str]


class BatchTranscriptItem(TypedDict, total=False):
    video_id: str
    status: Literal["ok", "error"]
    transcript: TranscriptResponse
    error: BatchItemError
    cached: bool
    credits_charged: float


class BatchSourceMetadata(TypedDict, total=False):
    type: Literal["video_ids", "playlist", "channel"]
    id: str
    title: str
    tab: ChannelTab
    sort: ChannelSort
    truncated: bool


class BatchSummary(TypedDict):
    total: int
    succeeded: int
    failed: int
    cached: int


class BatchTranscriptResponse(TypedDict, total=False):
    results: List[BatchTranscriptItem]
    summary: BatchSummary
    format: TranscriptFormat
    source: BatchSourceMetadata
    credits_charged: float


class VideoMetadata(TypedDict, total=False):
    video_id: str
    title: str
    description: str
    channel_id: str
    channel_title: str
    published_at: Optional[str]
    duration_seconds: int
    view_count: Optional[int]
    thumbnail_url: str
    available_languages: List[str]
    chapters: List[VideoChapter]
    cached: bool
    cache_age_seconds: int
    credits_charged: float


class ChannelLatestItem(TypedDict, total=False):
    video_id: str
    title: str
    url: str
    published_at: str
    updated_at: str
    description: str
    thumbnail_url: str
    view_count: int
    like_count_estimate: int
    is_short: bool


class ChannelLatestResponse(TypedDict, total=False):
    channel_id: str
    handle: str
    title: str
    count: int
    fetched_at: str
    items: List[ChannelLatestItem]
    cached: bool
    cache_age_seconds: int
    credits_charged: float


class ChannelVideoItem(TypedDict, total=False):
    video_id: str
    title: str
    channel_id: str
    channel_title: str
    published_text: str
    duration_seconds: int
    duration_text: str
    view_count: int
    view_count_text: str
    thumbnail_url: str


class ChannelVideosResponse(TypedDict, total=False):
    channel_id: str
    handle: str
    title: str
    tab: ChannelTab
    sort: ChannelSort
    items: List[ChannelVideoItem]
    next_cursor: Optional[str]
    has_more: bool
    cached: bool
    cache_age_seconds: int
    credits_charged: float


class PlaylistVideoItem(TypedDict, total=False):
    video_id: str
    title: str
    channel_id: str
    channel_title: str
    published_text: str
    duration_seconds: int
    duration_text: str
    view_count: int
    view_count_text: str
    thumbnail_url: str
    position: int


class PlaylistResponse(TypedDict, total=False):
    playlist_id: str
    title: str
    channel_id: str
    channel_title: str
    item_count: int
    items: List[PlaylistVideoItem]
    next_cursor: Optional[str]
    has_more: bool
    cached: bool
    cache_age_seconds: int
    credits_charged: float


class SearchFilters(TypedDict, total=False):
    type: SearchType
    sort: SearchSort
    upload_date: SearchUploadDate
    duration: SearchDuration


class SearchVideoItem(TypedDict, total=False):
    video_id: str
    title: str
    channel_id: str
    channel_title: str
    published_text: str
    duration_seconds: int
    duration_text: str
    view_count: int
    view_count_text: str
    description_snippet: str
    thumbnail_url: str


class SearchVideosResponse(TypedDict, total=False):
    query: str
    filters: SearchFilters
    items: List[SearchVideoItem]
    next_cursor: Optional[str]
    has_more: bool
    cached: bool
    cache_age_seconds: int
    credits_charged: float


class CommentItem(TypedDict, total=False):
    comment_id: str
    text: str
    published_text: str
    author_name: str
    author_channel_id: str
    author_avatar_url: str
    author_is_verified: bool
    author_is_creator: bool
    like_count: int
    like_count_text: str
    reply_count: int
    is_pinned: bool
    is_hearted: bool


class CommentsResponse(TypedDict, total=False):
    video_id: str
    sort: CommentsSort
    comments_disabled: bool
    total_comment_count: Optional[int]
    total_comment_count_text: str
    items: List[CommentItem]
    next_cursor: Optional[str]
    has_more: bool
    cached: bool
    cache_age_seconds: int
    credits_charged: float


class MonitorTierLimits(TypedDict):
    tier: str
    max_monitors: int
    min_poll_interval_minutes: int
    auto_transcript_allowed: bool


class ChannelMonitor(TypedDict):
    id: str
    channel_id: str
    channel_handle: Optional[str]
    channel_title: Optional[str]
    webhook_url: str
    signing_secret_prefix: str
    signing_secret_version: int
    destination_version: int
    include_shorts: bool
    auto_transcript: bool
    transcript_lang: str
    chunk_tokens: Optional[int]
    enabled: bool
    poll_interval_minutes: int
    last_polled_at: Optional[str]
    next_poll_at: str
    last_error: Optional[str]
    consecutive_failures: int
    delivery_consecutive_failures: int
    circuit_open_until: Optional[str]
    created_at: str
    updated_at: str


class ChannelMonitorWithSecretResponse(TypedDict):
    monitor: ChannelMonitor
    signing_secret: str


class MonitorListResponse(TypedDict):
    items: List[ChannelMonitor]
    limits: MonitorTierLimits
    active_count: int
    total_count: int


class WebhookDelivery(TypedDict):
    id: str
    monitor_id: str
    event_type: Literal["video.published", "monitor.test"]
    video_id: Optional[str]
    destination_version: int
    status: Literal[
        "preparing",
        "pending",
        "retrying",
        "delivered",
        "failed",
        "cancelled",
    ]
    transcript_status: Optional[
        Literal[
            "not_requested",
            "available",
            "captions_unavailable",
            "insufficient_credits",
            "plan_ineligible",
            "upstream_error",
            "too_large",
        ]
    ]
    http_status: Optional[int]
    attempts: int
    next_attempt_at: Optional[str]
    latency_ms: Optional[int]
    error_message: Optional[str]
    payload_summary: Dict[str, Any]
    created_at: str
    delivered_at: Optional[str]
    terminal_at: Optional[str]


class MonitorDeliveriesResponse(TypedDict):
    monitor_id: str
    items: List[WebhookDelivery]
    next_cursor: Optional[str]
    has_more: bool


class MonitorTestResponse(TypedDict):
    delivery: WebhookDelivery
    delivered: bool
    http_status: Optional[int]
    latency_ms: Optional[int]
    error_message: Optional[str]
