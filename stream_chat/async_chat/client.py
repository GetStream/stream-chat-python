import datetime
import json
import sys
import warnings
from types import TracebackType
from typing import (
    TYPE_CHECKING,
    Any,
    AsyncContextManager,
    Callable,
    Dict,
    Iterable,
    List,
    Optional,
    Type,
    Union,
    cast,
)

if TYPE_CHECKING:
    from stream_chat.async_chat.channel_batch_updater import ChannelBatchUpdater

from urllib.parse import urlparse

from stream_chat.async_chat.campaign import Campaign
from stream_chat.async_chat.segment import Segment
from stream_chat.types.base import SortParam
from stream_chat.types.campaign import CampaignData, QueryCampaignsOptions
from stream_chat.types.channel_batch import ChannelsBatchOptions
from stream_chat.types.draft import QueryDraftsFilter, QueryDraftsOptions
from stream_chat.types.scheduled_messages import (
    QueryScheduledMessagesFilter,
    QueryScheduledMessagesOptions,
    format_scheduled_at,
)
from stream_chat.types.segment import (
    QuerySegmentsOptions,
    QuerySegmentTargetsOptions,
    SegmentData,
    SegmentType,
    SegmentUpdatableFields,
)
from stream_chat.types.shared_locations import SharedLocationsOptions

if sys.version_info >= (3, 8):
    from typing import Literal
else:
    from typing_extensions import Literal

import aiohttp
from aiofile import AIOFile
from aiohttp import FormData

from stream_chat.__pkg__ import __version__
from stream_chat.async_chat.channel import Channel
from stream_chat.base.client import StreamChatInterface
from stream_chat.base.exceptions import StreamAPIException
from stream_chat.base.path import path_segment
from stream_chat.types.stream_response import StreamResponse


def get_user_agent() -> str:
    return f"stream-python-client-aio-{__version__}"


def get_default_header() -> Dict[str, str]:
    base_headers = {
        "Content-type": "application/json",
        "X-Stream-Client": get_user_agent(),
    }
    return base_headers


