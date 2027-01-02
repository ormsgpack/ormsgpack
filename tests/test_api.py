# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import ctypes
import datetime
import inspect
import platform
import re
from collections.abc import Callable
from typing import cast

import msgpack
import pytest

import ormsgpack

SIMPLE_TYPES = (1, 1.0, -1, None, "str", True, False)


def test_simple_msgpack() -> None:
    """
    packb() equivalent to msgpack on simple types
    """
    for obj in SIMPLE_TYPES:
        assert ormsgpack.packb(obj, option=None) == msgpack.packb(obj)


def test_simple_round_trip() -> None:
    """
    packb(), unpackb() round trip on simple types
    """
    for obj in SIMPLE_TYPES:
        assert ormsgpack.unpackb(ormsgpack.packb(obj, option=None), option=None) == obj


def test_unpackb_invalid_type() -> None:
    """
    unpackb() invalid type
    """
    val: object
    for val in (1, 3.14, [], {}, None):
        with pytest.raises(ormsgpack.MsgpackDecodeError):
            ormsgpack.unpackb(val)  # ty: ignore[invalid-argument-type]


def test_unpackb_bytes() -> None:
    assert ormsgpack.unpackb(b"\x90") == []


def test_unpackb_bytearray() -> None:
    assert ormsgpack.unpackb(bytearray(b"\x90")) == []


def test_unpackb_memoryview() -> None:
    assert ormsgpack.unpackb(memoryview(b"\x90")) == []


@pytest.mark.parametrize(
    "value",
    (
        pytest.param(b"\xa2a\xc0", id="fixstr-invalid-utf8"),
        pytest.param(b"\xa2a", id="fixstr-truncated"),
        pytest.param(b"\xd9\x02a\xc0", id="str8-invalid-utf8"),
        pytest.param(b"\xd9\x02a", id="str8-truncated"),
        pytest.param(b"\xda\x02a\xc0", id="str16-invalid-utf8"),
        pytest.param(b"\xda\x02a", id="str16-truncated"),
        pytest.param(b"\xdb\x02a\xc0", id="str32-invalid-utf8"),
        pytest.param(b"\xdb\x02a", id="str32-truncated"),
        pytest.param(b"\xc4\x02a", id="bin8-truncated"),
        pytest.param(b"\xc5\x02a", id="bin16-truncated"),
        pytest.param(b"\xc6\x02a", id="bin32-truncated"),
        pytest.param(b"\xc1", id="reserved-marker"),
        pytest.param(b"\x91", id="fixarray-missing-item"),
        pytest.param(b"\x91\xc1", id="fixarray-reserved-item-marker"),
        pytest.param(b"\xdc\x00\x01", id="array16-missing-item"),
        pytest.param(b"\xdc\x00\x01\xc1", id="array16-reserved-item-marker"),
        pytest.param(b"\xdd\x00\x00\x00\x01", id="array32-missing-item"),
        pytest.param(b"\xdd\x00\x00\x00\x01\xc1", id="array32-reserved-item-marker"),
        pytest.param(b"\x81", id="fixmap-missing-key"),
        pytest.param(b"\x81\xc1\x00", id="fixmap-reserved-key-marker"),
        pytest.param(b"\xde\x00\x01", id="map16-missing-key"),
        pytest.param(b"\xde\x00\x01\xc1\x00", id="map16-reserved-key-marker"),
        pytest.param(b"\xdf\x00\x00\x00\x01", id="map32-missing-key"),
        pytest.param(b"\xdf\x00\x00\x00\x01\xc1\x00", id="map32-reserved-key-marker"),
    ),
)
def test_invalid_data(value: bytes) -> None:
    with pytest.raises(ormsgpack.MsgpackDecodeError):
        ormsgpack.unpackb(value)

    with pytest.raises(ValueError):
        ormsgpack.Fragment(value)


@pytest.mark.parametrize(
    "value",
    (
        b"\x01\x02",
        b"\xc0\x00",
        b"\x90\x90",
        b"\x80\xc1",
        msgpack.packb([1, 2, 3]) + b"\x00",
        msgpack.packb({"a": 1}) + msgpack.packb({"b": 2}),
    ),
)
def test_trailing_data(value: bytes) -> None:
    for obj in (value, bytearray(value), memoryview(value)):
        with pytest.raises(ormsgpack.MsgpackDecodeError):
            ormsgpack.unpackb(obj)

    with pytest.raises(ValueError):
        ormsgpack.Fragment(value)


@pytest.mark.parametrize(
    "obj, option",
    (
        pytest.param([1000, 2000], 0, id="list"),
        pytest.param([[1000], [2000]], 0, id="nested-list"),
        pytest.param({"a" * 65: 1000, "b" * 65: 2000}, 0, id="dict"),
        pytest.param([{"a" * 65: 1000}, {"b" * 65: 2000}], 0, id="nested-dict"),
        pytest.param(
            {1000: 1000, 2000: 2000}, ormsgpack.OPT_NON_STR_KEYS, id="dict-int-key"
        ),
        pytest.param(
            {(1000, 2000): 1000}, ormsgpack.OPT_NON_STR_KEYS, id="dict-tuple-key"
        ),
    ),
)
def test_truncated_data(obj: object, option: int) -> None:
    packed = msgpack.packb(obj)[:-1]
    with pytest.raises(ormsgpack.MsgpackDecodeError):
        ormsgpack.unpackb(packed, option=option)


