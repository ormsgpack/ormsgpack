# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from collections.abc import Callable, Sequence
from typing import Literal

import msgpack
import pytest

import ormsgpack

numpy = pytest.importorskip("numpy")

DatetimeUnit = Literal["Y", "M", "W", "D", "h", "m", "s", "ms", "us", "ns"]


@pytest.mark.parametrize(
    "input_type",
    (
        pytest.param(list, id="scalar"),
        pytest.param(numpy.array, id="array"),
    ),
)
@pytest.mark.parametrize(
    "dtype",
    (
        numpy.int8,
        numpy.int16,
        numpy.int32,
        numpy.int64,
        numpy.intp,
        numpy.uint8,
        numpy.uint16,
        numpy.uint32,
        numpy.uint64,
        numpy.uintp,
    ),
)
def test_numpy_integer(
    input_type: Callable[[Sequence[object]], object],
    dtype: type[numpy.integer],
) -> None:
    info = numpy.iinfo(dtype)
    data = [dtype(info.min), dtype(info.max)]
    assert ormsgpack.packb(
        input_type(data),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb([info.min, info.max])


@pytest.mark.parametrize(
    "input_type",
    (
        pytest.param(list, id="scalar"),
        pytest.param(numpy.array, id="array"),
    ),
)
@pytest.mark.parametrize(
    "dtype",
    (
        numpy.float16,
        numpy.float32,
        numpy.float64,
    ),
)
def test_numpy_float(
    input_type: Callable[[Sequence[object]], object],
    dtype: type[numpy.floating],
) -> None:
    info = numpy.finfo(dtype)
    data = [info.min, dtype(1.0), info.max]
    assert ormsgpack.packb(
        input_type(data),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [float(value) for value in data],
        use_single_float=dtype is not numpy.float64,
    )


@pytest.mark.parametrize(
    "input_type",
    (
        pytest.param(list, id="scalar"),
        pytest.param(numpy.array, id="array"),
    ),
)
def test_numpy_bool(input_type: Callable[[Sequence[object]], object]) -> None:
    data = [numpy.bool_(True), numpy.bool_(False)]
    assert ormsgpack.packb(
        input_type(data),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb([True, False])


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_array_d1_datetime64_years(multiplier: int) -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2020"),
                numpy.datetime64("2022"),
            ],
            dtype=f"M8[{multiplier}Y]",
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2020-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_array_d1_datetime64_months(multiplier: int) -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("1969-11"),
                numpy.datetime64("2021-01"),
                numpy.datetime64("2022-01"),
            ],
            dtype=f"M8[{multiplier}M]",
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "1969-11-01T00:00:00",
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_array_d1_datetime64_days(multiplier: int) -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2021-01-01"),
                numpy.datetime64("2022-01-02"),
            ],
            dtype=f"M8[{multiplier}D]",
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2022-01-02T00:00:00",
        ],
    )


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_array_d1_datetime64_hours(multiplier: int) -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2021-01-01T00"),
                numpy.datetime64("2022-01-01T00"),
            ],
            dtype=f"M8[{multiplier}h]",
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_array_d1_datetime64_minutes(multiplier: int) -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2021-01-01T00:00"),
                numpy.datetime64("2022-01-01T00:00"),
            ],
            dtype=f"M8[{multiplier}m]",
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_array_d1_datetime64_seconds(multiplier: int) -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2021-01-01T00:00:00"),
                numpy.datetime64("2022-01-01T00:00:00"),
            ],
            dtype=f"M8[{multiplier}s]",
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_array_d1_datetime64_milliseconds(multiplier: int) -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("1969-12-31T23:59:59.998"),
                numpy.datetime64("2021-01-01T00:00:00"),
                numpy.datetime64("2022-01-01T00:00:00.122"),
            ],
            dtype=f"M8[{multiplier}ms]",
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "1969-12-31T23:59:59.998000",
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00.122000",
        ],
    )


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_array_d1_datetime64_microseconds(multiplier: int) -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("1969-12-31T23:59:59.999998"),
                numpy.datetime64("2021-01-01T00:00:00"),
                numpy.datetime64("2022-01-01T00:00:00.123456"),
            ],
            dtype=f"M8[{multiplier}us]",
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "1969-12-31T23:59:59.999998",
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00.123456",
        ],
    )


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_array_d1_datetime64_nanoseconds(multiplier: int) -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("1969-12-31T23:59:59.999999998"),
                numpy.datetime64("2021-01-01T00:00:00"),
                numpy.datetime64("2022-01-01T00:00:00.123456788"),
            ],
            dtype=f"M8[{multiplier}ns]",
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "1969-12-31T23:59:59.999999",
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00.123456",
        ],
    )


