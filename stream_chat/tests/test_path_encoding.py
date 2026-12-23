import enum
import inspect
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from string import Formatter
from typing import Any, Dict, Iterator, List, NamedTuple
from urllib.parse import unquote

import pytest
from aiohttp import web
from aiohttp.test_utils import RawTestServer

from stream_chat import StreamChat
from stream_chat.async_chat import StreamChatAsync
from stream_chat.async_chat.campaign import Campaign as AsyncCampaign
from stream_chat.async_chat.channel import Channel as AsyncChannel
from stream_chat.async_chat.segment import Segment as AsyncSegment
from stream_chat.base.exceptions import StreamChannelException
from stream_chat.base.path import path_segment
from stream_chat.campaign import Campaign
from stream_chat.channel import Channel
from stream_chat.segment import Segment
from stream_chat.types.segment import SegmentType

RESERVED_IDS = [
    "../users/other",
    "x?hard_delete=true#",
    "a/b",
    "a%2Fb",
    "a%252Fb",
    "a\\b",
    "a b+c",
    "!members-abc",
    "é",
    "a;",
    "..;",
]
INVALID_IDS = [None, "", ".", ".."]
# Channel methods that also work without a channel ID
QUERIES = ("create", "query")

SYNC_CLASSES = {
    "client": StreamChat,
    "channel": Channel,
    "segment": Segment,
    "campaign": Campaign,
}
ASYNC_CLASSES = {
    "client": StreamChatAsync,
    "channel": AsyncChannel,
    "segment": AsyncSegment,
    "campaign": AsyncCampaign,
}


class Case(NamedTuple):
    owner: str
    method: str
    # Placeholders are the names of the arguments that end up in the path
    template: str
    # The other arguments the method needs
    extra: Dict[str, Any] = {}

    @property
    def path_args(self) -> List[str]:
        return [name for _, name, _, _ in Formatter().parse(self.template) if name]


CHANNEL = "channels/{channel_type}/{channel_id}"
MEMBER = CHANNEL + "/member/{user_id}"
USER = {"user_id": "user-1"}
UPLOAD = {"url": __file__, "name": "file.txt", "user": {"id": "user-1"}}

