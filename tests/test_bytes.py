# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import msgpack
import pytest

import ormsgpack

from .params import BIN_PARAMS, DictType


@pytest.mark.parametrize("input_type", (bytes, bytearray, memoryview))
@pytest.mark.parametrize("value", BIN_PARAMS)
def test_bytes(input_type: type[bytes | bytearray | memoryview], value: bytes) -> None:
    packed = ormsgpack.packb(input_type(value))
    assert packed == msgpack.packb(value)
    assert ormsgpack.unpackb(packed) == value


@pytest.mark.parametrize("value", BIN_PARAMS)
def test_bytes_dict_key(dict_type: DictType, value: bytes) -> None:
    obj = dict_type({value: True})
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(obj)
    packed = ormsgpack.packb(obj, option=ormsgpack.OPT_NON_STR_KEYS)
    assert packed == msgpack.packb(obj)
    with pytest.raises(ormsgpack.MsgpackDecodeError):
        ormsgpack.unpackb(packed)
    assert ormsgpack.unpackb(packed, option=ormsgpack.OPT_NON_STR_KEYS) == obj
