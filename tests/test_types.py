# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import datetime
import enum
import uuid
from collections.abc import Callable
from dataclasses import dataclass, make_dataclass

import msgpack
import pytest
from pydantic import BaseModel, ConfigDict, create_model

import ormsgpack

from .params import (
    DICT_SUBCLASS_TYPE_PARAMS,
    DICT_TYPE_PARAMS,
    DictType,
    IntSubclass,
    ListSubclass,
    StrSubclass,
)


@dataclass(frozen=True)
class Dataclass:
    a: str


class Enum(enum.Enum):
    A = "a"


class Model(BaseModel):
    model_config = ConfigDict(frozen=True)
    a: str


def default(obj: object) -> object:
    if isinstance(obj, set):
        return str(obj)
    raise TypeError


@dataclass(frozen=True)
class TypeCase:
    value: object
    converted_value: object
    option: int = 0
    passthrough_option: int = 0


TYPE_PARAMS = (
    pytest.param(
        TypeCase(
            None,
            None,
        ),
        id="None",
    ),
    pytest.param(
        TypeCase(
            True,
            True,
        ),
        id="bool",
    ),
    pytest.param(
        TypeCase(
            1.1,
            1.1,
        ),
        id="float",
    ),
    pytest.param(
        TypeCase(
            1,
            1,
        ),
        id="int",
    ),
    pytest.param(
        TypeCase(
            IntSubclass(1),
            1,
            passthrough_option=ormsgpack.OPT_PASSTHROUGH_SUBCLASS,
        ),
        id="int subclass",
    ),
    pytest.param(
        TypeCase(
            b"a",
            b"a",
        ),
        id="bytes",
    ),
    pytest.param(
        TypeCase(
            memoryview(b"a"),
            b"a",
        ),
        id="memoryview",
    ),
    pytest.param(
        TypeCase(
            bytearray(b"a"),
            b"a",
        ),
        id="bytearray",
    ),
    pytest.param(
        TypeCase(
            "a",
            "a",
        ),
        id="str",
    ),
    pytest.param(
        TypeCase(
            StrSubclass("a"),
            "a",
            passthrough_option=ormsgpack.OPT_PASSTHROUGH_SUBCLASS,
        ),
        id="str subclass",
    ),
    *(
        pytest.param(
            TypeCase(
                dict_type({"a": "b"}),
                {"a": "b"},
            ),
            id=dict_type.__name__,
        )
        for dict_type in DICT_TYPE_PARAMS
    ),
    pytest.param(
        TypeCase(
            [1, 2],
            [1, 2],
        ),
        id="list",
    ),
    pytest.param(
        TypeCase(
            (1, 2),
            [1, 2],
            passthrough_option=ormsgpack.OPT_PASSTHROUGH_TUPLE,
        ),
        id="tuple",
    ),
    pytest.param(
        TypeCase(
            Dataclass("a"),
            {"a": "a"},
            passthrough_option=ormsgpack.OPT_PASSTHROUGH_DATACLASS,
        ),
        id="dataclass",
    ),
    pytest.param(
        TypeCase(
            datetime.datetime(2000, 1, 1, 2, 3, 4, 123),
            "2000-01-01T02:03:04.000123",
            passthrough_option=ormsgpack.OPT_PASSTHROUGH_DATETIME,
        ),
        id="datetime",
    ),
    pytest.param(
        TypeCase(
            datetime.datetime(2000, 1, 1, 2, 3, 4, 123),
            "2000-01-01T02:03:04",
            option=ormsgpack.OPT_OMIT_MICROSECONDS,
        ),
        id="datetime options",
    ),
    pytest.param(
        TypeCase(
            datetime.date(2000, 1, 1),
            "2000-01-01",
            passthrough_option=ormsgpack.OPT_PASSTHROUGH_DATETIME,
        ),
        id="date",
    ),
    pytest.param(
        TypeCase(
            datetime.time(2, 3, 4, 123),
            "02:03:04.000123",
            passthrough_option=ormsgpack.OPT_PASSTHROUGH_DATETIME,
        ),
        id="time",
    ),
    pytest.param(
        TypeCase(
            Enum.A,
            "a",
            passthrough_option=ormsgpack.OPT_PASSTHROUGH_ENUM,
        ),
        id="enum",
    ),
    pytest.param(
        TypeCase(
            Model(a="a"),
            {"a": "a"},
            option=ormsgpack.OPT_SERIALIZE_PYDANTIC,
        ),
        id="pydantic",
    ),
    pytest.param(
        TypeCase(
            uuid.UUID("00000000-0000-0000-0000-000000000000"),
            "00000000-0000-0000-0000-000000000000",
            passthrough_option=ormsgpack.OPT_PASSTHROUGH_UUID,
        ),
        id="uuid",
    ),
    pytest.param(
        TypeCase(
            ormsgpack.Fragment(ormsgpack.packb(None)),
            None,
        ),
        id="fragment",
    ),
    pytest.param(
        TypeCase(
            {1, 2},
            "{1, 2}",
        ),
        id="unknown",
    ),
)


@pytest.mark.parametrize("case", TYPE_PARAMS)
def test_dataclass(case: TypeCase) -> None:
    dataclass_type = make_dataclass("TestDataclass", [("a", type(case.value))])
    obj = dataclass_type(case.value)
    converted_obj = {"a": case.converted_value}

    packed = ormsgpack.packb(obj, default=default, option=case.option)
    assert packed == msgpack.packb(converted_obj)
    assert ormsgpack.unpackb(packed) == converted_obj