CASES = [
    Case("client", "delete_user", "users/{user_id}"),
    Case("client", "deactivate_user", "users/{user_id}/deactivate"),
    Case("client", "reactivate_user", "users/{user_id}/reactivate"),
    Case("client", "export_user", "users/{user_id}/export"),
    Case("client", "send_user_custom_event", "users/{user_id}/event", {"event": {}}),
    Case("client", "run_message_action", "messages/{message_id}/action", {"data": {}}),
    Case(
        "client",
        "_review_flag_report",
        "moderation/reports/{report_id}",
        {"review_result": "reviewed", **USER},
    ),
    Case(
        "client",
        "translate_message",
        "messages/{message_id}/translate",
        {"language": "nl"},
    ),
    Case("client", "commit_message", "messages/{message_id}/commit"),
    Case("client", "pin_message", "messages/{message_id}", USER),
    Case("client", "unpin_message", "messages/{message_id}", USER),
    Case("client", "update_message", "messages/{message_id}"),
    Case(
        "client",
        "update_message_partial",
        "messages/{message_id}",
        {"updates": {}, **USER},
    ),
    Case("client", "delete_message", "messages/{message_id}"),
    Case(
        "client",
        "delete_message",
        "messages/{message_id}",
        {"delete_for_me": True, "deleted_by": "user-1"},
    ),
    Case("client", "undelete_message", "messages/{message_id}/undelete", USER),
    Case("client", "get_message", "messages/{message_id}"),
    Case("client", "create_reminder", "messages/{message_id}/reminders", USER),
    Case("client", "update_reminder", "messages/{message_id}/reminders", USER),
    Case("client", "delete_reminder", "messages/{message_id}/reminders", USER),
    Case("client", "get_channel_type", "channeltypes/{channel_type}"),
    Case("client", "update_channel_type", "channeltypes/{channel_type}"),
    Case("client", "delete_channel_type", "channeltypes/{channel_type}"),
    Case("client", "get_command", "commands/{name}"),
    Case("client", "update_command", "commands/{name}"),
    Case("client", "delete_command", "commands/{name}"),
    Case("client", "get_blocklist", "blocklists/{name}"),
    Case("client", "update_blocklist", "blocklists/{name}", {"words": []}),
    Case("client", "delete_blocklist", "blocklists/{name}"),
    Case("client", "get_permission", "permissions/{id}"),
    Case("client", "update_permission", "permissions/{id}", {"permission": {}}),
    Case("client", "delete_permission", "permissions/{id}"),
    Case("client", "delete_role", "roles/{name}"),
    Case("client", "get_segment", "segments/{segment_id}"),
    Case("client", "update_segment", "segments/{segment_id}", {"data": {}}),
    Case("client", "delete_segment", "segments/{segment_id}"),
    Case("client", "segment_target_exists", "segments/{segment_id}/target/{target_id}"),
    Case(
        "client",
        "add_segment_targets",
        "segments/{segment_id}/addtargets",
        {"target_ids": []},
    ),
    Case("client", "query_segment_targets", "segments/{segment_id}/targets/query"),
    Case(
        "client",
        "remove_segment_targets",
        "segments/{segment_id}/deletetargets",
        {"target_ids": []},
    ),
    Case("client", "get_campaign", "campaigns/{campaign_id}"),
    Case("client", "update_campaign", "campaigns/{campaign_id}", {"data": {}}),
    Case("client", "delete_campaign", "campaigns/{campaign_id}"),
    Case("client", "start_campaign", "campaigns/{campaign_id}/start"),
    Case("client", "stop_campaign", "campaigns/{campaign_id}/stop"),
    Case("client", "test_campaign", "campaigns/{campaign_id}/test", {"users": []}),
    Case("client", "get_export_channel_status", "export_channels/{task_id}"),
    Case("client", "get_task", "tasks/{task_id}"),
    Case("client", "delete_push_provider", "push_providers/{provider_type}/{name}"),
    Case("client", "get_import", "imports/{id}"),
    Case(
        "client",
        "update_scheduled_message",
        "scheduled_messages/{scheduled_message_id}",
        {"message": {}},
    ),
    Case(
        "client",
        "delete_scheduled_message",
        "scheduled_messages/{scheduled_message_id}",
    ),
    Case(
        "client",
        "send_scheduled_message_now",
        "scheduled_messages/{scheduled_message_id}/send_now",
    ),
    Case("channel", "send_message", CHANNEL + "/message", {"message": {}, **USER}),
    Case("channel", "send_event", CHANNEL + "/event", {"event": {}, **USER}),
    Case(
        "channel",
        "send_reaction",
        "messages/{message_id}/reaction",
        {"reaction": {}, **USER},
    ),
    Case(
        "channel",
        "delete_reaction",
        "messages/{message_id}/reaction/{reaction_type}",
        USER,
    ),
    Case("channel", "get_replies", "messages/{parent_id}/replies"),
    Case("channel", "get_reactions", "messages/{message_id}/reactions"),
    Case("channel", "create", CHANNEL + "/query", USER),
    Case("channel", "query", CHANNEL + "/query"),
    Case("channel", "get_messages", CHANNEL + "/messages", {"message_ids": ["m"]}),
    Case("channel", "update", CHANNEL, {"channel_data": {}}),
    Case("channel", "update_partial", CHANNEL),
    Case("channel", "delete", CHANNEL),
    Case("channel", "truncate", CHANNEL + "/truncate"),
    Case("channel", "add_members", CHANNEL, {"members": []}),
    Case("channel", "assign_roles", CHANNEL, {"members": []}),
    Case("channel", "invite_members", CHANNEL, {"user_ids": []}),
    Case("channel", "add_moderators", CHANNEL, {"user_ids": []}),
    Case("channel", "remove_members", CHANNEL, {"user_ids": []}),
    Case("channel", "demote_moderators", CHANNEL, {"user_ids": []}),
    Case("channel", "mark_read", CHANNEL + "/read", USER),
    Case("channel", "mark_unread", CHANNEL + "/unread", USER),
    Case("channel", "accept_invite", CHANNEL, USER),
    Case("channel", "reject_invite", CHANNEL, USER),
    Case("channel", "send_file", CHANNEL + "/file", UPLOAD),
    Case("channel", "send_image", CHANNEL + "/image", UPLOAD),
    Case("channel", "delete_file", CHANNEL + "/file", {"url": "u"}),
    Case("channel", "delete_image", CHANNEL + "/image", {"url": "u"}),
    Case("channel", "hide", CHANNEL + "/hide", USER),
    Case("channel", "show", CHANNEL + "/show", USER),
    Case("channel", "pin", MEMBER),
    Case("channel", "unpin", MEMBER),
    Case("channel", "archive", MEMBER),
    Case("channel", "unarchive", MEMBER),
    Case("channel", "update_member_partial", MEMBER),
    Case("channel", "create_draft", CHANNEL + "/draft", {"message": {}, **USER}),
    Case("channel", "delete_draft", CHANNEL + "/draft", USER),
    Case("channel", "get_draft", CHANNEL + "/draft", USER),
    Case("channel", "add_filter_tags", CHANNEL, {"tags": []}),
    Case("channel", "remove_filter_tags", CHANNEL, {"tags": []}),
    Case("segment", "get", "segments/{segment_id}"),
    Case("segment", "update", "segments/{segment_id}", {"data": {}}),
    Case("segment", "delete", "segments/{segment_id}"),
    Case("segment", "target_exists", "segments/{segment_id}/target/{target_id}"),
    Case(
        "segment", "add_targets", "segments/{segment_id}/addtargets", {"target_ids": []}
    ),
    Case("segment", "query_targets", "segments/{segment_id}/targets/query"),
    Case(
        "segment",
        "remove_targets",
        "segments/{segment_id}/deletetargets",
        {"target_ids": []},
    ),
    Case("campaign", "get", "campaigns/{campaign_id}"),
    Case("campaign", "update", "campaigns/{campaign_id}", {"data": {}}),
    Case("campaign", "delete", "campaigns/{campaign_id}"),
    Case("campaign", "start", "campaigns/{campaign_id}/start"),
    Case("campaign", "stop", "campaigns/{campaign_id}/stop"),
]