@pytest.mark.parametrize(
    "value, option",
    (
        pytest.param(
            b"\xdc\xff\xff",
            0,
            id="array",
        ),
        pytest.param(
            b"\x81\xa0\xdc\xff\xff",
            0,
            id="array-in-map",
        ),
        pytest.param(
            b"\x81\xdc\xff\xff",
            ormsgpack.OPT_NON_STR_KEYS,
            id="tuple-map-key",
        ),
    ),
)
@pytest.mark.disable_leak_check
@pytest.mark.skipif(
    platform.python_implementation() != "CPython",
    reason="tracemalloc is only supported on CPython",
)
def test_truncated_array(value: bytes, option: int) -> None:
    import tracemalloc

    # The array declares 65535 elements, but the input ends after the header.
    # Preallocating the declared length would take about 512 KiB, so a low
    # allocation peak shows the length was not trusted.
    tracemalloc.start()
    try:
        with pytest.raises(ormsgpack.MsgpackDecodeError):
            ormsgpack.unpackb(value, option=option)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < 16_000


@pytest.mark.parametrize(
    "wrap, wrap_outer",
    (
        pytest.param(lambda v: [v], None, id="list"),
        pytest.param(lambda v: {"k": v}, None, id="dict"),
        pytest.param(lambda v: (v,), lambda v: {v: None}, id="dict-key"),
    ),
)
def test_packb_recursion_limit(
    wrap: Callable[[object], object],
    wrap_outer: Callable[[object], object] | None,
) -> None:
    if wrap_outer is None:
        wrap_outer = wrap
    option = ormsgpack.OPT_NON_STR_KEYS
    value = None
    for _ in range(254):
        value = wrap(value)

    ormsgpack.packb(wrap_outer(value), option=option)

    with pytest.raises(
        ormsgpack.MsgpackEncodeError, match=r"^Recursion limit reached$"
    ):
        ormsgpack.packb(wrap_outer(wrap(value)), option=option)


@pytest.mark.parametrize(
    "wrap, wrap_outer",
    (
        pytest.param(lambda v: b"\x91" + v, None, id="list"),
        pytest.param(lambda v: b"\x81\xa1k" + v, None, id="dict"),
        pytest.param(
            lambda v: b"\x91" + v, lambda v: b"\x81" + v + b"\xc0", id="dict-key"
        ),
    ),
)
def test_unpackb_recursion_limit(
    wrap: Callable[[bytes], bytes],
    wrap_outer: Callable[[bytes], bytes] | None,
) -> None:
    if wrap_outer is None:
        wrap_outer = wrap
    option = ormsgpack.OPT_NON_STR_KEYS
    value = b"\xc0"
    for _ in range(1021):
        value = wrap(value)

    ormsgpack.unpackb(wrap_outer(value), option=option)

    with pytest.raises(
        ormsgpack.MsgpackDecodeError, match=r"^Recursion limit reached$"
    ):
        ormsgpack.unpackb(wrap_outer(wrap(value)), option=option)


def test_version() -> None:
    """
    __version__
    """
    assert re.match(r"^\d+\.\d+(\.\d+)?$", ormsgpack.__version__)


def test_valueerror() -> None:
    """
    ormsgpack.MsgpackDecodeError is a subclass of ValueError
    """
    with pytest.raises(ormsgpack.MsgpackDecodeError):
        ormsgpack.unpackb(b"\x91")
    with pytest.raises(ValueError):
        ormsgpack.unpackb(b"\x91")


@pytest.mark.parametrize(
    "args",
    (
        [],
        [None],
        [None, None],
        [None, None, None],
    ),
)
@pytest.mark.parametrize(
    "kwargs",
    (
        {},
        {"default": None},
        {"option": None},
        {"default": None, "option": None},
    ),
)
def test_packb_args(args: list[None], kwargs: dict[str, None]) -> None:
    if (
        args
        and not (len(args) >= 2 and "default" in kwargs)
        and not (len(args) >= 3 and "option" in kwargs)
    ):
        assert ormsgpack.packb(*args, **kwargs) == b"\xc0"
    else:
        with pytest.raises(TypeError):
            ormsgpack.packb(*args, **kwargs)


def test_packb_unknown_kwarg() -> None:
    with pytest.raises(TypeError):
        ormsgpack.packb(None, zxc=None)  # ty: ignore[unknown-argument]


def test_packb_non_interned_kwarg() -> None:
    assert (
        ormsgpack.packb(
            None,
            **{
                b"default".decode(): None,
                b"option".decode(): None,
            },
        )
        == b"\xc0"
    )