@pytest.mark.parametrize(
    "input_type",
    (
        pytest.param(list, id="scalar"),
        pytest.param(numpy.array, id="array"),
    ),
)
@pytest.mark.parametrize("multiplier", (2, 4))
def test_numpy_datetime64_i128_nanoseconds(
    input_type: Callable[[Sequence[object]], object],
    multiplier: int,
) -> None:
    data = [
        numpy.datetime64(2**63 // multiplier, ("ns", multiplier)),
        numpy.datetime64(-(2**63) // multiplier, ("ns", multiplier)),
    ]
    assert ormsgpack.packb(
        input_type(data),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2262-04-11T23:47:16.854775",
            "1677-09-21T00:12:43.145224",
        ]
    )


@pytest.mark.parametrize(
    "array",
    (
        pytest.param(
            numpy.array([1], numpy.dtype(numpy.int32).newbyteorder("S")),
            id="byte-order",
        ),
        pytest.param(numpy.array(["a"], numpy.str_), id="dtype"),
        pytest.param(numpy.array([[1, 2], [3, 4]], order="F"), id="order"),
        pytest.param(numpy.array(0), id="shape"),
    ),
)
def test_numpy_array_unsupported_format(
    array: numpy.ndarray[tuple[int, ...], numpy.dtype[numpy.generic]],
) -> None:
    with pytest.raises(ormsgpack.MsgpackEncodeError, match="unsupported format"):
        ormsgpack.packb(array, option=ormsgpack.OPT_SERIALIZE_NUMPY)
    assert ormsgpack.packb(
        array, default=lambda x: x.tolist(), option=ormsgpack.OPT_SERIALIZE_NUMPY
    ) == ormsgpack.packb(array.tolist())


@pytest.mark.parametrize(
    "dtype",
    (
        numpy.int8,
        numpy.int16,
        numpy.int32,
        numpy.int64,
    ),
)
@pytest.mark.parametrize(
    "shape",
    (
        pytest.param((2,), id="2"),
        pytest.param((2, 3), id="2x3"),
        pytest.param((2, 3, 4), id="2x3x4"),
        pytest.param((2, 3, 4, 5), id="2x3x4x5"),
        pytest.param((1, 2, 3), id="1x2x3"),
        pytest.param((0, 2, 3), id="0x2x3"),
        pytest.param((2, 1, 3), id="2x1x3"),
        pytest.param((2, 0, 3), id="2x0x3"),
        pytest.param((2, 3, 1), id="2x3x1"),
        pytest.param((2, 3, 0), id="2x3x0"),
        pytest.param((1,) * 64, id="64d"),
    ),
)
def test_numpy_array_dimensions(
    dtype: type[numpy.integer],
    shape: tuple[int, ...],
) -> None:
    array = numpy.empty(shape, dtype=dtype)
    array.reshape(-1, copy=False)[:] = numpy.arange(1, array.size + 1, dtype=dtype)
    value = array.tolist()
    packed = ormsgpack.packb(array, option=ormsgpack.OPT_SERIALIZE_NUMPY)
    assert packed == msgpack.packb(value)
    assert ormsgpack.unpackb(packed) == value


@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_datetime64(multiplier: int) -> None:
    data = [
        numpy.datetime64("2020", ("Y", multiplier)),
        numpy.datetime64("2021-01", ("M", multiplier)),
        numpy.datetime64("2021-01-07", ("W", multiplier)),
        numpy.datetime64("2021-01-01", ("D", multiplier)),
        numpy.datetime64("2021-01-01T00", ("h", multiplier)),
        numpy.datetime64("2021-01-01T00:00", ("m", multiplier)),
        numpy.datetime64("2021-01-01T00:00:00", ("s", multiplier)),
        numpy.datetime64("2021-01-01T00:00:00.122", ("ms", multiplier)),
        numpy.datetime64("2021-01-01T00:00:00.123456", ("us", multiplier)),
        numpy.datetime64("2021-01-01T00:00:00.123456788", ("ns", multiplier)),
    ]
    assert ormsgpack.packb(
        data,
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2020-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-07T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00.122000",
            "2021-01-01T00:00:00.123456",
            "2021-01-01T00:00:00.123456",
        ],
    )


def test_numpy_datetime64_naive_utc() -> None:
    data = [
        numpy.datetime64("2021"),
        numpy.datetime64("2021-01"),
        numpy.datetime64("2021-01-01"),
        numpy.datetime64("2021-01-01T00"),
        numpy.datetime64("2021-01-01T00:00"),
        numpy.datetime64("2021-01-01T00:00:00"),
        numpy.datetime64("2021-01-01T00:00:00.123"),
        numpy.datetime64("2021-01-01T00:00:00.123456"),
        numpy.datetime64("2021-01-01T00:00:00.123456789"),
    ]
    assert ormsgpack.packb(
        data,
        option=ormsgpack.OPT_SERIALIZE_NUMPY | ormsgpack.OPT_NAIVE_UTC,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00+00:00",
            "2021-01-01T00:00:00+00:00",
            "2021-01-01T00:00:00+00:00",
            "2021-01-01T00:00:00+00:00",
            "2021-01-01T00:00:00+00:00",
            "2021-01-01T00:00:00+00:00",
            "2021-01-01T00:00:00.123000+00:00",
            "2021-01-01T00:00:00.123456+00:00",
            "2021-01-01T00:00:00.123456+00:00",
        ],
    )


