# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import msgpack
import pytest

import ormsgpack

from .params import STR_PARAMS, DictType, StrSubclass


@pytest.mark.parametrize("value", STR_PARAMS)
def test_str(value: str) -> None:
    packed = ormsgpack.packb(value)
    assert packed == msgpack.packb(value)
    assert ormsgpack.unpackb(packed) == value


@pytest.mark.parametrize("value", STR_PARAMS)
def test_str_dict_key(dict_type: DictType, value: str) -> None:
    obj = dict_type({value: True})
    packed = ormsgpack.packb(obj)
    assert packed == msgpack.packb(obj)
    assert ormsgpack.unpackb(packed) == obj


@pytest.mark.parametrize("str_type", (str, StrSubclass))
@pytest.mark.parametrize(
    "value",
    (
        pytest.param("\u00b5\u00b7", id="255"),
        pytest.param("\u03b1\u03c9", id="65535"),
        pytest.param("\U0001f680", id="1114111"),
    ),
)
def test_str_max_code_point(str_type: type[str], value: str) -> None:
    packed = ormsgpack.packb(str_type(value))
    assert packed == msgpack.packb(value)
    assert ormsgpack.unpackb(packed) == value


@pytest.mark.parametrize("str_type", (str, StrSubclass))
def test_str_surrogates(str_type: type[str]) -> None:
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(str_type("\ud800"))
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(str_type("\udc00"))
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(str_type("\ud83d\ude80"))

    packed = ormsgpack.packb(
        str_type("\ud800"), option=ormsgpack.OPT_REPLACE_SURROGATES
    )
    assert ormsgpack.unpackb(packed) == "?"


def test_str_subclass() -> None:
    value = "a"
    packed = ormsgpack.packb(StrSubclass(value))
    assert packed == msgpack.packb(value)
    assert ormsgpack.unpackb(packed) == value


def test_str_subclass_passthrough() -> None:
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(StrSubclass("a"), option=ormsgpack.OPT_PASSTHROUGH_SUBCLASS)