class StreamChatAsync(StreamChatInterface, AsyncContextManager):
    def __init__(
        self, api_key: str, api_secret: str, timeout: float = 6.0, **options: Any
    ):
        super().__init__(
            api_key=api_key, api_secret=api_secret, timeout=timeout, **options
        )
        self.session = aiohttp.ClientSession(
            base_url=self.base_url,
            connector=aiohttp.TCPConnector(keepalive_timeout=59.0),
        )

    def set_http_session(self, session: aiohttp.ClientSession) -> None:
        """
        You can use your own `aiohttp.ClientSession` instance. This instance
        will be used for underlying HTTP requests.
        Make sure you set up a `base_url` for the session.
        """
        self.session = session

    async def _parse_response(self, response: aiohttp.ClientResponse) -> StreamResponse:
        text = await response.text()
        try:
            parsed_result = await response.json() if text else {}
        except aiohttp.ClientResponseError:
            raise StreamAPIException(text, response.status)
        if response.status >= 399:
            raise StreamAPIException(text, response.status)

        return StreamResponse(parsed_result, dict(response.headers), response.status)

    async def _make_request(
        self,
        method: Callable,
        relative_url: str,
        params: Dict = None,
        data: Any = None,
    ) -> StreamResponse:
        params = params or {}
        params = {
            k: str(v).lower() if isinstance(v, bool) else v for k, v in params.items()
        }
        data = data or {}
        serialized = None
        default_params = self.get_default_params()
        default_params.update(params)
        headers = get_default_header()
        headers["Authorization"] = self.auth_token
        headers["stream-auth-type"] = "jwt"

        if method.__name__ in ["post", "put", "patch", "delete"]:
            serialized = json.dumps(data)

        async with method(
            "/" + relative_url.lstrip("/"),
            data=serialized,
            headers=headers,
            params=default_params,
            timeout=self.timeout,
        ) as response:
            return await self._parse_response(response)

    async def put(
        self, relative_url: str, params: Dict = None, data: Any = None
    ) -> StreamResponse:
        return await self._make_request(self.session.put, relative_url, params, data)

    async def post(
        self, relative_url: str, params: Dict = None, data: Any = None
    ) -> StreamResponse:
        return await self._make_request(self.session.post, relative_url, params, data)

    async def get(self, relative_url: str, params: Dict = None) -> StreamResponse:
        return await self._make_request(self.session.get, relative_url, params, None)

    async def delete(
        self, relative_url: str, params: Dict = None, data: Any = None
    ) -> StreamResponse:
        return await self._make_request(self.session.delete, relative_url, params, data)

    async def patch(
        self, relative_url: str, params: Dict = None, data: Any = None
    ) -> StreamResponse:
        return await self._make_request(self.session.patch, relative_url, params, data)

    async def update_app_settings(self, **settings: Any) -> StreamResponse:
        return await self.patch("app", data=settings)

    async def get_app_settings(self) -> StreamResponse:
        return await self.get("app")

    async def update_users(self, users: List[Dict]) -> StreamResponse:
        warnings.warn(
            "This method is deprecated. Use upsert_users instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return await self.upsert_users(users)

    async def update_user(self, user: Dict) -> StreamResponse:
        warnings.warn(
            "This method is deprecated. Use upsert_user instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return await self.upsert_user(user)

    async def upsert_users(self, users: List[Dict]) -> StreamResponse:
        return await self.post("users", data={"users": {u["id"]: u for u in users}})

    async def upsert_user(self, user: Dict) -> StreamResponse:
        return await self.upsert_users([user])

    async def update_users_partial(self, updates: List[Dict]) -> StreamResponse:
        return await self.patch("users", data={"users": updates})

    async def update_user_partial(self, update: Dict) -> StreamResponse:
        return await self.update_users_partial([update])

    async def delete_user(self, user_id: str, **options: Any) -> StreamResponse:
        return await self.delete(f"users/{path_segment(user_id)}", options)

    async def delete_users(
        self, user_ids: Iterable[str], delete_type: str, **options: Any
    ) -> StreamResponse:
        return await self.post(
            "users/delete", data=dict(options, user=delete_type, user_ids=user_ids)
        )

    async def restore_users(self, user_ids: Iterable[str]) -> StreamResponse:
        return await self.post("users/restore", data={"user_ids": user_ids})

    async def deactivate_user(self, user_id: str, **options: Any) -> StreamResponse:
        return await self.post(
            f"users/{path_segment(user_id)}/deactivate", data=options
        )

    async def deactivate_users(
        self, user_ids: Iterable[str], **options: Any
    ) -> StreamResponse:
        return await self.post(
            "users/deactivate", data=dict(options, user_ids=user_ids)
        )

    async def reactivate_user(self, user_id: str, **options: Any) -> StreamResponse:
        return await self.post(
            f"users/{path_segment(user_id)}/reactivate", data=options
        )

    async def export_user(self, user_id: str, **options: Any) -> StreamResponse:
        return await self.get(f"users/{path_segment(user_id)}/export", options)

    async def ban_user(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_user_id": target_id, **options}
        return await self.post("moderation/ban", data=data)

    async def shadow_ban(self, target_id: str, **options: Any) -> StreamResponse:
        return await self.ban_user(target_id, shadow=True, **options)

    async def remove_shadow_ban(self, target_id: str, **options: Any) -> StreamResponse:
        return await self.unban_user(target_id, shadow=True, **options)

    async def unban_user(self, target_id: str, **options: Any) -> StreamResponse:
        params = {"target_user_id": target_id, **options}
        return await self.delete("moderation/ban", params)

    async def query_banned_users(self, query_conditions: Dict) -> StreamResponse:
        return await self.get(
            "query_banned_users", params={"payload": json.dumps(query_conditions)}
        )

    async def query_future_channel_bans(self, **options: Any) -> StreamResponse:
        """
        Query future channel bans created by a user.

        :param options: Optional parameters including:
            - user_id: The ID of the user who created the bans
            - exclude_expired_bans: Whether to exclude expired bans
            - limit: Maximum number of results to return
            - offset: Number of results to skip

        :return: A StreamResponse containing the list of future channel bans
        """
        return await self.get(
            "query_future_channel_bans", params={"payload": json.dumps(options)}
        )

    async def block_user(
        self, blocked_user_id: str, user_id: str, **options: Any
    ) -> StreamResponse:
        data = {"blocked_user_id": blocked_user_id, "user_id": user_id, **options}
        return await self.post("users/block", data=data)

    async def unblock_user(
        self, blocked_user_id: str, user_id: str, **options: Any
    ) -> StreamResponse:
        data = {"blocked_user_id": blocked_user_id, "user_id": user_id, **options}
        return await self.post("users/unblock", data=data)

    async def get_blocked_users(self, user_id: str, **options: Any) -> StreamResponse:
        params = {"user_id": user_id, **options}
        return await self.get("users/block", params=params)

    async def run_message_action(self, message_id: str, data: Dict) -> StreamResponse:
        return await self.post(f"messages/{path_segment(message_id)}/action", data=data)

    async def flag_message(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_message_id": target_id, **options}
        return await self.post("moderation/flag", data=data)

    async def unflag_message(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_message_id": target_id, **options}
        return await self.post("moderation/unflag", data=data)

    async def query_message_flags(
        self, filter_conditions: Dict, **options: Any
    ) -> StreamResponse:
        params = {
            **options,
            "filter_conditions": filter_conditions,
        }
        return await self.get(
            "moderation/flags/message", params={"payload": json.dumps(params)}
        )

    async def flag_user(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_user_id": target_id, **options}
        return await self.post("moderation/flag", data=data)

    async def unflag_user(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_user_id": target_id, **options}
        return await self.post("moderation/unflag", data=data)

    async def _query_flag_reports(self, **options: Any) -> StreamResponse:
        """
        Note: Do not use this.
        It is present for internal usage only.
        This function can, and will, break and/or be removed at any point in time.
        """
        data = {"filter_conditions": options}
        return await self.post("moderation/reports", data=data)

    async def _review_flag_report(
        self, report_id: str, review_result: str, user_id: str, **details: Any
    ) -> StreamResponse:
        """
        Note: Do not use this.
        It is present for internal usage only.
        This function can, and will, break and/or be removed at any point in time.
        """
        data = {
            "review_result": review_result,
            "user_id": user_id,
            "review_details": details,
        }
        return await self.patch(
            f"moderation/reports/{path_segment(report_id)}", data=data
        )

    async def mute_users(
        self, target_ids: List[str], user_id: str, **options: Any
    ) -> StreamResponse:
        data = {"target_ids": target_ids, "user_id": user_id, **options}
        return await self.post("moderation/mute", data=data)

    async def mute_user(
        self, target_id: str, user_id: str, **options: Any
    ) -> StreamResponse:
        data = {"target_id": target_id, "user_id": user_id, **options}
        return await self.post("moderation/mute", data=data)

    async def unmute_user(self, target_id: str, user_id: str) -> StreamResponse:
        data = {"target_id": target_id, "user_id": user_id}
        return await self.post("moderation/unmute", data=data)

    async def unmute_users(self, target_ids: List[str], user_id: str) -> StreamResponse:
        data = {"target_ids": target_ids, "user_id": user_id}
        return await self.post("moderation/unmute", data=data)

    async def mark_all_read(self, user_id: str) -> StreamResponse:
        return await self.post("channels/read", data={"user": {"id": user_id}})

    async def translate_message(self, message_id: str, language: str) -> StreamResponse:
        return await self.post(
            f"messages/{path_segment(message_id)}/translate",
            data={"language": language},
        )

    async def pin_message(
        self, message_id: str, user_id: str, expiration: int = None
    ) -> StreamResponse:
        updates = {
            "set": {
                "pinned": True,
                "pin_expires": expiration,
            }
        }
        return await self.update_message_partial(message_id, updates, user_id)

    async def unpin_message(self, message_id: str, user_id: str) -> StreamResponse:
        updates = {
            "set": {
                "pinned": False,
            }
        }
        return await self.update_message_partial(message_id, updates, user_id)

    async def update_message(self, message: Dict) -> StreamResponse:
        if message.get("id") is None:
            raise ValueError("message must have an id")
        return await self.post(
            f"messages/{path_segment(message['id'])}", data={"message": message}
        )

    async def update_message_partial(
        self, message_id: str, updates: Dict, user_id: str, **options: Any
    ) -> StreamResponse:
        data = updates.copy()
        if user_id:
            data["user"] = {"id": user_id}
        data.update(options)
        return await self.put(f"messages/{path_segment(message_id)}", data=data)

    async def delete_message(
        self,
        message_id: str,
        delete_for_me: bool = False,
        deleted_by: str = None,
        **options: Any,
    ) -> StreamResponse:
        if delete_for_me and not deleted_by:
            raise ValueError("deleted_by is required when delete_for_me is True")

        params = options.copy()
        if delete_for_me:
            body = {"delete_for_me": True, "user": {"id": deleted_by}}
            return await self.delete(f"messages/{path_segment(message_id)}", None, body)
        if deleted_by:
            params["deleted_by"] = deleted_by
        return await self.delete(f"messages/{path_segment(message_id)}", params)

    async def undelete_message(self, message_id: str, user_id: str) -> StreamResponse:
        return await self.post(
            f"messages/{path_segment(message_id)}/undelete",
            data={"undeleted_by": user_id},
        )

    async def get_message(self, message_id: str, **options: Any) -> StreamResponse:
        return await self.get(f"messages/{path_segment(message_id)}", options)

    async def query_message_history(
        self, filter: Dict = None, sort: List[Dict] = None, **options: Any
    ) -> StreamResponse:
        params = options.copy()
        params.update(
            {
                "filter": filter,
                "sort": self.normalize_sort(sort),
            }
        )
        return await self.post("messages/history", data=params)

    async def query_threads(
        self, filter: Dict = None, sort: List[Dict] = None, **options: Any
    ) -> StreamResponse:
        params = options.copy()
        params.update({"filter": filter, "sort": self.normalize_sort(sort)})
        return await self.post("threads", data=params)

    async def query_users(
        self, filter_conditions: Dict, sort: List[Dict] = None, **options: Any
    ) -> StreamResponse:
        params = options.copy()
        params.update(
            {"filter_conditions": filter_conditions, "sort": self.normalize_sort(sort)}
        )
        return await self.get("users", params={"payload": json.dumps(params)})

    async def query_channels(
        self, filter_conditions: Dict, sort: List[Dict] = None, **options: Any
    ) -> StreamResponse:
        params: Dict[str, Any] = {"state": True, "watch": False, "presence": False}
        params.update(options)
        params.update(
            {"filter_conditions": filter_conditions, "sort": self.normalize_sort(sort)}
        )
        return await self.post("channels", data=params)

    async def create_channel_type(self, data: Dict) -> StreamResponse:
        if "commands" not in data or not data["commands"]:
            data["commands"] = ["all"]
        return await self.post("channeltypes", data=data)

    async def get_channel_type(self, channel_type: str) -> StreamResponse:
        return await self.get(f"channeltypes/{path_segment(channel_type)}")

    async def list_channel_types(self) -> StreamResponse:
        return await self.get("channeltypes")

    async def update_channel_type(
        self, channel_type: str, **settings: Any
    ) -> StreamResponse:
        return await self.put(
            f"channeltypes/{path_segment(channel_type)}", data=settings
        )

    async def delete_channel_type(self, channel_type: str) -> StreamResponse:
        return await self.delete(f"channeltypes/{path_segment(channel_type)}")

    def channel(  # type: ignore
        self, channel_type: str, channel_id: str = None, data: Dict = None
    ) -> Channel:
        return Channel(self, channel_type, channel_id, data)

    async def delete_channels(
        self, cids: Iterable[str], **options: Any
    ) -> StreamResponse:
        return await self.post("channels/delete", data=dict(options, cids=cids))

    async def list_commands(self) -> StreamResponse:
        return await self.get("commands")

    async def create_command(self, data: Dict) -> StreamResponse:
        return await self.post("commands", data=data)

    async def delete_command(self, name: str) -> StreamResponse:
        return await self.delete(f"commands/{path_segment(name)}")

    async def get_command(self, name: str) -> StreamResponse:
        return await self.get(f"commands/{path_segment(name)}")

    async def update_command(self, name: str, **settings: Any) -> StreamResponse:
        return await self.put(f"commands/{path_segment(name)}", data=settings)

    async def add_device(
        self,
        device_id: str,
        push_provider: str,
        user_id: str,
        push_provider_name: str = None,
    ) -> StreamResponse:
        return await self.post(
            "devices",
            data={
                "id": device_id,
                "push_provider": push_provider,
                "user_id": user_id,
                "push_provider_name": push_provider_name,
            },
        )

    async def delete_device(self, device_id: str, user_id: str) -> StreamResponse:
        return await self.delete("devices", {"id": device_id, "user_id": user_id})

    async def get_devices(self, user_id: str) -> StreamResponse:
        return await self.get("devices", {"user_id": user_id})

    async def get_rate_limits(
        self,
        server_side: bool = False,
        android: bool = False,
        ios: bool = False,
        web: bool = False,
        endpoints: Iterable[str] = None,
    ) -> StreamResponse:
        params = {}
        if server_side:
            params["server_side"] = "true"
        if android:
            params["android"] = "true"
        if ios:
            params["ios"] = "true"
        if web:
            params["web"] = "true"
        if endpoints:
            params["endpoints"] = ",".join(endpoints)

        return await self.get("rate_limits", params)

    async def search(
        self,
        filter_conditions: Dict,
        query: Union[str, Dict],
        sort: List[Dict] = None,
        **options: Any,
    ) -> StreamResponse:
        if "offset" in options:
            if sort or "next" in options:
                raise ValueError("cannot use offset with sort or next parameters")
        params = self.create_search_params(filter_conditions, query, sort, **options)
        return await self.get("search", params={"payload": json.dumps(params)})

    async def send_file(
        self, uri: str, url: str, name: str, user: Dict, content_type: str = None
    ) -> StreamResponse:
        headers = {
            "Authorization": self.auth_token,
            "stream-auth-type": "jwt",
            "X-Stream-Client": get_user_agent(),
        }
        parts = urlparse(url)
        if parts[0] == "":
            async with AIOFile(url, "rb") as f:
                content = await f.read()
        else:
            async with self.session.get(
                url, headers={"User-Agent": "Mozilla/5.0"}
            ) as content_response:
                content = await content_response.read()
        data = FormData()
        data.add_field("user", json.dumps(user))
        data.add_field("file", content, filename=name, content_type=content_type)
        async with self.session.post(
            "/" + uri.lstrip("/"),
            params=self.get_default_params(),
            data=data,
            headers=headers,
        ) as response:
            return await self._parse_response(response)

    async def create_blocklist(
        self, name: str, words: Iterable[str], type: str = "word"
    ) -> StreamResponse:
        return await self.post(
            "blocklists", data={"name": name, "words": words, "type": type}
        )

    async def list_blocklists(self) -> StreamResponse:
        return await self.get("blocklists")

    async def get_blocklist(self, name: str) -> StreamResponse:
        return await self.get(f"blocklists/{path_segment(name)}")

    async def update_blocklist(self, name: str, words: Iterable[str]) -> StreamResponse:
        return await self.put(f"blocklists/{path_segment(name)}", data={"words": words})

    async def delete_blocklist(self, name: str) -> StreamResponse:
        return await self.delete(f"blocklists/{path_segment(name)}")

    async def check_push(self, push_data: Dict) -> StreamResponse:
        return await self.post("check_push", data=push_data)

    async def check_sqs(
        self, sqs_key: str = None, sqs_secret: str = None, sqs_url: str = None
    ) -> StreamResponse:
        data = {"sqs_key": sqs_key, "sqs_secret": sqs_secret, "sqs_url": sqs_url}
        return await self.post("check_sqs", data=data)

    async def check_sns(
        self, sns_key: str = None, sns_secret: str = None, sns_topic_arn: str = None
    ) -> StreamResponse:
        data = {
            "sns_key": sns_key,
            "sns_secret": sns_secret,
            "sns_topic_arn": sns_topic_arn,
        }
        return await self.post("check_sns", data=data)

    async def set_guest_user(self, guest_user: Dict) -> StreamResponse:
        return await self.post("guest", data=dict(user=guest_user))

    async def get_permission(self, id: str) -> StreamResponse:
        return await self.get(f"permissions/{path_segment(id)}")

    async def create_permission(self, permission: Dict) -> StreamResponse:
        return await self.post("permissions", data=permission)

    async def update_permission(self, id: str, permission: Dict) -> StreamResponse:
        return await self.put(f"permissions/{path_segment(id)}", data=permission)

    async def delete_permission(self, id: str) -> StreamResponse:
        return await self.delete(f"permissions/{path_segment(id)}")

    async def list_permissions(self) -> StreamResponse:
        return await self.get("permissions")

    async def create_role(self, name: str) -> StreamResponse:
        return await self.post("roles", data={"name": name})

    async def delete_role(self, name: str) -> StreamResponse:
        return await self.delete(f"roles/{path_segment(name)}")

    async def list_roles(self) -> StreamResponse:
        return await self.get("roles")

    def segment(  # type: ignore
        self,
        segment_type: SegmentType,
        segment_id: Optional[str] = None,
        data: Optional[SegmentData] = None,
    ) -> Segment:
        return Segment(
            client=self, segment_type=segment_type, segment_id=segment_id, data=data
        )

    async def create_segment(
        self,
        segment_type: SegmentType,
        segment_id: Optional[str] = None,
        data: Optional[SegmentData] = None,
    ) -> StreamResponse:
        payload = {"type": segment_type.value}
        if segment_id is not None:
            payload["id"] = segment_id
        if data is not None:
            payload.update(cast(dict, data))
        return await self.post("segments", data=payload)

    async def get_segment(self, segment_id: str) -> StreamResponse:
        return await self.get(f"segments/{path_segment(segment_id)}")

    async def query_segments(
        self,
        filter_conditions: Optional[Dict[str, Any]] = None,
        sort: Optional[List[SortParam]] = None,
        options: Optional[QuerySegmentsOptions] = None,
    ) -> StreamResponse:
        payload = {}
        if filter_conditions is not None:
            payload["filter"] = filter_conditions
        if sort is not None:
            payload["sort"] = sort  # type: ignore
        if options is not None:
            payload.update(cast(dict, options))
        return await self.post("segments/query", data=payload)

    async def update_segment(
        self, segment_id: str, data: SegmentUpdatableFields
    ) -> StreamResponse:
        return await self.put(f"segments/{path_segment(segment_id)}", data=data)

    async def delete_segment(self, segment_id: str) -> StreamResponse:
        return await self.delete(f"segments/{path_segment(segment_id)}")

    async def segment_target_exists(
        self, segment_id: str, target_id: str
    ) -> StreamResponse:
        return await self.get(
            f"segments/{path_segment(segment_id)}/target/{path_segment(target_id)}"
        )

    async def add_segment_targets(
        self, segment_id: str, target_ids: List[str]
    ) -> StreamResponse:
        return await self.post(
            f"segments/{path_segment(segment_id)}/addtargets",
            data={"target_ids": target_ids},
        )

    async def query_segment_targets(
        self,
        segment_id: str,
        filter_conditions: Optional[Dict[str, Any]] = None,
        sort: Optional[List[SortParam]] = None,
        options: Optional[QuerySegmentTargetsOptions] = None,
    ) -> StreamResponse:
        payload = {}
        if filter_conditions is not None:
            payload["filter"] = filter_conditions
        if sort is not None:
            payload["sort"] = sort  # type: ignore
        if options is not None:
            payload.update(cast(dict, options))
        return await self.post(
            f"segments/{path_segment(segment_id)}/targets/query", data=payload
        )

    async def remove_segment_targets(
        self, segment_id: str, target_ids: List[str]
    ) -> StreamResponse:
        return await self.post(
            f"segments/{path_segment(segment_id)}/deletetargets",
            data={"target_ids": target_ids},
        )

    def campaign(  # type: ignore
        self, campaign_id: Optional[str] = None, data: Optional[CampaignData] = None
    ) -> Campaign:
        return Campaign(client=self, campaign_id=campaign_id, data=data)

    async def create_campaign(
        self, campaign_id: Optional[str] = None, data: Optional[CampaignData] = None
    ) -> StreamResponse:
        payload = {"id": campaign_id}
        if data is not None:
            payload.update(cast(dict, data))
        return await self.post("campaigns", data=payload)

    async def get_campaign(self, campaign_id: str) -> StreamResponse:
        return await self.get(f"campaigns/{path_segment(campaign_id)}")

    async def query_campaigns(
        self,
        filter_conditions: Optional[Dict[str, Any]] = None,
        sort: Optional[List[SortParam]] = None,
        options: QueryCampaignsOptions = None,
    ) -> StreamResponse:
        payload = {}
        if filter_conditions is not None:
            payload["filter"] = filter_conditions
        if sort is not None:
            payload["sort"] = sort  # type: ignore
        if options is not None:
            payload.update(cast(dict, options))
        return await self.post("campaigns/query", data=payload)

    async def update_campaign(
        self, campaign_id: str, data: CampaignData
    ) -> StreamResponse:
        return await self.put(f"campaigns/{path_segment(campaign_id)}", data=data)

    async def delete_campaign(self, campaign_id: str, **options: Any) -> StreamResponse:
        return await self.delete(f"campaigns/{path_segment(campaign_id)}", options)

    async def start_campaign(
        self,
        campaign_id: str,
        scheduled_for: Optional[Union[str, datetime.datetime]] = None,
        stop_at: Optional[Union[str, datetime.datetime]] = None,
    ) -> StreamResponse:
        payload = {}
        if scheduled_for is not None:
            if isinstance(scheduled_for, datetime.datetime):
                scheduled_for = scheduled_for.isoformat()
            payload["scheduled_for"] = scheduled_for
        if stop_at is not None:
            if isinstance(stop_at, datetime.datetime):
                stop_at = stop_at.isoformat()
            payload["stop_at"] = stop_at
        return await self.post(
            f"campaigns/{path_segment(campaign_id)}/start", data=payload
        )

    async def stop_campaign(self, campaign_id: str) -> StreamResponse:
        return await self.post(f"campaigns/{path_segment(campaign_id)}/stop")

    async def test_campaign(
        self, campaign_id: str, users: Iterable[str]
    ) -> StreamResponse:
        return await self.post(
            f"campaigns/{path_segment(campaign_id)}/test", data={"users": users}
        )

    async def revoke_tokens(
        self, since: Union[str, datetime.datetime]
    ) -> StreamResponse:
        if isinstance(since, datetime.datetime):
            since = since.isoformat()

        return await self.update_app_settings(revoke_tokens_issued_before=since)

    async def revoke_user_token(
        self, user_id: str, before: Union[str, datetime.datetime]
    ) -> StreamResponse:
        return await self.revoke_users_token([user_id], before)

    async def revoke_users_token(
        self, user_ids: Iterable[str], before: Union[str, datetime.datetime]
    ) -> StreamResponse:
        if isinstance(before, datetime.datetime):
            before = before.isoformat()

        updates = []
        for user_id in user_ids:
            updates.append(
                {"id": user_id, "set": {"revoke_tokens_issued_before": before}}
            )
        return await self.update_users_partial(updates)

    async def export_channel(
        self,
        channel_type: str,
        channel_id: str,
        messages_since: Union[str, datetime.datetime] = None,
        messages_until: Union[str, datetime.datetime] = None,
        **options: Any,
    ) -> StreamResponse:
        if isinstance(messages_since, datetime.datetime):
            messages_since = messages_since.isoformat()
        if isinstance(messages_until, datetime.datetime):
            messages_until = messages_until.isoformat()

        return await self.export_channels(
            [
                {
                    "id": channel_id,
                    "type": channel_type,
                    "messages_since": messages_since,
                    "messages_until": messages_until,
                }
            ],
            **options,
        )

    async def export_channels(
        self, channels: Iterable[Dict], **options: Any
    ) -> StreamResponse:
        return await self.post(
            "export_channels", data={"channels": channels, **options}
        )

    async def get_export_channel_status(self, task_id: str) -> StreamResponse:
        return await self.get(f"export_channels/{path_segment(task_id)}")

    async def export_users(self, user_ids: Iterable[str]) -> StreamResponse:
        return await self.post("export/users", data={"user_ids": user_ids})

    async def get_task(self, task_id: str) -> StreamResponse:
        return await self.get(f"tasks/{path_segment(task_id)}")

    async def send_user_custom_event(self, user_id: str, event: Dict) -> StreamResponse:
        return await self.post(
            f"users/{path_segment(user_id)}/event", data={"event": event}
        )

    async def upsert_push_provider(self, push_provider_config: Dict) -> StreamResponse:
        return await self.post(
            "push_providers", data={"push_provider": push_provider_config}
        )

    async def delete_push_provider(
        self, provider_type: str, name: str
    ) -> StreamResponse:
        return await self.delete(
            f"push_providers/{path_segment(provider_type)}/{path_segment(name)}"
        )

    async def list_push_providers(self) -> StreamResponse:
        return await self.get("push_providers")

    async def create_import_url(self, filename: str) -> StreamResponse:
        return await self.post("import_urls", data={"filename": filename})

    async def create_import(
        self, path: str, mode: Literal["insert", "upsert"] = "upsert"
    ) -> StreamResponse:
        return await self.post("imports", data={"path": path, "mode": mode})

    async def get_import(self, id: str) -> StreamResponse:
        return await self.get(f"imports/{path_segment(id)}")

    async def list_imports(self, options: Dict = None) -> StreamResponse:
        return await self.get("imports", params=options)

    async def unread_counts(self, user_id: str) -> StreamResponse:
        return await self.get("unread", params={"user_id": user_id})

    async def unread_counts_batch(self, user_ids: List[str]) -> StreamResponse:
        return await self.post("unread_batch", data={"user_ids": user_ids})

    async def query_drafts(
        self,
        user_id: str,
        filter: Optional[QueryDraftsFilter] = None,
        sort: Optional[List[SortParam]] = None,
        options: Optional[QueryDraftsOptions] = None,
    ) -> StreamResponse:
        data: Dict[str, Union[str, Dict[str, Any], List[SortParam]]] = {
            "user_id": user_id
        }
        if filter is not None:
            data["filter"] = cast(dict, filter)
        if sort is not None:
            data["sort"] = cast(dict, sort)
        if options is not None:
            data.update(cast(dict, options))
        return await self.post("drafts/query", data=data)

    async def create_reminder(
        self,
        message_id: str,
        user_id: str,
        remind_at: Optional[datetime.datetime] = None,
    ) -> StreamResponse:
        """
        Creates a reminder for a message.

        :param message_id: The ID of the message to create a reminder for
        :param user_id: The ID of the user creating the reminder
        :param remind_at: When to remind the user (optional)
        :return: API response
        """
        data = {"user_id": user_id}
        remind_at_timestamp = ""
        if remind_at is not None:
            if isinstance(remind_at, datetime.datetime):
                remind_at_timestamp = remind_at.isoformat()
            else:
                remind_at_timestamp = str(remind_at)

            data["remind_at"] = remind_at_timestamp

        return await self.post(
            f"messages/{path_segment(message_id)}/reminders", data=data
        )

    async def update_reminder(
        self,
        message_id: str,
        user_id: str,
        remind_at: Optional[datetime.datetime] = None,
    ) -> StreamResponse:
        """
        Updates a reminder for a message.

        :param message_id: The ID of the message with the reminder
        :param user_id: The ID of the user who owns the reminder
        :param remind_at: When to remind the user (optional)
        :return: API response
        """
        data = {"user_id": user_id}
        remind_at_timestamp = ""
        if remind_at is not None:
            if isinstance(remind_at, datetime.datetime):
                remind_at_timestamp = remind_at.isoformat()
            else:
                remind_at_timestamp = str(remind_at)

            data["remind_at"] = remind_at_timestamp
        return await self.patch(
            f"messages/{path_segment(message_id)}/reminders", data=data
        )

    async def delete_reminder(self, message_id: str, user_id: str) -> StreamResponse:
        """
        Deletes a reminder for a message.

        :param message_id: The ID of the message with the reminder
        :param user_id: The ID of the user who owns the reminder
        :return: API response
        """
        return await self.delete(
            f"messages/{path_segment(message_id)}/reminders",
            params={"user_id": user_id},
        )

    async def query_reminders(
        self,
        user_id: str,
        filter_conditions: Dict = None,
        sort: List[Dict] = None,
        **options: Any,
    ) -> StreamResponse:
        """
        Queries reminders based on filter conditions.

        :param user_id: The ID of the user whose reminders to query
        :param filter_conditions: Conditions to filter reminders
        :param sort: Sort parameters (default: [{ field: 'remind_at', direction: 1 }])
        :param options: Additional query options like limit, offset
        :return: API response with reminders
        """
        params = options.copy()
        params["filter"] = filter_conditions or {}
        params["sort"] = sort or [{"field": "remind_at", "direction": 1}]
        params["user_id"] = user_id
        return await self.post("reminders/query", data=params)

    async def update_scheduled_message(
        self,
        scheduled_message_id: str,
        message: Optional[Dict] = None,
        scheduled_at: Optional[Union[str, datetime.datetime]] = None,
    ) -> StreamResponse:
        if message is None and scheduled_at is None:
            raise ValueError("message or scheduled_at is required")
        data: Dict[str, Any] = {}
        if message is not None:
            data["message"] = message
        if scheduled_at is not None:
            data["scheduled_at"] = format_scheduled_at(scheduled_at)
        return await self.patch(
            f"scheduled_messages/{path_segment(scheduled_message_id)}", data=data
        )

    async def delete_scheduled_message(
        self, scheduled_message_id: str
    ) -> StreamResponse:
        return await self.delete(
            f"scheduled_messages/{path_segment(scheduled_message_id)}"
        )

    async def send_scheduled_message_now(
        self, scheduled_message_id: str
    ) -> StreamResponse:
        return await self.post(
            f"scheduled_messages/{path_segment(scheduled_message_id)}/send_now"
        )

    async def query_scheduled_messages(
        self,
        user_id: str,
        filter: Optional[QueryScheduledMessagesFilter] = None,
        sort: Optional[List[SortParam]] = None,
        options: Optional[QueryScheduledMessagesOptions] = None,
    ) -> StreamResponse:
        data: Dict[str, Any] = {"user_id": user_id}
        if filter is not None:
            data["filter"] = cast(dict, filter)
        if sort is not None:
            data["sort"] = sort
        if options is not None:
            data.update(cast(dict, options))
        return await self.post("scheduled_messages/query", data=data)

    async def get_user_locations(self, user_id: str, **options: Any) -> StreamResponse:
        params = {"user_id": user_id, **options}
        return await self.get("users/live_locations", params=params)

    async def update_user_location(
        self,
        user_id: str,
        message_id: str,
        options: Optional[SharedLocationsOptions] = None,
    ) -> StreamResponse:
        data = {"message_id": message_id}
        if options is not None:
            data.update(cast(dict, options))
        params = {"user_id": user_id, **options}
        return await self.put("users/live_locations", data=data, params=params)

    async def mark_delivered(self, data: Dict[str, Any]) -> Optional[StreamResponse]:
        """
        Send the mark delivered event for this user, only works if the `delivery_receipts` setting is enabled

        :param data: MarkDeliveredOptions containing latest_delivered_messages and other optional fields
        :return: The server response or None if delivery receipts are disabled
        """
        # Validate required fields
        if not data.get("latest_delivered_messages"):
            raise ValueError("latest_delivered_messages must not be empty")

        # Ensure either user or user_id is provided
        if not data.get("user") and not data.get("user_id"):
            raise ValueError("either user or user_id must be provided")

        return await self.post("channels/delivered", data=data)

    async def mark_delivered_simple(
        self, user_id: str, message_id: str, channel_cid: str
    ) -> Optional[StreamResponse]:
        """
        Convenience method to mark a message as delivered for a specific user.

        :param user_id: The user ID
        :param message_id: The message ID
        :param channel_cid: The channel CID (channel_type:channel_id)
        :return: The server response or None if delivery receipts are disabled
        """
        if not user_id:
            raise ValueError("user ID must not be empty")
        if not message_id:
            raise ValueError("message ID must not be empty")
        if not channel_cid:
            raise ValueError("channel CID must not be empty")

        data = {
            "latest_delivered_messages": [{"cid": channel_cid, "id": message_id}],
            "user_id": user_id,
        }

        return await self.mark_delivered(data)

    async def update_channels_batch(
        self, options: ChannelsBatchOptions
    ) -> StreamResponse:
        """
        Updates channels in batch based on the provided options.

        :param options: ChannelsBatchOptions containing operation, filter, and operation-specific data.
        :return: StreamResponse containing task_id.
        """
        if options is None:
            raise ValueError("options must not be None")

        return await self.put("channels/batch", data=options)

    def channel_batch_updater(self) -> "ChannelBatchUpdater":
        """
        Returns a ChannelBatchUpdater instance for batch channel operations.

        :return: ChannelBatchUpdater instance.
        """
        from stream_chat.async_chat.channel_batch_updater import ChannelBatchUpdater

        return ChannelBatchUpdater(self)

    async def query_team_usage_stats(self, **options: Any) -> StreamResponse:
        """
        Queries team-level usage statistics from the warehouse database.

        Returns all 16 metrics grouped by team with cursor-based pagination.
        This endpoint is server-side only.

        Date Range Options (mutually exclusive):
        - Use 'month' parameter (YYYY-MM format) for monthly aggregated values
        - Use 'start_date'/'end_date' parameters (YYYY-MM-DD format) for daily breakdown
        - If neither provided, defaults to current month (monthly mode)

        :param month: Month in YYYY-MM format (e.g., '2026-01')
        :param start_date: Start date in YYYY-MM-DD format
        :param end_date: End date in YYYY-MM-DD format
        :param limit: Maximum number of teams to return per page (default: 30, max: 30)
        :param next: Cursor for pagination to fetch next page of teams
        :return: StreamResponse with teams array and optional next cursor
        """
        return await self.post("stats/team_usage", data=options)

    async def close(self) -> None:
        await self.session.close()

    async def __aenter__(self) -> "StreamChatAsync":
        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        await self.close()
