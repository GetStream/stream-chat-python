from typing import Any
from urllib.parse import quote


def path_segment(value: Any) -> str:
    """
    Encode a value as exactly one segment of a request path, so that an ID can
    hold any character and never changes which endpoint the request reaches.

    :param value: the raw (not yet encoded) value, e.g. a user ID
    :return: the percent-encoded segment
    :raises ValueError: if the value cannot be a path segment
    """
    # format() rather than str(): it renders str-based enums the way f-strings do
    segment = "" if value is None else format(value)
    if segment in ("", ".", ".."):
        raise ValueError(f"{value!r} cannot be used as an ID in a request path")
    return quote(segment, safe="")
