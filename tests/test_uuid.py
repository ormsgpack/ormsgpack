# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import uuid

import pytest

import ormsgpack


@pytest.mark.parametrize(
    "value",
    (
        pytest.param("00000000-0000-0000-0000-000000000000", id="nil"),
        pytest.param("00010203-0405-0607-0809-0a0b0c0d0e0f", id="leading zeroes"),
        pytest.param("ffffffff-ffff-ffff-ffff-ffffffffffff", id="max"),
    ),
)
def test_uuid(value: str) -> None:
    assert ormsgpack.unpackb(ormsgpack.packb(uuid.UUID(value))) == value


def test_uuid_subclass() -> None:
    """
    UUID subclasses are not serialized
    """

    class AUUID(uuid.UUID):
        pass

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(AUUID("{12345678-1234-5678-1234-567812345678}"))


def test_uuid_passthrough() -> None:
    obj = uuid.uuid4()
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(obj, option=ormsgpack.OPT_PASSTHROUGH_UUID)


def test_uuid_passthrough_default() -> None:
    obj = uuid.uuid4()
    assert ormsgpack.packb(
        obj, option=ormsgpack.OPT_PASSTHROUGH_UUID, default=str
    ) == ormsgpack.packb(str(obj))