# These take a whole path from the caller, or add the base URL to one
TAKES_A_PATH = {"_make_request", "send_file"}


def _params(classes: Dict[str, type]) -> List[Any]:
    return [
        pytest.param(case, id=f"{case.owner}.{case.method}")
        for case in CASES
        if hasattr(classes[case.owner], case.method)
    ]


def _call(client: Any, case: Case, ids: Dict[str, Any]) -> Any:
    ids = dict(ids)
    target = client
    if case.owner == "channel":
        target = client.channel(
            ids.pop("channel_type", "messaging"), ids.pop("channel_id", "general")
        )
    elif case.owner == "segment":
        target = client.segment(SegmentType.USER, ids.pop("segment_id"))
    elif case.owner == "campaign":
        target = client.campaign(ids.pop("campaign_id"))
    elif case.method == "update_message":
        ids = {"message": {"id": ids["message_id"]}}
    return getattr(target, case.method)(**case.extra, **ids)


def _ordinary_ids(case: Case) -> Dict[str, Any]:
    return {name: f"{name}-Ab_1" for name in case.path_args}


def _reserved_ids(case: Case) -> Iterator[Dict[str, Any]]:
    for name in case.path_args:
        for value in RESERVED_IDS:
            yield {**_ordinary_ids(case), name: value}


def _invalid_ids(case: Case) -> Iterator[Dict[str, Any]]:
    for name in case.path_args:
        for value in INVALID_IDS:
            if name == "channel_id" and value is None:
                continue  # see test_channel_without_id
            if name == "channel_id" and value == "" and case.method in QUERIES:
                continue  # see test_query_channel_with_an_empty_id
            yield {**_ordinary_ids(case), name: value}


def _assert_segments(target: str, case: Case, ids: Dict[str, Any]) -> None:
    path = target.split("?")[0]
    expected = [part.format(**ids) for part in case.template.split("/")]
    assert path.startswith("/")
    assert [unquote(part) for part in path[1:].split("/")] == expected, target
    assert "#" not in target


@pytest.fixture(scope="module")
def sync_server() -> Iterator[Any]:
    """Records the target of every request line, exactly as received."""
    targets: List[str] = []

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def handle_request(self) -> None:
            targets.append(self.requestline.split(" ")[1])
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            body = b'{"channel": {"id": "generated"}}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_request

        def log_message(self, *args: Any) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    client = StreamChat(
        api_key="key",
        api_secret="secret",
        base_url=f"http://127.0.0.1:{server.server_port}",
    )
    yield client, targets
    client.session.close()
    server.shutdown()
    server.server_close()


@pytest.fixture
def sync_wire(sync_server: Any) -> Any:
    sync_server[1].clear()
    return sync_server


@pytest.fixture
async def async_wire() -> Any:
    targets: List[str] = []

    async def handler(request: web.BaseRequest) -> web.Response:
        targets.append(request.raw_path)
        await request.read()
        return web.json_response({"channel": {"id": "generated"}})

    async with RawTestServer(handler) as server:
        async with StreamChatAsync(
            api_key="key", api_secret="secret", base_url=str(server.make_url("/"))
        ) as client:
            yield client, targets


@pytest.mark.parametrize("case", _params(SYNC_CLASSES))
def test_sync_paths(sync_wire: Any, case: Case) -> None:
    client, targets = sync_wire
    ids = _ordinary_ids(case)
    _call(client, case, ids)
    assert targets.pop().split("?")[0] == "/" + case.template.format(**ids)

    for ids in _reserved_ids(case):
        _call(client, case, ids)
        _assert_segments(targets.pop(), case, ids)

    for ids in _invalid_ids(case):
        with pytest.raises((ValueError, StreamChannelException)):
            _call(client, case, ids)
    assert targets == []


