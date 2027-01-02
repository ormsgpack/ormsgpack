// SPDX-License-Identifier: (Apache-2.0 OR MIT)

use crate::ffi::*;
use crate::opt::*;
use crate::util::unlikely;

use pyo3::prelude::*;
use pyo3::types::{PyBytes, PyString};
use serde::ser::{Serialize, Serializer};
use std::borrow::Cow;

fn encode_with_replacement<'py>(obj: Borrowed<'_, 'py, PyString>) -> Option<Bound<'py, PyBytes>> {
    unsafe {
        let ptr = pyo3::ffi::PyUnicode_AsEncodedString(
            obj.as_ptr(),
            c"UTF-8".as_ptr(),
            c"replace".as_ptr(),
        );
        if unlikely(ptr.is_null()) {
            pyo3::ffi::PyErr_Clear();
            None
        } else {
            Some(Bound::from_owned_ptr(obj.py(), ptr).cast_into_unchecked::<PyBytes>())
        }
    }
}

#[repr(transparent)]
struct StrWithSurrogates<'a, 'py> {
    obj: Borrowed<'a, 'py, PyString>,
}

impl<'a, 'py> StrWithSurrogates<'a, 'py> {
    pub fn new(obj: Borrowed<'a, 'py, PyString>) -> Self {
        Self { obj: obj }
    }
}

impl Serialize for StrWithSurrogates<'_, '_> {
    #[inline(never)]
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: Serializer,
    {
        let Some(obj) = encode_with_replacement(self.obj) else {
            return Err(serde::ser::Error::custom("invalid string"));
        };
        let uni = unsafe { std::str::from_utf8_unchecked(obj.as_bytes()) };
        serializer.serialize_str(uni)
    }
}

/// Return the contents of a string, with surrogates replaced if
/// `OPT_REPLACE_SURROGATES` is specified.
#[inline(always)]
pub fn str_to_cow<'a>(
    obj: Borrowed<'a, '_, PyString>,
    opts: Opt,
) -> Result<Cow<'a, str>, UnicodeError> {
    match unicode_to_str(obj) {
        Ok(val) => Ok(Cow::Borrowed(val)),
        Err(err) if opts & REPLACE_SURROGATES == 0 => Err(err),
        Err(err) => replace_surrogates(obj).map(Cow::Owned).ok_or(err),
    }
}

#[cold]
#[inline(never)]
fn replace_surrogates(obj: Borrowed<'_, '_, PyString>) -> Option<String> {
    let encoded = encode_with_replacement(obj)?;
    Some(unsafe { std::str::from_utf8_unchecked(encoded.as_bytes()) }.to_owned())
}

pub struct Str<'a, 'py> {
    obj: Borrowed<'a, 'py, PyString>,
    opts: Opt,
}

impl<'a, 'py> Str<'a, 'py> {
    #[inline]
    pub fn try_new(obj: BorrowedWithType<'a, 'py>, opts: Opt) -> Option<Self> {
        Some(Self {
            obj: obj.cast_exact::<PyString>()?,
            opts: opts,
        })
    }
}

impl Serialize for Str<'_, '_> {
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: Serializer,
    {
        match unicode_to_str(self.obj) {
            Ok(val) => serializer.serialize_str(val),
            Err(err) => {
                if self.opts & REPLACE_SURROGATES != 0 {
                    StrWithSurrogates::new(self.obj).serialize(serializer)
                } else {
                    Err(serde::ser::Error::custom(err))
                }
            }
        }
    }
}

pub struct StrSubclass<'a, 'py> {
    obj: Borrowed<'a, 'py, PyString>,
    opts: Opt,
}

impl<'a, 'py> StrSubclass<'a, 'py> {
    #[inline]
    pub fn try_new(obj: BorrowedWithType<'a, 'py>, opts: Opt) -> Option<Self> {
        Some(Self {
            obj: obj.cast::<PyString>()?,
            opts: opts,
        })
    }
}

impl Serialize for StrSubclass<'_, '_> {
    #[inline(never)]
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: Serializer,
    {
        match unicode_to_str_via_ffi(self.obj) {
            Ok(val) => serializer.serialize_str(val),
            Err(err) => {
                if self.opts & REPLACE_SURROGATES != 0 {
                    StrWithSurrogates::new(self.obj).serialize(serializer)
                } else {
                    Err(serde::ser::Error::custom(err))
                }
            }
        }
    }
}
