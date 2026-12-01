"""Bounded source inventory and isolated staging for a file-only secret scan.

No executable is launched here. Content in Office/PDF/image artifacts is a
separate Agent 007 review responsibility, not native secret-scan coverage.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import List

TEXT_SUFFIXES = frozenset({
    '.md','.markdown','.txt','.html','.htm','.css','.js','.mjs','.cjs','.ts',
    '.tsx','.jsx','.py','.sh','.bash','.zsh','.ps1','.json','.jsonl','.xml',
    '.yml','.yaml','.toml','.ini','.conf','.cfg','.properties','.env','.sql',
    '.csv','.log','.tf','.tfvars','.hcl','.dockerfile','.rst','.pem','.key',
})
TEXT_NAMES = frozenset({'dockerfile','makefile','.env','.gitignore','.npmrc','.pypirc','.netrc','readme','license'})
ARCHIVE_SUFFIXES = frozenset({'.zip','.tar','.gz','.tgz','.7z','.rar','.xz','.bz2'})
OPAQUE_SUFFIXES = frozenset({'.pdf','.docx','.xlsx','.pptx','.png','.jpg','.jpeg','.gif','.svgz','.webp','.tif','.tiff'})

class SourceRejected(ValueError):
    pass

@dataclass(frozen=True)
class Limits:
    max_files: int = 3000
    max_file_bytes: int = 20 * 1024 * 1024
    max_total_bytes: int = 90 * 1024 * 1024
    max_depth: int = 2
    max_expansion_ratio: int = 500
    max_name_length: int = 450


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as inp:
        for buf in iter(lambda: inp.read(1024*1024), b''):
            h.update(buf)
    return h.hexdigest()


def hash_source(source: Path) -> str:
    """Identity of input ZIP bytes or selected directory files, including nested ZIP bytes.

    Local .git history is deliberately outside directory mode. Do not call this
    a Git-history hash or an OS directory snapshot lock under concurrent writes.
    """
    if source.is_symlink():
        raise SourceRejected('source link is not supported')
    if source.is_file():
        return sha256_file(source)
    if not source.is_dir():
        raise SourceRejected('missing source')
    h=hashlib.sha256()
    for base, dirs, files in os.walk(source,followlinks=False):
        if any((Path(base)/d).is_symlink() for d in dirs):
            raise SourceRejected('source directory includes symlink')
        dirs[:]=sorted(d for d in dirs if d != '.git')
        for name in sorted(files):
            p=Path(base)/name
            if p.is_symlink() or not p.is_file() or p.stat().st_nlink>1:
                raise SourceRejected('source contains unsafe link or special file')
            rel=p.relative_to(source).as_posix().encode('utf-8','surrogateescape')
            h.update(len(rel).to_bytes(4,'big'));h.update(rel)
            h.update(p.stat().st_size.to_bytes(8,'big'))
            h.update(bytes.fromhex(sha256_file(p)))
    return h.hexdigest()


def normalized_rel(raw: str, limits: Limits) -> str:
    if not isinstance(raw, str) or not raw or len(raw) > limits.max_name_length:
        raise SourceRejected('invalid archive member name')
    path = raw.replace('\\', '/')
    if path.startswith('/') or re.match(r'^[A-Za-z]:', path):
        raise SourceRejected('absolute archive path')
    chunks = path.rstrip('/').split('/')
    if any(s in ('', '.', '..') for s in chunks):
        raise SourceRejected('unsafe archive path segments')
    if any(c in path for c in ('\x00','\r','\n')):
        raise SourceRejected('unsafe archive filename')
    return '/'.join(chunks)


def eligible(name: str) -> bool:
    p = Path(name)
    return p.suffix.lower() in TEXT_SUFFIXES or p.name.lower() in TEXT_NAMES


def file_kind(name: str) -> str:
    p = Path(name)
    if p.name.lower() in {'.betterleaks.toml','.gitleaks.toml','.gitleaksignore','.betterleaksignore'}:
        return 'tool-control'
    if eligible(name): return 'text'
    if p.suffix.lower() in OPAQUE_SUFFIXES: return 'opaque'
    if p.suffix.lower() in ARCHIVE_SUFFIXES: return 'unsupported-archive'
    return 'unsupported'


class Stager:
    def __init__(self, stage_root: Path, limits: Limits = Limits()):
        self.root = stage_root
        self.limits = limits
        self.entries: List[dict] = []
        self.total = 0
        self.paths = set()
        self.git_history_excluded = False

    def _record(self, rel: str, data: bytes, source: str):
        if len(self.entries) >= self.limits.max_files:
            raise SourceRejected('file count limit exceeded')
        self.total += len(data)
        if len(data) > self.limits.max_file_bytes or self.total > self.limits.max_total_bytes:
            raise SourceRejected('input size limit exceeded')
        if rel.casefold() in self.paths:
            raise SourceRejected('duplicate or colliding archive member')
        self.paths.add(rel.casefold())
        kind = file_kind(rel)
        digest = hashlib.sha256(data).hexdigest()
        if kind == 'text':
            staged = self.root / rel
            staged.parent.mkdir(parents=True, exist_ok=True)
            with staged.open('xb') as f:
                f.write(data)
            staged.chmod(0o400)
        self.entries.append({'id': f'f{len(self.entries)+1:04}', 'kind': kind, 'source': source, 'stage_rel': rel if kind=='text' else None,'sha256':digest,'bytes':len(data)})

    def _zip(self, archive: zipfile.ZipFile, prefix: str = '', depth: int = 0):
        if len(archive.infolist()) > self.limits.max_files * 2:
            raise SourceRejected('ZIP entry limit exceeded')
        if depth > self.limits.max_depth:
            raise SourceRejected('nested ZIP depth exceeded')
        seen = set()
        for info in archive.infolist():
            name = normalized_rel(info.filename, self.limits)
            if name.casefold() in seen:
                raise SourceRejected('duplicate ZIP member')
            seen.add(name.casefold())
            mode = (info.external_attr >> 16) & 0xFFFF
            fmt = stat.S_IFMT(mode)
            if fmt not in (0, stat.S_IFREG, stat.S_IFDIR) or (info.flag_bits & 0x1):
                raise SourceRejected('unsupported or encrypted ZIP entry')
            if info.is_dir():
                continue
            if info.file_size > self.limits.max_file_bytes:
                raise SourceRejected('ZIP member size limit exceeded')
            if info.compress_size == 0 and info.file_size > 0:
                raise SourceRejected('invalid compressed member size')
            if info.file_size > max(1024,info.compress_size) * self.limits.max_expansion_ratio:
                raise SourceRejected('ZIP expansion ratio exceeded')
            if self.total + info.file_size > self.limits.max_total_bytes:
                raise SourceRejected('ZIP size budget exceeded')
            with archive.open(info,'r') as handle:
                data = handle.read(self.limits.max_file_bytes + 1)
            if len(data) != info.file_size:
                raise SourceRejected('ZIP member uncompressed size mismatch')
            virtual = prefix + name
            if name.lower().endswith('.zip'):
                if depth >= self.limits.max_depth:
                    raise SourceRejected('nested ZIP depth exceeded')
                import io
                try:
                    with zipfile.ZipFile(io.BytesIO(data)) as nested:
                        self._zip(nested, prefix=virtual + '!/', depth=depth + 1)
                except zipfile.BadZipFile as e:
                    raise SourceRejected('unreadable nested ZIP') from e
            else:
                # No nested tar/7z/gz automatic decompression; mark as unsupported.
                self._record(virtual, data, virtual)

    def ingest(self, source: Path):
        if source.is_symlink():
            raise SourceRejected('symlink source not supported')
        if source.is_file() and source.suffix.lower() == '.zip':
            if source.stat().st_size > self.limits.max_total_bytes * 2:
                raise SourceRejected('ZIP input size limit exceeded')
            try:
                with zipfile.ZipFile(source) as z:
                    self._zip(z)
            except zipfile.BadZipFile as e:
                raise SourceRejected('invalid ZIP') from e
        elif source.is_dir():
            for base, dirs, files in os.walk(source, followlinks=False):
                # Refuse hidden links and .git history; do not imply git-history coverage.
                for d in dirs:
                    if (Path(base) / d).is_symlink():
                        raise SourceRejected('directory contains symlink')
                if '.git' in dirs:
                    self.git_history_excluded = True
                dirs[:] = sorted(d for d in dirs if d != '.git')
                for name in sorted(files):
                    p = Path(base)/name
                    if p.is_symlink() or not p.is_file() or p.stat().st_nlink != 1:
                        raise SourceRejected('unsafe file link or special file')
                    rel = normalized_rel(p.relative_to(source).as_posix(),self.limits)
                    size = p.stat().st_size
                    if size > self.limits.max_file_bytes:
                        raise SourceRejected('input file too large')
                    if self.total + size > self.limits.max_total_bytes:
                        raise SourceRejected('directory size budget exceeded')
                    self._record(rel, p.read_bytes(), rel)
        else:
            raise SourceRejected('source must be directory or ZIP')
        if not self.entries:
            raise SourceRejected('empty source')
        return self.summary()

    def summary(self):
        listing = sorted(self.entries,key=lambda x:x['source'])
        serial = json.dumps(listing,sort_keys=True,separators=(',',':')).encode('utf-8')
        kinds = {k:sum(x['kind']==k for x in listing) for k in sorted({x['kind'] for x in listing})}
        return {'file_count':len(listing),'eligible_count':kinds.get('text',0),'unsupported_count':len(listing)-kinds.get('text',0),'kinds':kinds,'inventory_sha256':hashlib.sha256(serial).hexdigest(),'entries':listing,'git_history_excluded':self.git_history_excluded}


def stage(source: Path, destination: Path, limits: Limits = Limits()):
    if destination.exists():
        raise SourceRejected('staging directory already exists')
    destination.mkdir(parents=True,mode=0o700)
    try:
        stager = Stager(destination,limits)
        result = stager.ingest(source)
        return result
    except BaseException:
        import shutil
        shutil.rmtree(destination, ignore_errors=True)
        raise
