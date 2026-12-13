// SPDX-License-Identifier: (Apache-2.0 OR MIT)

use crate::ffi::*;
use crate::opt::*;

use pyo3::prelude::*;
use pyo3::types::PyString;
use serde::ser::{Serialize, Serializer};

pub struct Str<'a, 'py> {
    obj: Borrowed<'a, 'py, PyString>,
    opts: Opt,
}

impl<'a, 'py> Str<'a, 'py> {
    #[inline]
    pub fn try_new_exact(obj: BorrowedWithType<'a, 'py>, opts: Opt) -> Option<Self> {
        Some(Self {
            obj: obj.cast_exact::<PyString>()?,
            opts: opts,
        })
    }

    #[inline]
    pub fn try_new(obj: BorrowedWithType<'a, 'py>, opts: Opt) -> Option<Self> {
        Some(Self {
            obj: obj.cast::<PyString>()?,
            opts: opts,
        })
    }

    #[cold]
    fn serialize_lossy<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: Serializer,
    {
        let encoded =
            unicode_encode(self.obj).map_err(|_| serde::ser::Error::custom("invalid string"))?;
        let value = unsafe { std::str::from_utf8_unchecked(encoded.as_bytes()) };
        serializer.serialize_str(value)
    }
}

impl Serialize for Str<'_, '_> {
    #[inline]
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: Serializer,
    {
        match unicode_to_str(self.obj) {
            Ok(val) => serializer.serialize_str(val),
            Err(_) if self.opts & REPLACE_SURROGATES != 0 => self.serialize_lossy(serializer),
            Err(err) => Err(serde::ser::Error::custom(err)),
        }
    }
}