@pytest.mark.parametrize(
    "args",
    (
        [],
        [b"\xc0"],
    ),
)
@pytest.mark.parametrize(
    "kwargs",
    (
        {},
        {"ext_hook": None},
        {"option": None},
        {"ext_hook": None, "option": None},
    ),
)
def test_unpackb_args(args: list[bytes], kwargs: dict[str, None]) -> None:
    if args:
        assert ormsgpack.unpackb(*args, **kwargs) is None
    else:
        with pytest.raises(TypeError):
            ormsgpack.unpackb(*args, **kwargs)


def test_unpackb_unknown_kwarg() -> None:
    with pytest.raises(TypeError):
        ormsgpack.unpackb(b"\xc0", zxc=None)  # ty: ignore[unknown-argument]


def test_unpackb_non_interned_kwarg() -> None:
    assert (
        ormsgpack.unpackb(
            b"\xc0",
            **{
                b"ext_hook".decode(): None,
                b"option".decode(): None,
            },
        )
        is None
    )


@pytest.mark.parametrize(
    "option",
    (
        1 << 16,
        True,
        -1,
        9223372036854775809,
    ),
)
def test_packb_invalid_option(option: int) -> None:
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(True, option=option)


@pytest.mark.parametrize(
    "option",
    (
        ormsgpack.OPT_NAIVE_UTC,
        ormsgpack.OPT_OMIT_MICROSECONDS,
        ormsgpack.OPT_PASSTHROUGH_BIG_INT,
        ormsgpack.OPT_PASSTHROUGH_DATACLASS,
        ormsgpack.OPT_PASSTHROUGH_DATETIME,
        ormsgpack.OPT_PASSTHROUGH_SUBCLASS,
        ormsgpack.OPT_PASSTHROUGH_TUPLE,
        ormsgpack.OPT_SERIALIZE_NUMPY,
        ormsgpack.OPT_SERIALIZE_PYDANTIC,
        ormsgpack.OPT_SORT_KEYS,
        ormsgpack.OPT_UTC_Z,
        True,
        -1,
        9223372036854775809,
    ),
)
def test_unpackb_invalid_option(option: int) -> None:
    with pytest.raises(ormsgpack.MsgpackDecodeError):
        ormsgpack.unpackb(b"\x00", option=option)


def test_opts_multiple() -> None:
    """
    packb() multiple option
    """
    assert ormsgpack.packb(
        [1, datetime.datetime(2000, 1, 1, 2, 3, 4)],
        option=ormsgpack.OPT_SERIALIZE_NUMPY | ormsgpack.OPT_NAIVE_UTC,
    ) == msgpack.packb([1, "2000-01-01T02:03:04+00:00"])


@pytest.mark.skipif(
    platform.python_implementation() == "GraalVM",
    reason="function signatures are missing on GraalPy",
)
def test_packb_signature() -> None:
    """
    packb() valid __text_signature__
    """
    assert (
        str(inspect.signature(ormsgpack.packb)) == "(obj, /, default=None, option=None)"
    )
    inspect.signature(ormsgpack.packb).bind("str")
    inspect.signature(ormsgpack.packb).bind("str", default=None, option=1)


@pytest.mark.skipif(
    platform.python_implementation() == "GraalVM",
    reason="function signatures are missing on GraalPy",
)
def test_unpackb_signature() -> None:
    """
    unpackb() valid __text_signature__
    """
    assert (
        str(inspect.signature(ormsgpack.unpackb))
        == "(obj, /, *, ext_hook=None, option=None)"
    )
    inspect.signature(ormsgpack.unpackb).bind("[]")


def test_packb_module_str() -> None:
    """
    ormsgpack.packb.__module__ is a str
    """
    assert ormsgpack.packb.__module__ == "ormsgpack.ormsgpack"


def test_unpackb_module_str() -> None:
    """
    ormsgpack.unpackb.__module__ is a str
    """
    assert ormsgpack.unpackb.__module__ == "ormsgpack.ormsgpack"


def test_bytes_buffer() -> None:
    """
    packb() trigger buffer growing where length is greater than growth
    """
    a = "a" * 900
    b = "b" * 4096
    c = "c" * 4096 * 4096
    assert ormsgpack.packb([a, b, c]) == msgpack.packb([a, b, c])


@pytest.fixture
def function_flags() -> Callable[[object], int]:
    get_flags = ctypes.pythonapi["PyCFunction_GetFlags"]
    get_flags.argtypes = [ctypes.py_object]
    get_flags.restype = ctypes.c_int
    return cast(Callable[[object], int], get_flags)


@pytest.mark.skipif(
    not hasattr(ctypes, "pythonapi"),
    reason="ctypes.pythonapi not available",
)
def test_function_flags(function_flags: Callable[[object], int]) -> None:
    """
    Make sure we use fastcall
    """
    FASTCALL = 0x0080
    KEYWORDS = 0x0002
    packb_flags = function_flags(ormsgpack.packb)
    unpackb_flags = function_flags(ormsgpack.unpackb)
    flags = FASTCALL | KEYWORDS
    assert packb_flags & flags == flags
    assert unpackb_flags & flags == flags
