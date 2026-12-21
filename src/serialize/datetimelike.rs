// SPDX-License-Identifier: (Apache-2.0 OR MIT)

use crate::opt::*;
use serde::ser::{Serialize, Serializer};

fn write_integer<const WIDTH: usize>(
    writer: &mut impl std::io::Write,
    value: u32,
) -> Result<(), std::io::Error> {
    let mut buffer = itoa::Buffer::new();
    let digits = buffer.format(value).as_bytes();
    let padding_len = WIDTH
        .checked_sub(digits.len())
        .ok_or(std::io::ErrorKind::InvalidInput)?;
    if padding_len != 0 {
        writer.write_all(&[b'0'; WIDTH][..padding_len])?;
    }
    writer.write_all(digits)
}

pub trait DateLike {
    fn year(&self) -> i32;
    fn month(&self) -> u8;
    fn day(&self) -> u8;

    fn write_rfc3339<W>(&self, writer: &mut W) -> Result<(), std::io::Error>
    where
        W: std::io::Write,
    {
        let year = u32::try_from(self.year()).map_err(|_| std::io::ErrorKind::InvalidInput)?;
        write_integer::<4>(writer, year)?;
        writer.write_all(b"-")?;
        write_integer::<2>(writer, self.month().into())?;
        writer.write_all(b"-")?;
        write_integer::<2>(writer, self.day().into())?;
        Ok(())
    }
}

pub trait TimeLike {
    fn hour(&self) -> u8;
    fn minute(&self) -> u8;
    fn second(&self) -> u8;
    fn microsecond(&self) -> u32;

    fn write_rfc3339<W>(&self, writer: &mut W, opts: Opt) -> Result<(), std::io::Error>
    where
        W: std::io::Write,
    {
        write_integer::<2>(writer, self.hour().into())?;
        writer.write_all(b":")?;
        write_integer::<2>(writer, self.minute().into())?;
        writer.write_all(b":")?;
        write_integer::<2>(writer, self.second().into())?;
        if opts & OMIT_MICROSECONDS == 0 {
            let microsecond = self.microsecond();
            if microsecond != 0 {
                writer.write_all(b".")?;
                write_integer::<6>(writer, microsecond)?;
            }
        }
        Ok(())
    }
}

pub trait DateTimeLike: DateLike + TimeLike {
    fn offset(&self) -> Option<i32>;

    fn write_rfc3339<W>(&self, writer: &mut W, opts: Opt) -> Result<(), std::io::Error>
    where
        W: std::io::Write,
    {
        DateLike::write_rfc3339(self, writer)?;
        writer.write_all(b"T")?;
        TimeLike::write_rfc3339(self, writer, opts)?;
        if self.offset().is_some() || opts & NAIVE_UTC != 0 {
            let offset = self.offset().unwrap_or_default();
            if offset == 0 {
                if opts & UTC_Z != 0 {
                    writer.write_all(b"Z")?;
                } else {
                    writer.write_all(b"+00:00")?;
                }
            } else {
                if offset < 0 {
                    writer.write_all(b"-")?;
                } else {
                    writer.write_all(b"+")?;
                }
                // https://tools.ietf.org/html/rfc3339#section-5.8
                let total_minutes = ((offset.unsigned_abs() + 30) / 60).min(23 * 60 + 59);
                let (offset_hour, offset_minute) = (total_minutes / 60, total_minutes % 60);
                write_integer::<2>(writer, offset_hour)?;
                writer.write_all(b":")?;
                write_integer::<2>(writer, offset_minute)?;
            }
        }
        Ok(())
    }
}

pub struct NaiveDateTime {
    pub dt: time::UtcDateTime,
    pub opts: Opt,
}

impl DateLike for NaiveDateTime {
    fn year(&self) -> i32 {
        self.dt.year()
    }

    fn month(&self) -> u8 {
        self.dt.month().into()
    }

    fn day(&self) -> u8 {
        self.dt.day()
    }
}

impl TimeLike for NaiveDateTime {
    fn hour(&self) -> u8 {
        self.dt.hour()
    }

    fn minute(&self) -> u8 {
        self.dt.minute()
    }

    fn second(&self) -> u8 {
        self.dt.second()
    }

    fn microsecond(&self) -> u32 {
        self.dt.microsecond()
    }
}

impl DateTimeLike for NaiveDateTime {
    fn offset(&self) -> Option<i32> {
        None
    }
}

impl Serialize for NaiveDateTime {
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: Serializer,
    {
        let mut cursor = std::io::Cursor::new([0u8; 32]);
        DateTimeLike::write_rfc3339(self, &mut cursor, self.opts)
            .map_err(serde::ser::Error::custom)?;
        let len = cursor.position() as usize;
        let value = unsafe { std::str::from_utf8_unchecked(&cursor.get_ref()[0..len]) };
        serializer.serialize_str(value)
    }
}
