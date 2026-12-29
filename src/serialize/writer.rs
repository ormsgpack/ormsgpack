// SPDX-License-Identifier: (Apache-2.0 OR MIT)

use crate::io::WriteSlices;
use pyo3::ffi::*;
use pyo3::prelude::*;
use pyo3::types::PyBytes;
use std::mem::ManuallyDrop;

const BUFFER_LENGTH: usize = 1024;

pub struct BytesWriter {
    cap: usize,
    len: usize,
    #[cfg(not(Py_LIMITED_API))]
    writer: *mut compat::PyBytesWriter,
    #[cfg(Py_LIMITED_API)]
    obj: *mut PyObject,
    data: *mut u8,
}

impl BytesWriter {
    pub fn default() -> Self {
        #[cfg(not(Py_LIMITED_API))]
        unsafe {
            let writer = compat::PyBytesWriter_Create(BUFFER_LENGTH as isize);
            BytesWriter {
                cap: BUFFER_LENGTH,
                len: 0,
                writer: writer,
                data: compat::PyBytesWriter_GetData(writer).cast::<u8>(),
            }
        }
        #[cfg(Py_LIMITED_API)]
        unsafe {
            let obj = PyBytes_FromStringAndSize(std::ptr::null(), BUFFER_LENGTH as isize);
            assert!(!obj.is_null());
            let data = PyBytes_AsString(obj).cast::<u8>();
            assert!(!data.is_null());
            BytesWriter {
                cap: BUFFER_LENGTH,
                len: 0,
                obj,
                data,
            }
        }
    }

    pub fn finish<'py>(self, py: Python<'py>) -> Bound<'py, PyBytes> {
        unsafe {
            let this = ManuallyDrop::new(self);
            #[cfg(not(Py_LIMITED_API))]
            {
                let bytes = compat::PyBytesWriter_FinishWithSize(this.writer, this.len as isize);
                Bound::from_owned_ptr(py, bytes).cast_into_unchecked::<PyBytes>()
            }
            #[cfg(Py_LIMITED_API)]
            {
                std::ptr::write(this.data.add(this.len), 0);
                // The new bytes object is uniquely owned and initialized through this.len.
                (*this.obj.cast::<PyVarObject>()).ob_size = this.len as Py_ssize_t;
                Bound::from_owned_ptr(py, this.obj).cast_into_unchecked::<PyBytes>()
            }
        }
    }

    #[inline]
    pub fn resize(&mut self, len: usize) {
        #[cfg(not(Py_LIMITED_API))]
        unsafe {
            compat::PyBytesWriter_Resize(self.writer, len as isize);
            self.data = compat::PyBytesWriter_GetData(self.writer).cast::<u8>();
        }
        #[cfg(Py_LIMITED_API)]
        unsafe {
            let obj = PyBytes_FromStringAndSize(std::ptr::null(), len as isize);
            assert!(!obj.is_null());
            let data = PyBytes_AsString(obj).cast::<u8>();
            assert!(!data.is_null());
            std::ptr::copy_nonoverlapping(self.data, data, self.len);
            Py_DECREF(self.obj);
            self.obj = obj;
            self.data = data;
        }
        self.cap = len;
    }

    #[cold]
    #[inline(never)]
    fn grow(&mut self, len: usize) {
        let mut cap = self.cap;
        while len >= cap {
            if len < 262144 {
                cap *= 4;
            } else {
                cap *= 2;
            }
        }
        self.resize(cap);
    }

    fn insert_slices<const N: usize>(&mut self, bufs: [&[u8]; N]) {
        let len: usize = bufs.iter().map(|b| b.len()).sum();
        let new_len = self.len + len;
        if new_len > self.cap {
            self.grow(new_len);
        }
        let mut ptr = unsafe { self.data.add(self.len) };
        for buf in bufs {
            unsafe {
                std::ptr::copy_nonoverlapping(buf.as_ptr(), ptr, buf.len());
                ptr = ptr.add(buf.len());
            };
        }
        self.len = new_len;
    }
}

impl Drop for BytesWriter {
    fn drop(&mut self) {
        #[cfg(not(Py_LIMITED_API))]
        unsafe {
            compat::PyBytesWriter_Discard(self.writer)
        }
        #[cfg(Py_LIMITED_API)]
        unsafe {
            Py_DECREF(self.obj)
        }
    }
}

impl std::io::Write for BytesWriter {
    fn write(&mut self, buf: &[u8]) -> Result<usize, std::io::Error> {
        self.insert_slices([buf]);
        Ok(buf.len())
    }

    fn write_all(&mut self, buf: &[u8]) -> Result<(), std::io::Error> {
        self.insert_slices([buf]);
        Ok(())
    }

    fn flush(&mut self) -> Result<(), std::io::Error> {
        Ok(())
    }
}

impl WriteSlices for BytesWriter {
    fn write_slices<const N: usize>(&mut self, bufs: [&[u8]; N]) -> Result<(), std::io::Error> {
        self.insert_slices(bufs);
        Ok(())
    }
}
