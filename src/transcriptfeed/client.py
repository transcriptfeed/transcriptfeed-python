from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Sequence, Tuple, Union

import httpx

from ._core import (
    DEFAULT_BASE_URL,
    DEFAULT_USER_AGENT,
    _UNSET,
    build_batch_payload,
    build_headers,
    compact_params,
    decode_body,
    normalize_base_url,
    parse_response_meta,
    raise_for_response,
    validate_monitor_id,
)
from .types import (
    AccountInfoResponse,
    BatchTranscriptResponse,
    ChannelLatestResponse,
    ChannelMonitor,
    ChannelMonitorWithSecretResponse,
    ChannelSort,
    ChannelTab,
    ChannelVideosResponse,
    CommentsResponse,
    CommentsSort,
    MonitorDeliveriesResponse,
    MonitorListResponse,
    MonitorTestResponse,
    PlaylistResponse,
    ResponseMeta,
    SearchDuration,
    SearchSort,
    SearchType,
    SearchUploadDate,
    SearchVideosResponse,
    TranscriptFormat,
    TranscriptResponse,
    VideoMetadata,
)


class TranscriptFeedClient:
    """Synchronous client for the TranscriptFeed YouTube Transcript API."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        auth_mode: str = "bearer",
        timeout: float = 30.0,
        user_agent: str = DEFAULT_USER_AGENT,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        if auth_mode not in ("bearer", "x-api-key"):
            raise ValueError("auth_mode must be 'bearer' or 'x-api-key'.")
        self._api_key = api_key
        self._base_url = normalize_base_url(base_url)
        self._auth_mode = auth_mode
        self._user_agent = user_agent
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(timeout=timeout)
        self.last_response_meta: Optional[ResponseMeta] = None

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> TranscriptFeedClient:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        json_body: Optional[Mapping[str, Any]] = None,
        idempotency_key: Optional[str] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
        expect_json: bool = True,
    ) -> Tuple[Any, ResponseMeta]:
        headers = build_headers(
            self._api_key,
            auth_mode=self._auth_mode,
            user_agent=self._user_agent,
            idempotency_key=idempotency_key,
            extra_headers=extra_headers,
        )
        response = self._client.request(
            method,
            f"{self._base_url}{path}",
            params=compact_params(params) if params is not None else None,
            json=dict(json_body) if json_body is not None else None,
            headers=headers,
        )
        meta = parse_response_meta(response.headers)
        self.last_response_meta = meta
        raise_for_response(response)
        return decode_body(response, expect_json=expect_json), meta

    def get_account(self) -> AccountInfoResponse:
        data, _ = self.request("GET", "/v1/account")
        return data

    def get_transcript(
        self,
        video: str,
        *,
        lang: Optional[str] = None,
        format: TranscriptFormat = "json",
        strip_noise: Optional[bool] = None,
        include_timestamps: Optional[bool] = None,
        chunk_tokens: Optional[int] = None,
        overlap_tokens: Optional[int] = None,
        include_segments: Optional[bool] = None,
        stt_fallback: Optional[bool] = None,
        fresh: Optional[bool] = None,
        idempotency_key: Optional[str] = None,
    ) -> Union[TranscriptResponse, str]:
        if not video.strip():
            raise ValueError("video is required.")
        data, _ = self.request(
            "GET",
            "/v1/youtube/transcript",
            params={
                "video": video,
                "lang": lang,
                "format": format,
                "strip_noise": strip_noise,
                "include_timestamps": include_timestamps,
                "chunk_tokens": chunk_tokens,
                "overlap_tokens": overlap_tokens,
                "include_segments": include_segments,
                "stt_fallback": stt_fallback,
                "fresh": fresh,
            },
            idempotency_key=idempotency_key,
            expect_json=(format == "json"),
        )
        return data

    def batch_transcripts(
        self,
        *,
        video_ids: Optional[Sequence[str]] = None,
        playlist: Optional[str] = None,
        channel: Optional[str] = None,
        tab: Optional[ChannelTab] = None,
        sort: Optional[ChannelSort] = None,
        limit: Optional[int] = None,
        lang: Optional[str] = None,
        format: Optional[TranscriptFormat] = None,
        strip_noise: Optional[bool] = None,
        include_timestamps: Optional[bool] = None,
        chunk_tokens: Optional[int] = None,
        overlap_tokens: Optional[int] = None,
        include_segments: Optional[bool] = None,
        stt_fallback: Optional[bool] = None,
        max_stt_credits: Optional[float] = None,
        fresh: Optional[bool] = None,
        idempotency_key: Optional[str] = None,
    ) -> BatchTranscriptResponse:
        body = build_batch_payload(
            video_ids=video_ids,
            playlist=playlist,
            channel=channel,
            tab=tab,
            sort=sort,
            limit=limit,
            lang=lang,
            format=format,
            strip_noise=strip_noise,
            include_timestamps=include_timestamps,
            chunk_tokens=chunk_tokens,
            overlap_tokens=overlap_tokens,
            include_segments=include_segments,
            stt_fallback=stt_fallback,
            max_stt_credits=max_stt_credits,
            fresh=fresh,
        )
        data, _ = self.request(
            "POST",
            "/v1/youtube/transcripts/batch",
            json_body=body,
            idempotency_key=idempotency_key,
        )
        return data

    def get_video(self, video: str, *, fresh: Optional[bool] = None) -> VideoMetadata:
        if not video.strip():
            raise ValueError("video is required.")
        data, _ = self.request(
            "GET",
            "/v1/youtube/video",
            params={"video": video, "fresh": fresh},
        )
        return data

    def get_channel_latest(
        self,
        channel: str,
        *,
        include_shorts: Optional[bool] = None,
        fresh: Optional[bool] = None,
    ) -> ChannelLatestResponse:
        if not channel.strip():
            raise ValueError("channel is required.")
        data, _ = self.request(
            "GET",
            "/v1/youtube/channel/latest",
            params={"channel": channel, "include_shorts": include_shorts, "fresh": fresh},
        )
        return data

    def list_channel_videos(
        self,
        channel: str,
        *,
        tab: Optional[ChannelTab] = None,
        sort: Optional[ChannelSort] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
        fresh: Optional[bool] = None,
    ) -> ChannelVideosResponse:
        if not channel.strip():
            raise ValueError("channel is required.")
        data, _ = self.request(
            "GET",
            "/v1/youtube/channel/videos",
            params={
                "channel": channel,
                "tab": tab,
                "sort": sort,
                "cursor": cursor,
                "limit": limit,
                "fresh": fresh,
            },
        )
        return data

    def get_playlist(
        self,
        playlist: str,
        *,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
        fresh: Optional[bool] = None,
    ) -> PlaylistResponse:
        if not playlist.strip():
            raise ValueError("playlist is required.")
        data, _ = self.request(
            "GET",
            "/v1/youtube/playlist",
            params={"playlist": playlist, "cursor": cursor, "limit": limit, "fresh": fresh},
        )
        return data

    def search_videos(
        self,
        q: str,
        *,
        type: Optional[SearchType] = None,
        sort: Optional[SearchSort] = None,
        upload_date: Optional[SearchUploadDate] = None,
        duration: Optional[SearchDuration] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
        fresh: Optional[bool] = None,
    ) -> SearchVideosResponse:
        if not q.strip():
            raise ValueError("q is required.")
        data, _ = self.request(
            "GET",
            "/v1/youtube/search",
            params={
                "q": q,
                "type": type,
                "sort": sort,
                "upload_date": upload_date,
                "duration": duration,
                "cursor": cursor,
                "limit": limit,
                "fresh": fresh,
            },
        )
        return data

    def get_comments(
        self,
        video: str,
        *,
        sort: Optional[CommentsSort] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
        fresh: Optional[bool] = None,
    ) -> CommentsResponse:
        if not video.strip():
            raise ValueError("video is required.")
        data, _ = self.request(
            "GET",
            "/v1/youtube/comments",
            params={
                "video": video,
                "sort": sort,
                "cursor": cursor,
                "limit": limit,
                "fresh": fresh,
            },
        )
        return data

    def list_monitors(self) -> MonitorListResponse:
        data, _ = self.request("GET", "/v1/monitors")
        return data

    def create_monitor(
        self,
        *,
        channel: str,
        webhook_url: str,
        include_shorts: Optional[bool] = None,
        auto_transcript: Optional[bool] = None,
        transcript_lang: Optional[str] = None,
        chunk_tokens: Optional[int] = None,
        poll_interval_minutes: Optional[int] = None,
    ) -> ChannelMonitorWithSecretResponse:
        if not channel.strip():
            raise ValueError("channel is required.")
        if not webhook_url.strip():
            raise ValueError("webhook_url is required.")
        body: Dict[str, Any] = {
            "channel": channel.strip(),
            "webhook_url": webhook_url.strip(),
        }
        for key, value in (
            ("include_shorts", include_shorts),
            ("auto_transcript", auto_transcript),
            ("transcript_lang", transcript_lang),
            ("chunk_tokens", chunk_tokens),
            ("poll_interval_minutes", poll_interval_minutes),
        ):
            if value is not None:
                body[key] = value
        data, _ = self.request("POST", "/v1/monitors", json_body=body)
        return data

    def get_monitor(self, monitor_id: str) -> ChannelMonitor:
        escaped = validate_monitor_id(monitor_id)
        data, _ = self.request("GET", f"/v1/monitors/{escaped}")
        return data

    def update_monitor(
        self,
        monitor_id: str,
        *,
        webhook_url: Any = _UNSET,
        include_shorts: Any = _UNSET,
        auto_transcript: Any = _UNSET,
        transcript_lang: Any = _UNSET,
        chunk_tokens: Any = _UNSET,
        enabled: Any = _UNSET,
        poll_interval_minutes: Any = _UNSET,
    ) -> ChannelMonitor:
        escaped = validate_monitor_id(monitor_id)
        body: Dict[str, Any] = {}
        for key, value in (
            ("webhook_url", webhook_url),
            ("include_shorts", include_shorts),
            ("auto_transcript", auto_transcript),
            ("transcript_lang", transcript_lang),
            ("chunk_tokens", chunk_tokens),
            ("enabled", enabled),
            ("poll_interval_minutes", poll_interval_minutes),
        ):
            if value is not _UNSET:
                body[key] = value
        if not body:
            raise ValueError("At least one field must be provided to update_monitor.")
        data, _ = self.request("PATCH", f"/v1/monitors/{escaped}", json_body=body)
        return data

    def delete_monitor(self, monitor_id: str) -> None:
        escaped = validate_monitor_id(monitor_id)
        self.request("DELETE", f"/v1/monitors/{escaped}", expect_json=False)

    def test_monitor(self, monitor_id: str) -> MonitorTestResponse:
        escaped = validate_monitor_id(monitor_id)
        data, _ = self.request("POST", f"/v1/monitors/{escaped}/test")
        return data

    def list_monitor_deliveries(
        self,
        monitor_id: str,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> MonitorDeliveriesResponse:
        escaped = validate_monitor_id(monitor_id)
        data, _ = self.request(
            "GET",
            f"/v1/monitors/{escaped}/deliveries",
            params={"limit": limit, "cursor": cursor},
        )
        return data

    def rotate_monitor_secret(self, monitor_id: str) -> ChannelMonitorWithSecretResponse:
        escaped = validate_monitor_id(monitor_id)
        data, _ = self.request("POST", f"/v1/monitors/{escaped}/rotate-secret")
        return data


class AsyncTranscriptFeedClient:
    """Asynchronous client for the TranscriptFeed YouTube Transcript API."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        auth_mode: str = "bearer",
        timeout: float = 30.0,
        user_agent: str = DEFAULT_USER_AGENT,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        if auth_mode not in ("bearer", "x-api-key"):
            raise ValueError("auth_mode must be 'bearer' or 'x-api-key'.")
        self._api_key = api_key
        self._base_url = normalize_base_url(base_url)
        self._auth_mode = auth_mode
        self._user_agent = user_agent
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(timeout=timeout)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> AsyncTranscriptFeedClient:
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        json_body: Optional[Mapping[str, Any]] = None,
        idempotency_key: Optional[str] = None,
        extra_headers: Optional[Mapping[str, str]] = None,
        expect_json: bool = True,
    ) -> Tuple[Any, ResponseMeta]:
        headers = build_headers(
            self._api_key,
            auth_mode=self._auth_mode,
            user_agent=self._user_agent,
            idempotency_key=idempotency_key,
            extra_headers=extra_headers,
        )
        response = await self._client.request(
            method,
            f"{self._base_url}{path}",
            params=compact_params(params) if params is not None else None,
            json=dict(json_body) if json_body is not None else None,
            headers=headers,
        )
        meta = parse_response_meta(response.headers)
        raise_for_response(response)
        return decode_body(response, expect_json=expect_json), meta

    async def get_account(self) -> AccountInfoResponse:
        data, _ = await self.request("GET", "/v1/account")
        return data

    async def get_transcript(
        self,
        video: str,
        *,
        lang: Optional[str] = None,
        format: TranscriptFormat = "json",
        strip_noise: Optional[bool] = None,
        include_timestamps: Optional[bool] = None,
        chunk_tokens: Optional[int] = None,
        overlap_tokens: Optional[int] = None,
        include_segments: Optional[bool] = None,
        stt_fallback: Optional[bool] = None,
        fresh: Optional[bool] = None,
        idempotency_key: Optional[str] = None,
    ) -> Union[TranscriptResponse, str]:
        if not video.strip():
            raise ValueError("video is required.")
        data, _ = await self.request(
            "GET",
            "/v1/youtube/transcript",
            params={
                "video": video,
                "lang": lang,
                "format": format,
                "strip_noise": strip_noise,
                "include_timestamps": include_timestamps,
                "chunk_tokens": chunk_tokens,
                "overlap_tokens": overlap_tokens,
                "include_segments": include_segments,
                "stt_fallback": stt_fallback,
                "fresh": fresh,
            },
            idempotency_key=idempotency_key,
            expect_json=(format == "json"),
        )
        return data

    async def batch_transcripts(
        self,
        *,
        video_ids: Optional[Sequence[str]] = None,
        playlist: Optional[str] = None,
        channel: Optional[str] = None,
        tab: Optional[ChannelTab] = None,
        sort: Optional[ChannelSort] = None,
        limit: Optional[int] = None,
        lang: Optional[str] = None,
        format: Optional[TranscriptFormat] = None,
        strip_noise: Optional[bool] = None,
        include_timestamps: Optional[bool] = None,
        chunk_tokens: Optional[int] = None,
        overlap_tokens: Optional[int] = None,
        include_segments: Optional[bool] = None,
        stt_fallback: Optional[bool] = None,
        max_stt_credits: Optional[float] = None,
        fresh: Optional[bool] = None,
        idempotency_key: Optional[str] = None,
    ) -> BatchTranscriptResponse:
        body = build_batch_payload(
            video_ids=video_ids,
            playlist=playlist,
            channel=channel,
            tab=tab,
            sort=sort,
            limit=limit,
            lang=lang,
            format=format,
            strip_noise=strip_noise,
            include_timestamps=include_timestamps,
            chunk_tokens=chunk_tokens,
            overlap_tokens=overlap_tokens,
            include_segments=include_segments,
            stt_fallback=stt_fallback,
            max_stt_credits=max_stt_credits,
            fresh=fresh,
        )
        data, _ = await self.request(
            "POST",
            "/v1/youtube/transcripts/batch",
            json_body=body,
            idempotency_key=idempotency_key,
        )
        return data

    async def get_video(self, video: str, *, fresh: Optional[bool] = None) -> VideoMetadata:
        if not video.strip():
            raise ValueError("video is required.")
        data, _ = await self.request(
            "GET",
            "/v1/youtube/video",
            params={"video": video, "fresh": fresh},
        )
        return data

    async def get_channel_latest(
        self,
        channel: str,
        *,
        include_shorts: Optional[bool] = None,
        fresh: Optional[bool] = None,
    ) -> ChannelLatestResponse:
        if not channel.strip():
            raise ValueError("channel is required.")
        data, _ = await self.request(
            "GET",
            "/v1/youtube/channel/latest",
            params={"channel": channel, "include_shorts": include_shorts, "fresh": fresh},
        )
        return data

    async def list_channel_videos(
        self,
        channel: str,
        *,
        tab: Optional[ChannelTab] = None,
        sort: Optional[ChannelSort] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
        fresh: Optional[bool] = None,
    ) -> ChannelVideosResponse:
        if not channel.strip():
            raise ValueError("channel is required.")
        data, _ = await self.request(
            "GET",
            "/v1/youtube/channel/videos",
            params={
                "channel": channel,
                "tab": tab,
                "sort": sort,
                "cursor": cursor,
                "limit": limit,
                "fresh": fresh,
            },
        )
        return data

    async def get_playlist(
        self,
        playlist: str,
        *,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
        fresh: Optional[bool] = None,
    ) -> PlaylistResponse:
        if not playlist.strip():
            raise ValueError("playlist is required.")
        data, _ = await self.request(
            "GET",
            "/v1/youtube/playlist",
            params={"playlist": playlist, "cursor": cursor, "limit": limit, "fresh": fresh},
        )
        return data

    async def search_videos(
        self,
        q: str,
        *,
        type: Optional[SearchType] = None,
        sort: Optional[SearchSort] = None,
        upload_date: Optional[SearchUploadDate] = None,
        duration: Optional[SearchDuration] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
        fresh: Optional[bool] = None,
    ) -> SearchVideosResponse:
        if not q.strip():
            raise ValueError("q is required.")
        data, _ = await self.request(
            "GET",
            "/v1/youtube/search",
            params={
                "q": q,
                "type": type,
                "sort": sort,
                "upload_date": upload_date,
                "duration": duration,
                "cursor": cursor,
                "limit": limit,
                "fresh": fresh,
            },
        )
        return data

    async def get_comments(
        self,
        video: str,
        *,
        sort: Optional[CommentsSort] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
        fresh: Optional[bool] = None,
    ) -> CommentsResponse:
        if not video.strip():
            raise ValueError("video is required.")
        data, _ = await self.request(
            "GET",
            "/v1/youtube/comments",
            params={
                "video": video,
                "sort": sort,
                "cursor": cursor,
                "limit": limit,
                "fresh": fresh,
            },
        )
        return data

    async def list_monitors(self) -> MonitorListResponse:
        data, _ = await self.request("GET", "/v1/monitors")
        return data

    async def create_monitor(
        self,
        *,
        channel: str,
        webhook_url: str,
        include_shorts: Optional[bool] = None,
        auto_transcript: Optional[bool] = None,
        transcript_lang: Optional[str] = None,
        chunk_tokens: Optional[int] = None,
        poll_interval_minutes: Optional[int] = None,
    ) -> ChannelMonitorWithSecretResponse:
        if not channel.strip():
            raise ValueError("channel is required.")
        if not webhook_url.strip():
            raise ValueError("webhook_url is required.")
        body: Dict[str, Any] = {
            "channel": channel.strip(),
            "webhook_url": webhook_url.strip(),
        }
        for key, value in (
            ("include_shorts", include_shorts),
            ("auto_transcript", auto_transcript),
            ("transcript_lang", transcript_lang),
            ("chunk_tokens", chunk_tokens),
            ("poll_interval_minutes", poll_interval_minutes),
        ):
            if value is not None:
                body[key] = value
        data, _ = await self.request("POST", "/v1/monitors", json_body=body)
        return data

    async def get_monitor(self, monitor_id: str) -> ChannelMonitor:
        escaped = validate_monitor_id(monitor_id)
        data, _ = await self.request("GET", f"/v1/monitors/{escaped}")
        return data

    async def update_monitor(
        self,
        monitor_id: str,
        *,
        webhook_url: Any = _UNSET,
        include_shorts: Any = _UNSET,
        auto_transcript: Any = _UNSET,
        transcript_lang: Any = _UNSET,
        chunk_tokens: Any = _UNSET,
        enabled: Any = _UNSET,
        poll_interval_minutes: Any = _UNSET,
    ) -> ChannelMonitor:
        escaped = validate_monitor_id(monitor_id)
        body: Dict[str, Any] = {}
        for key, value in (
            ("webhook_url", webhook_url),
            ("include_shorts", include_shorts),
            ("auto_transcript", auto_transcript),
            ("transcript_lang", transcript_lang),
            ("chunk_tokens", chunk_tokens),
            ("enabled", enabled),
            ("poll_interval_minutes", poll_interval_minutes),
        ):
            if value is not _UNSET:
                body[key] = value
        if not body:
            raise ValueError("At least one field must be provided to update_monitor.")
        data, _ = await self.request("PATCH", f"/v1/monitors/{escaped}", json_body=body)
        return data

    async def delete_monitor(self, monitor_id: str) -> None:
        escaped = validate_monitor_id(monitor_id)
        await self.request("DELETE", f"/v1/monitors/{escaped}", expect_json=False)

    async def test_monitor(self, monitor_id: str) -> MonitorTestResponse:
        escaped = validate_monitor_id(monitor_id)
        data, _ = await self.request("POST", f"/v1/monitors/{escaped}/test")
        return data

    async def list_monitor_deliveries(
        self,
        monitor_id: str,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> MonitorDeliveriesResponse:
        escaped = validate_monitor_id(monitor_id)
        data, _ = await self.request(
            "GET",
            f"/v1/monitors/{escaped}/deliveries",
            params={"limit": limit, "cursor": cursor},
        )
        return data

    async def rotate_monitor_secret(self, monitor_id: str) -> ChannelMonitorWithSecretResponse:
        escaped = validate_monitor_id(monitor_id)
        data, _ = await self.request("POST", f"/v1/monitors/{escaped}/rotate-secret")
        return data
