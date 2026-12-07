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


def test_numpy_array_d1_datetime64_years() -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2021"),
                numpy.datetime64("2022"),
            ],
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


def test_numpy_array_d1_datetime64_months() -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("1969-12"),
                numpy.datetime64("2021-01"),
                numpy.datetime64("2022-01"),
            ],
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "1969-12-01T00:00:00",
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


def test_numpy_array_d1_datetime64_days() -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2021-01-01"),
                numpy.datetime64("2022-01-01"),
            ],
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


def test_numpy_array_d1_datetime64_hours() -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2021-01-01T00"),
                numpy.datetime64("2022-01-01T00"),
            ],
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


def test_numpy_array_d1_datetime64_minutes() -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2021-01-01T00:00"),
                numpy.datetime64("2022-01-01T00:00"),
            ],
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


def test_numpy_array_d1_datetime64_seconds() -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("2021-01-01T00:00:00"),
                numpy.datetime64("2022-01-01T00:00:00"),
            ],
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00",
        ],
    )


def test_numpy_array_d1_datetime64_milliseconds() -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("1969-12-31T23:59:59.999"),
                numpy.datetime64("2021-01-01T00:00:00"),
                numpy.datetime64("2022-01-01T00:00:00.123"),
            ],
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "1969-12-31T23:59:59.999000",
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00.123000",
        ],
    )


def test_numpy_array_d1_datetime64_microseconds() -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("1969-12-31T23:59:59.999999"),
                numpy.datetime64("2021-01-01T00:00:00"),
                numpy.datetime64("2022-01-01T00:00:00.123456"),
            ],
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "1969-12-31T23:59:59.999999",
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00.123456",
        ],
    )


def test_numpy_array_d1_datetime64_nanoseconds() -> None:
    assert ormsgpack.packb(
        numpy.array(
            [
                numpy.datetime64("1969-12-31T23:59:59.999999999"),
                numpy.datetime64("2021-01-01T00:00:00"),
                numpy.datetime64("2022-01-01T00:00:00.123456789"),
            ],
        ),
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "1969-12-31T23:59:59.999999",
            "2021-01-01T00:00:00",
            "2022-01-01T00:00:00.123456",
        ],
    )


def test_numpy_array_fortran() -> None:
    array = numpy.array([[1, 2], [3, 4]], order="F")
    assert array.flags["F_CONTIGUOUS"] is True
    with pytest.raises(ormsgpack.MsgpackEncodeError, match="unsupported format"):
        ormsgpack.packb(array, option=ormsgpack.OPT_SERIALIZE_NUMPY)
    assert ormsgpack.packb(
        array, default=lambda x: x.tolist(), option=ormsgpack.OPT_SERIALIZE_NUMPY
    ) == ormsgpack.packb(array.tolist())


def test_numpy_array_unsupported_dtype() -> None:
    array = numpy.array([[1, 2], [3, 4]], numpy.csingle)
    with pytest.raises(ormsgpack.MsgpackEncodeError, match="unsupported format"):
        ormsgpack.packb(array, option=ormsgpack.OPT_SERIALIZE_NUMPY)


def test_numpy_array_dimension_zero() -> None:
    array = numpy.array(0)
    assert array.ndim == 0
    with pytest.raises(ormsgpack.MsgpackEncodeError, match="unsupported format"):
        ormsgpack.packb(array, option=ormsgpack.OPT_SERIALIZE_NUMPY)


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


def test_numpy_datetime64() -> None:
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
        option=ormsgpack.OPT_SERIALIZE_NUMPY,
    ) == msgpack.packb(
        [
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00",
            "2021-01-01T00:00:00.123000",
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
def test_numpy_datetime64_unsupported_unit() -> None:
    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(
            numpy.datetime64("2022-01-01T00:00:00.123456789123"),
            option=ormsgpack.OPT_SERIALIZE_NUMPY,
        )

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(
            numpy.datetime64("NaT"),
            option=ormsgpack.OPT_SERIALIZE_NUMPY,
        )


@pytest.mark.parametrize("unit", ("Y", "M", "W", "D", "h", "m", "s", "ms", "us"))
def test_numpy_datetime64_unrepresentable(unit: DatetimeUnit) -> None:
    value = numpy.datetime64(numpy.iinfo(numpy.int64).max, unit)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(value, option=ormsgpack.OPT_SERIALIZE_NUMPY)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(numpy.array([value]), option=ormsgpack.OPT_SERIALIZE_NUMPY)


@pytest.mark.parametrize("unit", ("Y", "M", "W", "D", "h", "m", "s", "ms", "us", "ns"))
def test_numpy_datetime64_nat(unit: DatetimeUnit) -> None:
    value = numpy.datetime64("NaT", unit)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(value, option=ormsgpack.OPT_SERIALIZE_NUMPY)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(numpy.array([value]), option=ormsgpack.OPT_SERIALIZE_NUMPY)


@pytest.mark.parametrize("year", ("-1", "10000"))
def test_numpy_datetime64_year_out_of_range(year: str) -> None:
    value = numpy.datetime64(year)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(value, option=ormsgpack.OPT_SERIALIZE_NUMPY)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(numpy.array([value]), option=ormsgpack.OPT_SERIALIZE_NUMPY)

    with pytest.raises(ormsgpack.MsgpackEncodeError):
        ormsgpack.packb(numpy.array([[value]]), option=ormsgpack.OPT_SERIALIZE_NUMPY)
