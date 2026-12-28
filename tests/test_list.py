# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import msgpack
import pytest

import ormsgpack

from .params import ARRAY_PARAMS, ListSubclass


@pytest.mark.parametrize("value", ARRAY_PARAMS)
def test_list(value: list[int]) -> None:
    packed = ormsgpack.packb(value)
    assert packed == msgpack.packb(value)
    assert ormsgpack.unpackb(packed) == value

    obj = {tuple(value): True}
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(obj)
    packed = ormsgpack.packb(obj, option=ormsgpack.OPT_NON_STR_KEYS)
    assert packed == msgpack.packb(obj)
    with pytest.raises(ormsgpack.MsgpackDecodeError):
        ormsgpack.unpackb(packed)
    assert ormsgpack.unpackb(packed, option=ormsgpack.OPT_NON_STR_KEYS) == obj


def test_list_subclass() -> None:
    value = [0]
    packed = ormsgpack.packb(ListSubclass(value))
    assert packed == msgpack.packb(value)
    assert ormsgpack.unpackb(packed) == value


def test_list_subclass_passthrough() -> None:
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(ListSubclass([0]), option=ormsgpack.OPT_PASSTHROUGH_SUBCLASS)
