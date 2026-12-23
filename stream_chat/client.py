import datetime
import json
import sys
import warnings
from typing import (
    TYPE_CHECKING,
    Any,
    Callable,
    Dict,
    Iterable,
    List,
    Optional,
    Union,
    cast,
)
from urllib.parse import urlparse
from urllib.request import Request, urlopen

if TYPE_CHECKING:
    from stream_chat.channel_batch_updater import ChannelBatchUpdater

from stream_chat.campaign import Campaign
from stream_chat.segment import Segment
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

import requests

from stream_chat.__pkg__ import __version__
from stream_chat.base.client import StreamChatInterface
from stream_chat.base.exceptions import StreamAPIException
from stream_chat.base.path import path_segment
from stream_chat.channel import Channel
from stream_chat.types.stream_response import StreamResponse


def get_user_agent() -> str:
    return f"stream-python-client-{__version__}"


def get_default_header() -> Dict[str, str]:
    base_headers = {
        "Content-type": "application/json",
        "X-Stream-Client": get_user_agent(),
    }
    return base_headers


class StreamChat(StreamChatInterface):
    def __init__(
        self, api_key: str, api_secret: str, timeout: float = 6.0, **options: Any
    ):
        super().__init__(
            api_key=api_key, api_secret=api_secret, timeout=timeout, **options
        )
        self.session = requests.Session()
        self.session.mount("http://", requests.adapters.HTTPAdapter(max_retries=1))
        self.session.mount("https://", requests.adapters.HTTPAdapter(max_retries=1))

    def set_http_session(self, session: requests.Session) -> None:
        """
        You can use your own `requests.Session` instance. This instance
        will be used for underlying HTTP requests.
        """
        self.session = session

    def _parse_response(self, response: requests.Response) -> StreamResponse:
        try:
            parsed_result = json.loads(response.text) if response.text else {}
        except ValueError:
            raise StreamAPIException(response.text, response.status_code)
        if response.status_code >= 399:
            raise StreamAPIException(response.text, response.status_code)

        return StreamResponse(
            parsed_result, dict(response.headers), response.status_code
        )

    def _make_request(
        self,
        method: Callable[..., requests.Response],
        relative_url: str,
        params: Dict = None,
        data: Any = None,
    ) -> StreamResponse:
        params = params or {}
        # Convert boolean values to lowercase strings for consistency with async implementation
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

        url = f"{self.base_url}/{relative_url}"

        if method.__name__ in ["post", "put", "patch"] or (
            method.__name__ == "delete" and data
        ):
            serialized = json.dumps(data)

        response = method(
            url,
            data=serialized,
            headers=headers,
            params=default_params,
            timeout=self.timeout,
        )
        return self._parse_response(response)

    def put(
        self, relative_url: str, params: Dict = None, data: Any = None
    ) -> StreamResponse:
        return self._make_request(self.session.put, relative_url, params, data)

    def post(
        self, relative_url: str, params: Dict = None, data: Any = None
    ) -> StreamResponse:
        return self._make_request(self.session.post, relative_url, params, data)

    def get(self, relative_url: str, params: Dict = None) -> StreamResponse:
        return self._make_request(self.session.get, relative_url, params, None)

    def delete(
        self, relative_url: str, params: Dict = None, data: Any = None
    ) -> StreamResponse:
        return self._make_request(self.session.delete, relative_url, params, data)

    def patch(
        self, relative_url: str, params: Dict = None, data: Any = None
    ) -> StreamResponse:
        return self._make_request(self.session.patch, relative_url, params, data)

    def update_app_settings(self, **settings: Any) -> StreamResponse:
        return self.patch("app", data=settings)

    def get_app_settings(self) -> StreamResponse:
        return self.get("app")

    def set_guest_user(self, guest_user: Dict) -> StreamResponse:
        return self.post("guest", data=dict(user=guest_user))

    def update_users(self, users: List[Dict]) -> StreamResponse:
        warnings.warn(
            "This method is deprecated. Use upsert_users instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.upsert_users(users)

    def update_user(self, user: Dict) -> StreamResponse:
        warnings.warn(
            "This method is deprecated. Use upsert_user instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.upsert_user(user)

    def upsert_users(self, users: List[Dict]) -> StreamResponse:
        return self.post("users", data={"users": {u["id"]: u for u in users}})

    def upsert_user(self, user: Dict) -> StreamResponse:
        return self.upsert_users([user])

    def update_users_partial(self, updates: List[Dict]) -> StreamResponse:
        return self.patch("users", data={"users": updates})

    def update_user_partial(self, update: Dict) -> StreamResponse:
        return self.update_users_partial([update])

    def delete_user(self, user_id: str, **options: Any) -> StreamResponse:
        return self.delete(f"users/{path_segment(user_id)}", options)

    def delete_users(
        self, user_ids: Iterable[str], delete_type: str, **options: Any
    ) -> StreamResponse:
        return self.post(
            "users/delete", data=dict(options, user=delete_type, user_ids=user_ids)
        )

    def restore_users(self, user_ids: Iterable[str]) -> StreamResponse:
        return self.post("users/restore", data={"user_ids": user_ids})

    def deactivate_user(self, user_id: str, **options: Any) -> StreamResponse:
        return self.post(f"users/{path_segment(user_id)}/deactivate", data=options)

    def deactivate_users(
        self, user_ids: Iterable[str], **options: Any
    ) -> StreamResponse:
        return self.post("users/deactivate", data=dict(options, user_ids=user_ids))

    def reactivate_user(self, user_id: str, **options: Any) -> StreamResponse:
        return self.post(f"users/{path_segment(user_id)}/reactivate", data=options)

    def export_user(self, user_id: str, **options: Any) -> StreamResponse:
        return self.get(f"users/{path_segment(user_id)}/export", options)

    def ban_user(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_user_id": target_id, **options}
        return self.post("moderation/ban", data=data)

    def shadow_ban(self, target_id: str, **options: Any) -> StreamResponse:
        return self.ban_user(target_id, shadow=True, **options)

    def remove_shadow_ban(self, target_id: str, **options: Any) -> StreamResponse:
        return self.unban_user(target_id, shadow=True, **options)

    def unban_user(self, target_id: str, **options: Any) -> StreamResponse:
        params = {"target_user_id": target_id, **options}
        return self.delete("moderation/ban", params)

    def query_banned_users(self, query_conditions: Dict) -> StreamResponse:
        return self.get(
            "query_banned_users", params={"payload": json.dumps(query_conditions)}
        )

    def query_future_channel_bans(self, **options: Any) -> StreamResponse:
        """
        Query future channel bans created by a user.

        :param options: Optional parameters including:
            - user_id: The ID of the user who created the bans
            - exclude_expired_bans: Whether to exclude expired bans
            - limit: Maximum number of results to return
            - offset: Number of results to skip

        :return: A StreamResponse containing the list of future channel bans
        """
        return self.get(
            "query_future_channel_bans", params={"payload": json.dumps(options)}
        )

    def block_user(
        self, blocked_user_id: str, user_id: str, **options: Any
    ) -> StreamResponse:
        data = {"blocked_user_id": blocked_user_id, "user_id": user_id, **options}
        return self.post("users/block", data=data)

    def unblock_user(
        self, blocked_user_id: str, user_id: str, **options: Any
    ) -> StreamResponse:
        data = {"blocked_user_id": blocked_user_id, "user_id": user_id, **options}
        return self.post("users/unblock", data=data)

    def get_blocked_users(self, user_id: str, **options: Any) -> StreamResponse:
        params = {"user_id": user_id, **options}
        return self.get("users/block", params=params)

    def run_message_action(self, message_id: str, data: Dict) -> StreamResponse:
        return self.post(f"messages/{path_segment(message_id)}/action", data=data)

    def flag_message(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_message_id": target_id, **options}
        return self.post("moderation/flag", data=data)

    def unflag_message(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_message_id": target_id, **options}
        return self.post("moderation/unflag", data=data)

    def query_message_flags(
        self, filter_conditions: Dict, **options: Any
    ) -> StreamResponse:
        params = {
            **options,
            "filter_conditions": filter_conditions,
        }
        return self.get(
            "moderation/flags/message", params={"payload": json.dumps(params)}
        )

    def flag_user(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_user_id": target_id, **options}
        return self.post("moderation/flag", data=data)

    def unflag_user(self, target_id: str, **options: Any) -> StreamResponse:
        data = {"target_user_id": target_id, **options}
        return self.post("moderation/unflag", data=data)

    def _query_flag_reports(self, **options: Any) -> StreamResponse:
        """
        Note: Do not use this.
        It is present for internal usage only.
        This function can, and will, break and/or be removed at any point in time.
        """
        data = {"filter_conditions": options}
        return self.post("moderation/reports", data=data)

    def _review_flag_report(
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
        return self.patch(f"moderation/reports/{path_segment(report_id)}", data=data)

    def mute_user(self, target_id: str, user_id: str, **options: Any) -> StreamResponse:
        data = {"target_id": target_id, "user_id": user_id, **options}
        return self.post("moderation/mute", data=data)

    def mute_users(
        self, target_ids: List[str], user_id: str, **options: Any
    ) -> StreamResponse:
        data = {"target_ids": target_ids, "user_id": user_id, **options}
        return self.post("moderation/mute", data=data)

    def unmute_user(self, target_id: str, user_id: str) -> StreamResponse:
        data = {"target_id": target_id, "user_id": user_id}
        return self.post("moderation/unmute", data=data)

    def unmute_users(self, target_ids: List[str], user_id: str) -> StreamResponse:
        data = {"target_ids": target_ids, "user_id": user_id}
        return self.post("moderation/unmute", data=data)

    def mark_all_read(self, user_id: str) -> StreamResponse:
        return self.post("channels/read", data={"user": {"id": user_id}})

    def translate_message(self, message_id: str, language: str) -> StreamResponse:
        return self.post(
            f"messages/{path_segment(message_id)}/translate",
            data={"language": language},
        )

    def commit_message(self, message_id: str) -> StreamResponse:
        return self.post(f"messages/{path_segment(message_id)}/commit")

    def pin_message(
        self, message_id: str, user_id: str, expiration: int = None
    ) -> StreamResponse:
        updates = {
            "set": {
                "pinned": True,
                "pin_expires": expiration,
            }
        }
        return self.update_message_partial(message_id, updates, user_id)

    def unpin_message(self, message_id: str, user_id: str) -> StreamResponse:
        updates = {
            "set": {
                "pinned": False,
            }
        }
        return self.update_message_partial(message_id, updates, user_id)

    def update_message(self, message: Dict) -> StreamResponse:
        if message.get("id") is None:
            raise ValueError("message must have an id")
        return self.post(
            f"messages/{path_segment(message['id'])}", data={"message": message}
        )

    def update_message_partial(
        self, message_id: str, updates: Dict, user_id: str, **options: Any
    ) -> StreamResponse:
        data = updates.copy()
        if user_id:
            data["user"] = {"id": user_id}
        data.update(options)
        return self.put(f"messages/{path_segment(message_id)}", data=data)

    def delete_message(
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
            # Send in body with acting user for server-side auth compatibility
            body = {"delete_for_me": True, "user": {"id": deleted_by}}
            return self.delete(f"messages/{path_segment(message_id)}", None, body)
        if deleted_by:
            params["deleted_by"] = deleted_by
        return self.delete(f"messages/{path_segment(message_id)}", params)

    def undelete_message(self, message_id: str, user_id: str) -> StreamResponse:
        return self.post(
            f"messages/{path_segment(message_id)}/undelete",
            data={"undeleted_by": user_id},
        )

    def get_message(self, message_id: str, **options: Any) -> StreamResponse:
        return self.get(f"messages/{path_segment(message_id)}", options)

    def query_message_history(
        self, filter: Dict = None, sort: List[Dict] = None, **options: Any
    ) -> StreamResponse:
        params = options.copy()
        params.update({"filter": filter, "sort": self.normalize_sort(sort)})
        return self.post("messages/history", data=params)

    def query_threads(
        self, filter: Dict = None, sort: List[Dict] = None, **options: Any
    ) -> StreamResponse:
        params = options.copy()
        params.update({"filter": filter, "sort": self.normalize_sort(sort)})
        return self.post("threads", data=params)

    def query_users(
        self, filter_conditions: Dict, sort: List[Dict] = None, **options: Any
    ) -> StreamResponse:
        params: Dict = options.copy()
        params.update(
            {"filter_conditions": filter_conditions, "sort": self.normalize_sort(sort)}
        )
        return self.get("users", params={"payload": json.dumps(params)})

    def query_channels(
        self, filter_conditions: Dict, sort: List[Dict] = None, **options: Any
    ) -> StreamResponse:
        params: Dict[str, Any] = {"state": True, "watch": False, "presence": False}
        params.update(options)
        params.update(
            {"filter_conditions": filter_conditions, "sort": self.normalize_sort(sort)}
        )
        return self.post("channels", data=params)

    def create_channel_type(self, data: Dict) -> StreamResponse:
        if "commands" not in data or not data["commands"]:
            data["commands"] = ["all"]
        return self.post("channeltypes", data=data)

    def get_channel_type(self, channel_type: str) -> StreamResponse:
        return self.get(f"channeltypes/{path_segment(channel_type)}")

    def list_channel_types(self) -> StreamResponse:
        return self.get("channeltypes")

    def update_channel_type(self, channel_type: str, **settings: Any) -> StreamResponse:
        return self.put(f"channeltypes/{path_segment(channel_type)}", data=settings)

    def delete_channel_type(self, channel_type: str) -> StreamResponse:
        return self.delete(f"channeltypes/{path_segment(channel_type)}")

    def channel(  # type: ignore
        self, channel_type: str, channel_id: str = None, data: Dict = None
    ) -> Channel:
        return Channel(self, channel_type, channel_id, data)

    def delete_channels(self, cids: Iterable[str], **options: Any) -> StreamResponse:
        return self.post("channels/delete", data=dict(options, cids=cids))

    def list_commands(self) -> StreamResponse:
        return self.get("commands")

    def create_command(self, data: Dict) -> StreamResponse:
        return self.post("commands", data=data)

    def delete_command(self, name: str) -> StreamResponse:
        return self.delete(f"commands/{path_segment(name)}")

    def get_command(self, name: str) -> StreamResponse:
        return self.get(f"commands/{path_segment(name)}")

    def update_command(self, name: str, **settings: Any) -> StreamResponse:
        return self.put(f"commands/{path_segment(name)}", data=settings)

    def add_device(
        self,
        device_id: str,
        push_provider: str,
        user_id: str,
        push_provider_name: str = None,
    ) -> StreamResponse:
        return self.post(
            "devices",
            data={
                "id": device_id,
                "push_provider": push_provider,
                "user_id": user_id,
                "push_provider_name": push_provider_name,
            },
        )

    def delete_device(self, device_id: str, user_id: str) -> StreamResponse:
        return self.delete("devices", {"id": device_id, "user_id": user_id})

    def get_devices(self, user_id: str) -> StreamResponse:
        return self.get("devices", {"user_id": user_id})

    def get_rate_limits(
        self,
        server_side: bool = False,
        android: bool = False,
        ios: bool = False,
        web: bool = False,
        endpoints: Iterable[str] = None,
    ) -> StreamResponse:
        params: Dict[str, Any] = {}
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

        return self.get("rate_limits", params)

    def search(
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
        return self.get("search", params={"payload": json.dumps(params)})

    def send_file(
        self, uri: str, url: str, name: str, user: Dict, content_type: str = None
    ) -> StreamResponse:
        headers = {
            "Authorization": self.auth_token,
            "stream-auth-type": "jwt",
            "X-Stream-Client": get_user_agent(),
        }
        parts = urlparse(url)
        if parts[0] == "":
            with open(url, "rb") as f:
                content = f.read()
        else:
            content = urlopen(
                Request(url, headers={"User-Agent": "Mozilla/5.0"})
            ).read()
        response = requests.post(
            f"{self.base_url}/{uri}",
            params=self.get_default_params(),
            data={"user": json.dumps(user)},
            files={"file": (name, content, content_type)},  # type: ignore
            headers=headers,
        )
        return self._parse_response(response)

    def create_blocklist(
        self, name: str, words: Iterable[str], type: str = "word"
    ) -> StreamResponse:
        return self.post(
            "blocklists", data={"name": name, "words": words, "type": type}
        )

    def list_blocklists(self) -> StreamResponse:
        return self.get("blocklists")

    def get_blocklist(self, name: str) -> StreamResponse:
        return self.get(f"blocklists/{path_segment(name)}")

    def update_blocklist(self, name: str, words: Iterable[str]) -> StreamResponse:
        return self.put(f"blocklists/{path_segment(name)}", data={"words": words})

    def delete_blocklist(self, name: str) -> StreamResponse:
        return self.delete(f"blocklists/{path_segment(name)}")

    def check_push(self, push_data: Dict) -> StreamResponse:
        return self.post("check_push", data=push_data)

    def check_sqs(
        self, sqs_key: str = None, sqs_secret: str = None, sqs_url: str = None
    ) -> StreamResponse:
        data = {"sqs_key": sqs_key, "sqs_secret": sqs_secret, "sqs_url": sqs_url}
        return self.post("check_sqs", data=data)

    def check_sns(
        self, sns_key: str = None, sns_secret: str = None, sns_topic_arn: str = None
    ) -> StreamResponse:
        data = {
            "sns_key": sns_key,
            "sns_secret": sns_secret,
            "sns_topic_arn": sns_topic_arn,
        }
        return self.post("check_sns", data=data)

    def get_permission(self, id: str) -> StreamResponse:
        return self.get(f"permissions/{path_segment(id)}")

    def create_permission(self, permission: Dict) -> StreamResponse:
        return self.post("permissions", data=permission)

    def update_permission(self, id: str, permission: Dict) -> StreamResponse:
        return self.put(f"permissions/{path_segment(id)}", data=permission)

    def delete_permission(self, id: str) -> StreamResponse:
        return self.delete(f"permissions/{path_segment(id)}")

    def list_permissions(self) -> StreamResponse:
        return self.get("permissions")

    def create_role(self, name: str) -> StreamResponse:
        return self.post("roles", data={"name": name})

    def delete_role(self, name: str) -> StreamResponse:
        return self.delete(f"roles/{path_segment(name)}")

    def list_roles(self) -> StreamResponse:
        return self.get("roles")

    def segment(  # type: ignore
        self,
        segment_type: SegmentType,
        segment_id: Optional[str] = None,
        data: Optional[SegmentData] = None,
    ) -> Segment:
        return Segment(
            client=self, segment_type=segment_type, segment_id=segment_id, data=data
        )

    def create_segment(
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
        return self.post("segments", data=payload)

    def get_segment(self, segment_id: str) -> StreamResponse:
        return self.get(f"segments/{path_segment(segment_id)}")

    def query_segments(
        self,
        filter_conditions: Optional[Dict] = None,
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
        return self.post("segments/query", data=payload)

    def update_segment(
        self, segment_id: str, data: SegmentUpdatableFields
    ) -> StreamResponse:
        return self.put(f"segments/{path_segment(segment_id)}", data=data)

    def delete_segment(self, segment_id: str) -> StreamResponse:
        return self.delete(f"segments/{path_segment(segment_id)}")

    def segment_target_exists(self, segment_id: str, target_id: str) -> StreamResponse:
        return self.get(
            f"segments/{path_segment(segment_id)}/target/{path_segment(target_id)}"
        )

    def add_segment_targets(
        self, segment_id: str, target_ids: List[str]
    ) -> StreamResponse:
        return self.post(
            f"segments/{path_segment(segment_id)}/addtargets",
            data={"target_ids": target_ids},
        )

    def query_segment_targets(
        self,
        segment_id: str,
        filter_conditions: Optional[Dict[str, Any]] = None,
        sort: Optional[List[SortParam]] = None,
        options: Optional[QuerySegmentTargetsOptions] = None,
    ) -> StreamResponse:
        payload: Dict[str, Union[Dict[str, Any], List[SortParam]]] = {}
        if filter_conditions is not None:
            payload["filter"] = filter_conditions
        if sort is not None:
            payload["sort"] = sort
        if options is not None:
            payload.update(cast(dict, options))
        return self.post(
            f"segments/{path_segment(segment_id)}/targets/query", data=payload
        )

    def remove_segment_targets(
        self, segment_id: str, target_ids: List[str]
    ) -> StreamResponse:
        return self.post(
            f"segments/{path_segment(segment_id)}/deletetargets",
            data={"target_ids": target_ids},
        )

    def campaign(  # type: ignore
        self, campaign_id: Optional[str] = None, data: Optional[CampaignData] = None
    ) -> Campaign:
        return Campaign(client=self, campaign_id=campaign_id, data=data)

    def create_campaign(
        self, campaign_id: Optional[str] = None, data: CampaignData = None
    ) -> StreamResponse:
        payload = {"id": campaign_id}
        if data is not None:
            payload.update(cast(dict, data))
        return self.post("campaigns", data=payload)

    def get_campaign(self, campaign_id: str) -> StreamResponse:
        return self.get(f"campaigns/{path_segment(campaign_id)}")

    def query_campaigns(
        self,
        filter_conditions: Optional[Dict[str, Any]] = None,
        sort: Optional[List[SortParam]] = None,
        options: Optional[QueryCampaignsOptions] = None,
    ) -> StreamResponse:
        payload = {}
        if filter_conditions is not None:
            payload["filter"] = filter_conditions
        if sort is not None:
            payload["sort"] = sort  # type: ignore
        if options is not None:
            payload.update(cast(dict, options))
        return self.post("campaigns/query", data=payload)

    def update_campaign(self, campaign_id: str, data: CampaignData) -> StreamResponse:
        return self.put(f"campaigns/{path_segment(campaign_id)}", data=data)

    def delete_campaign(self, campaign_id: str, **options: Any) -> StreamResponse:
        return self.delete(f"campaigns/{path_segment(campaign_id)}", options)

    def start_campaign(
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
        return self.post(f"campaigns/{path_segment(campaign_id)}/start", data=payload)

    def stop_campaign(self, campaign_id: str) -> StreamResponse:
        return self.post(f"campaigns/{path_segment(campaign_id)}/stop")

    def test_campaign(self, campaign_id: str, users: Iterable[str]) -> StreamResponse:
        return self.post(
            f"campaigns/{path_segment(campaign_id)}/test", data={"users": users}
        )

    def revoke_tokens(self, since: Union[str, datetime.datetime]) -> StreamResponse:
        if isinstance(since, datetime.datetime):
            since = since.isoformat()

        return self.update_app_settings(revoke_tokens_issued_before=since)

    def revoke_user_token(
        self, user_id: str, before: Union[str, datetime.datetime]
    ) -> StreamResponse:
        return self.revoke_users_token([user_id], before)

    def revoke_users_token(
        self, user_ids: Iterable[str], before: Union[str, datetime.datetime]
    ) -> StreamResponse:
        if isinstance(before, datetime.datetime):
            before = before.isoformat()

        updates = []
        for user_id in user_ids:
            updates.append(
                {"id": user_id, "set": {"revoke_tokens_issued_before": before}}
            )
        return self.update_users_partial(updates)

    def export_channel(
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

        return self.export_channels(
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

    def export_channels(
        self, channels: Iterable[Dict], **options: Any
    ) -> StreamResponse:
        return self.post("export_channels", data={"channels": channels, **options})

    def get_export_channel_status(self, task_id: str) -> StreamResponse:
        return self.get(f"export_channels/{path_segment(task_id)}")

    def export_users(self, user_ids: Iterable[str]) -> StreamResponse:
        return self.post("export/users", data={"user_ids": user_ids})

    def get_task(self, task_id: str) -> StreamResponse:
        return self.get(f"tasks/{path_segment(task_id)}")

    def send_user_custom_event(self, user_id: str, event: Dict) -> StreamResponse:
        return self.post(f"users/{path_segment(user_id)}/event", data={"event": event})

    def upsert_push_provider(self, push_provider_config: Dict) -> StreamResponse:
        return self.post("push_providers", data={"push_provider": push_provider_config})

    def delete_push_provider(self, provider_type: str, name: str) -> StreamResponse:
        return self.delete(
            f"push_providers/{path_segment(provider_type)}/{path_segment(name)}"
        )

    def list_push_providers(self) -> StreamResponse:
        return self.get("push_providers")

    def create_import_url(self, filename: str) -> StreamResponse:
        return self.post("import_urls", data={"filename": filename})

    def create_import(
        self, path: str, mode: Literal["insert", "upsert"] = "upsert"
    ) -> StreamResponse:
        return self.post("imports", data={"path": path, "mode": mode})

    def get_import(self, id: str) -> StreamResponse:
        return self.get(f"imports/{path_segment(id)}")

    def list_imports(self, options: Dict = None) -> StreamResponse:
        return self.get("imports", params=options)

    def unread_counts(self, user_id: str) -> StreamResponse:
        return self.get("unread", params={"user_id": user_id})

    def unread_counts_batch(self, user_ids: List[str]) -> StreamResponse:
        return self.post("unread_batch", data={"user_ids": user_ids})

    def query_drafts(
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
        return self.post("drafts/query", data=data)

    def create_reminder(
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
        if remind_at is not None:
            # Format as ISO 8601 date string without microseconds
            data["remind_at"] = remind_at.strftime("%Y-%m-%dT%H:%M:%SZ")
        return self.post(f"messages/{path_segment(message_id)}/reminders", data=data)

    def update_reminder(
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
        if remind_at is not None:
            # Format as ISO 8601 date string without microseconds
            data["remind_at"] = remind_at.strftime("%Y-%m-%dT%H:%M:%SZ")
        return self.patch(f"messages/{path_segment(message_id)}/reminders", data=data)

    def delete_reminder(self, message_id: str, user_id: str) -> StreamResponse:
        """
        Deletes a reminder for a message.

        :param message_id: The ID of the message with the reminder
        :param user_id: The ID of the user who owns the reminder
        :return: API response
        """
        return self.delete(
            f"messages/{path_segment(message_id)}/reminders",
            params={"user_id": user_id},
        )

    def query_reminders(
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
        return self.post("reminders/query", data=params)

    def update_scheduled_message(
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
        return self.patch(
            f"scheduled_messages/{path_segment(scheduled_message_id)}", data=data
        )

    def delete_scheduled_message(self, scheduled_message_id: str) -> StreamResponse:
        return self.delete(f"scheduled_messages/{path_segment(scheduled_message_id)}")

    def send_scheduled_message_now(self, scheduled_message_id: str) -> StreamResponse:
        return self.post(
            f"scheduled_messages/{path_segment(scheduled_message_id)}/send_now"
        )

    def query_scheduled_messages(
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
        return self.post("scheduled_messages/query", data=data)

    def get_user_locations(self, user_id: str, **options: Any) -> StreamResponse:
        params = {"user_id": user_id, **options}
        return self.get("users/live_locations", params=params)

    def update_user_location(
        self,
        user_id: str,
        message_id: str,
        options: Optional[SharedLocationsOptions] = None,
    ) -> StreamResponse:
        data = {"message_id": message_id}
        if options is not None:
            data.update(cast(dict, options))
        params = {"user_id": user_id, **options}
        return self.put("users/live_locations", data=data, params=params)

    def mark_delivered(self, data: Dict[str, Any]) -> Optional[StreamResponse]:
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

        # Extract user_id from data
        user_id = data.get("user_id") or data.get("user", {}).get("id")
        if not user_id:
            raise ValueError("user_id must be provided")

        params = {"user_id": user_id}
        return self.post("channels/delivered", data=data, params=params)

    def mark_delivered_simple(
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
        return self.mark_delivered(data=data)

    def update_channels_batch(self, options: ChannelsBatchOptions) -> StreamResponse:
        """
        Updates channels in batch based on the provided options.

        :param options: ChannelsBatchOptions containing operation, filter, and operation-specific data.
        :return: StreamResponse containing task_id.
        """
        if options is None:
            raise ValueError("options must not be None")

        return self.put("channels/batch", data=options)

    def channel_batch_updater(self) -> "ChannelBatchUpdater":
        """
        Returns a ChannelBatchUpdater instance for batch channel operations.

        :return: ChannelBatchUpdater instance.
        """
        from stream_chat.channel_batch_updater import ChannelBatchUpdater

        return ChannelBatchUpdater(self)

    def query_team_usage_stats(self, **options: Any) -> StreamResponse:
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
        return self.post("stats/team_usage", data=options)