def test_numpy_datetime64_utc_z() -> None:
    data = [
        numpy.datetime64("2021"),
        numpy.datetime64("2021-01"),
        numpy.datetime64("2021-01-01"),
        numpy.datetime64("2021-01-01T00"),
        numpy.datetime64("2021-01-01T00:00"),
        numpy.datetime64("2021-01-01T00:00:00"),
        numpy.datetime64("2021-01-01T00:00:00.123"),
        numpy.datetime64("2021-01-01T00:00:00.123456"),
        numpy.datetime64("2021-01-01T00:00:00.123456789"),
    ]
    assert ormsgpack.packb(
        data,
        option=ormsgpack.OPT_SERIALIZE_NUMPY
        | ormsgpack.OPT_NAIVE_UTC
        | ormsgpack.OPT_UTC_Z,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00Z",
            "2021-01-01T00:00:00Z",
            "2021-01-01T00:00:00Z",
            "2021-01-01T00:00:00Z",
            "2021-01-01T00:00:00Z",
            "2021-01-01T00:00:00Z",
            "2021-01-01T00:00:00.123000Z",
            "2021-01-01T00:00:00.123456Z",
            "2021-01-01T00:00:00.123456Z",
        ],
    )


def test_numpy_datetime64_omit_microseconds() -> None:
    data = [
        numpy.datetime64("2021"),
        numpy.datetime64("2021-01"),
        numpy.datetime64("2021-01-01"),
        numpy.datetime64("2021-01-01T00"),
        numpy.datetime64("2021-01-01T00:00"),
        numpy.datetime64("2021-01-01T00:00:00"),
        numpy.datetime64("2021-01-01T00:00:00.123"),
        numpy.datetime64("2021-01-01T00:00:00.123456"),
        numpy.datetime64("2021-01-01T00:00:00.123456789"),
    ]
    assert ormsgpack.packb(
        data,
        option=ormsgpack.OPT_SERIALIZE_NUMPY | ormsgpack.OPT_OMIT_MICROSECONDS,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
        ],
    )


@pytest.mark.filterwarnings(
    "ignore:The 'generic' unit for NumPy timedelta is deprecated:DeprecationWarning"
)
@pytest.mark.parametrize(
    "date",
    (
        "1970-01-01T00:00:00.000000000001",
        "1970-01-01T00:00:00.000000000000001",
        "1970-01-01T00:00:00.000000000000000001",
        "NaT",
    ),
)
def test_numpy_datetime64_unsupported_unit(date: str) -> None:
    value = numpy.datetime64(date)
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(
            value,
            option=ormsgpack.OPT_SERIALIZE_NUMPY,
        )

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(
            numpy.array([value]),
            option=ormsgpack.OPT_SERIALIZE_NUMPY,
        )


@pytest.mark.parametrize("unit", ("Y", "M", "W", "D", "h", "m", "s", "ms", "us"))
@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_datetime64_unrepresentable(unit: DatetimeUnit, multiplier: int) -> None:
    value = numpy.datetime64(numpy.iinfo(numpy.int64).max, (unit, multiplier))

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(value, option=ormsgpack.OPT_SERIALIZE_NUMPY)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(numpy.array([value]), option=ormsgpack.OPT_SERIALIZE_NUMPY)


@pytest.mark.parametrize("unit", ("Y", "M", "W", "D", "h", "m", "s", "ms", "us", "ns"))
@pytest.mark.parametrize("multiplier", (1, 2))
def test_numpy_datetime64_nat(unit: DatetimeUnit, multiplier: int) -> None:
    value = numpy.datetime64("NaT", (unit, multiplier))

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(value, option=ormsgpack.OPT_SERIALIZE_NUMPY)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(numpy.array([value]), option=ormsgpack.OPT_SERIALIZE_NUMPY)


@pytest.mark.parametrize(
    "value",
    (
        numpy.datetime64("-1"),
        numpy.datetime64("10000"),
        numpy.datetime64(numpy.iinfo(numpy.int64).max, ("ns", 100)),
    ),
)
def test_numpy_datetime64_year_out_of_range(value: numpy.datetime64) -> None:
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(value, option=ormsgpack.OPT_SERIALIZE_NUMPY)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(numpy.array([value]), option=ormsgpack.OPT_SERIALIZE_NUMPY)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(numpy.array([[value]]), option=ormsgpack.OPT_SERIALIZE_NUMPY)


def test_numpy_datetime64_negative_multiplier() -> None:
    value = numpy.int64(1).view(numpy.dtype("M8[2147483647s/2]"))
    assert numpy.datetime_data(value.dtype)[1] < 0

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(value, option=ormsgpack.OPT_SERIALIZE_NUMPY)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(numpy.array([value]), option=ormsgpack.OPT_SERIALIZE_NUMPY)