@pytest.mark.parametrize("case", _params(ASYNC_CLASSES))
async def test_async_paths(async_wire: Any, case: Case) -> None:
    client, targets = async_wire
    ids = _ordinary_ids(case)
    await _call(client, case, ids)
    assert targets.pop().split("?")[0] == "/" + case.template.format(**ids)

    for ids in _reserved_ids(case):
        await _call(client, case, ids)
        _assert_segments(targets.pop(), case, ids)

    for ids in _invalid_ids(case):
        with pytest.raises((ValueError, StreamChannelException)):
            await _call(client, case, ids)
    assert targets == []


@pytest.mark.parametrize("classes", [SYNC_CLASSES, ASYNC_CLASSES], ids=["sync", "aio"])
def test_every_method_with_an_id_in_the_path_has_a_case(
    classes: Dict[str, type],
) -> None:
    builds_a_path = re.compile(r'f"[^"\n]*\{[^"\n]*/|f"[^"\n]*/[^"\n]*\{|self\.url\b')
    covered = {(case.owner, case.method) for case in CASES}
    missing = []
    for owner, cls in classes.items():
        for name, method in inspect.getmembers(cls, inspect.isfunction):
            if owner == "client":
                needs_case = name not in TAKES_A_PATH and builds_a_path.search(
                    inspect.getsource(method)
                )
            elif owner == "channel":
                needs_case = builds_a_path.search(inspect.getsource(method))
            else:
                needs_case = name in vars(cls) and not name.startswith("_")
                needs_case = needs_case and name != "create"
            if needs_case and (owner, name) not in covered:
                missing.append(f"{owner}.{name}")
    assert missing == []


def test_channel_without_id(sync_wire: Any) -> None:
    client, targets = sync_wire
    channel = client.channel("a/b")
    with pytest.raises(StreamChannelException, match="channel does not have an id"):
        channel.truncate()
    assert targets == []

    channel.query()
    assert targets.pop().split("?")[0] == "/channels/a%2Fb/query"
    assert channel.id == "generated"


async def test_async_channel_without_id(async_wire: Any) -> None:
    client, targets = async_wire
    channel = client.channel("a/b")
    with pytest.raises(StreamChannelException, match="channel does not have an id"):
        await channel.truncate()
    assert targets == []

    await channel.query()
    assert targets.pop().split("?")[0] == "/channels/a%2Fb/query"
    assert channel.id == "generated"


def test_query_channel_with_an_empty_id(sync_wire: Any) -> None:
    client, targets = sync_wire
    channel = client.channel("messaging", "", {"members": ["user-1", "user-2"]})
    with pytest.raises(ValueError, match="cannot be used as an ID"):
        channel.truncate()
    assert targets == []

    channel.create("user-1")
    assert targets.pop().split("?")[0] == "/channels/messaging/query"
    assert channel.id == "generated"


async def test_async_query_channel_with_an_empty_id(async_wire: Any) -> None:
    client, targets = async_wire
    channel = client.channel("messaging", "", {"members": ["user-1", "user-2"]})
    with pytest.raises(ValueError, match="cannot be used as an ID"):
        await channel.truncate()
    assert targets == []

    await channel.create("user-1")
    assert targets.pop().split("?")[0] == "/channels/messaging/query"
    assert channel.id == "generated"


def test_cid_is_not_encoded(sync_wire: Any) -> None:
    channel = sync_wire[0].channel("messaging", "!members-a/b")
    assert channel.url == "channels/messaging/%21members-a%2Fb"
    assert channel.cid == "messaging:!members-a/b"


class Provider(str, enum.Enum):
    FIREBASE = "firebase"


@pytest.mark.parametrize(
    "value, expected",
    [
        ("user-1_A", "user-1_A"),
        ("!members-abc", "%21members-abc"),
        ("../users/other", "..%2Fusers%2Fother"),
        ("x?hard_delete=true#", "x%3Fhard_delete%3Dtrue%23"),
        ("a%2Fb", "a%252Fb"),
        ("a\\b", "a%5Cb"),
        ("...", "..."),
        (42, "42"),
        (0, "0"),
    ],
)
def test_path_segment(value: Any, expected: str) -> None:
    assert path_segment(value) == expected


def test_path_segment_renders_enums_like_an_f_string() -> None:
    assert path_segment(Provider.FIREBASE) == f"{Provider.FIREBASE}"


@pytest.mark.parametrize("value", INVALID_IDS)
def test_path_segment_rejects(value: Any) -> None:
    with pytest.raises(ValueError, match="cannot be used as an ID"):
        path_segment(value)
