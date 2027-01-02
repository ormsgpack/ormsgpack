# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import msgpack
import pytest

import ormsgpack

from .params import MAP_PARAMS, DictType


@pytest.mark.parametrize("value", MAP_PARAMS)
def test_dict(dict_type: DictType, value: dict[object, object]) -> None:
    packed = ormsgpack.packb(dict_type(value))
    assert packed == msgpack.packb(value)
    assert ormsgpack.unpackb(packed) == value


def test_dict_large(dict_type: DictType) -> None:
    cache_size = 512
    obj = dict_type({str(i): i for i in range(cache_size + 1)})
    assert ormsgpack.unpackb(ormsgpack.packb(obj)) == obj


def test_dict_large_key(dict_type: DictType) -> None:
    max_cached_key_len = 64
    obj = dict_type({"k" * max_cached_key_len * 2: "value"})
    assert ormsgpack.unpackb(ormsgpack.packb(obj)) == obj


def test_dict_unicode_key(dict_type: DictType) -> None:
    obj = dict_type({"🚀": "value"})
    assert ormsgpack.unpackb(ormsgpack.packb(obj)) == obj


@pytest.mark.parametrize(
    "option", (0, ormsgpack.OPT_NON_STR_KEYS, ormsgpack.OPT_SORT_KEYS)
)
def test_dict_key_surrogates(dict_type: DictType, option: int) -> None:
    obj = dict_type({"b": 1, "a\ud800": 2})
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(obj, option=option)

    packed = ormsgpack.packb(obj, option=option | ormsgpack.OPT_REPLACE_SURROGATES)
    assert ormsgpack.unpackb(packed) == {"b": 1, "a?": 2}


def test_dict_sort_keys(dict_type: DictType) -> None:
    obj = dict_type({"b": 1, "c": 2, "a": 3})
    packed = ormsgpack.packb(obj, option=ormsgpack.OPT_SORT_KEYS)
    assert list(ormsgpack.unpackb(packed).items()) == sorted(obj.items())

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(
            obj,
            option=ormsgpack.OPT_NON_STR_KEYS | ormsgpack.OPT_SORT_KEYS,
        )


def test_dict_subclass(dict_subclass: DictType) -> None:
    value: dict[object, object] = {"0": 0}
    packed = ormsgpack.packb(dict_subclass(value))
    assert packed == msgpack.packb(value)
    assert ormsgpack.unpackb(packed) == value


def test_dict_subclass_passthrough(dict_subclass: DictType) -> None:
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(
            dict_subclass({"0": 0}), option=ormsgpack.OPT_PASSTHROUGH_SUBCLASS
        )
