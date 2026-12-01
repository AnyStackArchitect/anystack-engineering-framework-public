"""Safe, bounded extraction of the outermost release ZIP for Agent 007.

Nested archives remain separate findings requiring inspection; this module
never follows links or extracts encrypted/unsupported entries.
"""
from __future__ import annotations
import re
import stat
import zipfile
from pathlib import Path

class ReleaseZipRejected(Exception):
    pass


def unpack_release(path:Path, destination:Path, *, max_members:int=3000, max_each:int=25*1024*1024, max_total:int=300*1024*1024):
    total=0
    seen=set()
    with zipfile.ZipFile(path) as z:
        members=z.infolist()
        if len(members)>max_members:
            raise ReleaseZipRejected('excessive release ZIP member count')
        for info in members:
            raw=info.filename.replace('\\','/')
            if raw.startswith('/') or re.match(r'^[A-Za-z]:',raw) or '\x00' in raw or '\n' in raw or '\r' in raw:
                raise ReleaseZipRejected('unsafe ZIP member pathname')
            components=raw.rstrip('/').split('/')
            if any(x in ('','.','..') for x in components):
                raise ReleaseZipRejected('unsafe ZIP member path components')
            path_key='/'.join(components).casefold()
            if path_key in seen:raise ReleaseZipRejected('duplicate ZIP member')
            seen.add(path_key)
            mode=(info.external_attr>>16)&0xFFFF
            if stat.S_IFMT(mode) not in (0,stat.S_IFDIR,stat.S_IFREG) or info.flag_bits & 1:
                raise ReleaseZipRejected('unsupported ZIP member or encrypted source')
            if info.is_dir():continue
            if info.file_size>max_each or total+info.file_size>max_total:
                raise ReleaseZipRejected('ZIP extraction size limit exceeded')
            if info.compress_size==0 and info.file_size:
                raise ReleaseZipRejected('invalid ZIP compressed member size')
            if info.file_size>max(info.compress_size,1024)*600:
                raise ReleaseZipRejected('ZIP expansion ratio exceeded')
            out=destination.joinpath(*components)
            out.parent.mkdir(parents=True,exist_ok=True)
            total += info.file_size
            with z.open(info,'r') as src, out.open('xb') as dst:
                copied=0
                while True:
                    buf=src.read(min(1024*1024,info.file_size+1-copied))
                    if not buf:break
                    copied+=len(buf)
                    if copied>info.file_size:raise ReleaseZipRejected('ZIP member grew beyond declared size')
                    dst.write(buf)
                if copied!=info.file_size:raise ReleaseZipRejected('ZIP member size mismatch')
            out.chmod(0o600)
    return total