@pytest.mark.parametrize("case", TYPE_PARAMS)
def test_dict(dict_type: DictType, case: TypeCase) -> None:
    obj = dict_type({"a": case.value})
    converted_obj = {"a": case.converted_value}

    packed = ormsgpack.packb(obj, default=default, option=case.option)
    assert packed == msgpack.packb(converted_obj)
    assert ormsgpack.unpackb(packed) == converted_obj


@pytest.mark.parametrize("case", TYPE_PARAMS)
def test_enum(case: TypeCase) -> None:
    class TestEnum(enum.Enum):
        A = case.value

    obj = TestEnum.A
    converted_obj = case.converted_value

    packed = ormsgpack.packb(obj, default=default, option=case.option)
    assert packed == msgpack.packb(converted_obj)
    assert ormsgpack.unpackb(packed) == converted_obj


@pytest.mark.parametrize("case", TYPE_PARAMS)
def test_list(case: TypeCase) -> None:
    obj = [case.value]
    converted_obj = [case.converted_value]

    packed = ormsgpack.packb(obj, default=default, option=case.option)
    assert packed == msgpack.packb(converted_obj)
    assert ormsgpack.unpackb(packed) == converted_obj


@pytest.mark.parametrize("case", TYPE_PARAMS)
def test_tuple(case: TypeCase) -> None:
    obj = (case.value,)
    converted_obj = [case.converted_value]

    packed = ormsgpack.packb(obj, default=default, option=case.option)
    assert packed == msgpack.packb(converted_obj)
    assert ormsgpack.unpackb(packed) == converted_obj


@pytest.mark.parametrize(
    "case",
    [
        param
        for param in TYPE_PARAMS
        if param.id
        not in {
            "str subclass",
            "memoryview",
            "bytearray",
            "unknown",
        }
    ],
)
def test_pydantic(case: TypeCase) -> None:
    model_type = create_model(
        "TestModel",
        a=(type(case.value), ...),
        __config__=ConfigDict(arbitrary_types_allowed=True),
    )
    obj = model_type.model_validate({"a": case.value})
    converted_obj = {"a": case.converted_value}

    packed = ormsgpack.packb(
        obj,
        default=default,
        option=case.option | ormsgpack.OPT_SERIALIZE_PYDANTIC,
    )
    assert packed == msgpack.packb(converted_obj)
    assert ormsgpack.unpackb(packed) == converted_obj


@pytest.mark.parametrize(
    "case",
    [param for param in TYPE_PARAMS if param.id != "unknown"],
)
def test_default(case: TypeCase) -> None:
    packed = ormsgpack.packb(object(), default=lambda _: case.value, option=case.option)
    assert packed == msgpack.packb(case.converted_value)


@pytest.mark.parametrize(
    "case",
    [
        param
        for param in TYPE_PARAMS
        if param.id
        in {
            "int subclass",
            "memoryview",
            "str subclass",
            "tuple",
            "datetime",
            "date",
            "time",
            "enum",
            "uuid",
        }
    ],
)
def test_dict_key(dict_type: DictType, case: TypeCase) -> None:
    obj = dict_type({case.value: True})
    key = case.value if isinstance(case.value, tuple) else case.converted_value
    converted_obj = {key: True}

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(obj)
    option = case.option | ormsgpack.OPT_NON_STR_KEYS
    packed = ormsgpack.packb(obj, option=option)
    assert packed == msgpack.packb(converted_obj)
    assert ormsgpack.packb(obj, option=option | case.passthrough_option) == packed


@pytest.mark.parametrize(
    "case",
    [
        *(param for param in TYPE_PARAMS if param.id in {"dataclass", "pydantic"}),
        pytest.param(
            TypeCase(
                18446744073709551616,
                None,
                passthrough_option=ormsgpack.OPT_PASSTHROUGH_BIG_INT,
            ),
            id="big int",
        ),
    ],
)
def test_invalid_dict_key(dict_type: DictType, case: TypeCase) -> None:
    option = case.option | case.passthrough_option | ormsgpack.OPT_NON_STR_KEYS

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(
            dict_type({case.value: True}),
            default=lambda _: None,
            option=option,
        )

    class TestEnum(enum.Enum):
        A = case.value

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(
            dict_type({TestEnum.A: True}),
            default=lambda _: None,
            option=option,
        )

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(
            dict_type({(case.value,): True}),
            default=lambda _: None,
            option=option,
        )


def test_object() -> None:
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(object())


@pytest.mark.parametrize(
    "make_object",
    (
        *(
            pytest.param(lambda v, cls=cls: cls({"a": v}), id=cls.__name__)
            for cls in (*DICT_TYPE_PARAMS, *DICT_SUBCLASS_TYPE_PARAMS)
        ),
        *(
            pytest.param(lambda v, cls=cls: cls([v]), id=cls.__name__)
            for cls in (list, ListSubclass, tuple)
        ),
        pytest.param(
            make_dataclass("Dataclass", [("a", list[object])]),
            id="dataclass",
        ),
    ),
)
def test_circular(make_object: Callable[[list[object]], object]) -> None:
    value: list[object] = []
    obj = make_object(value)
    value.append(obj)
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(obj)
