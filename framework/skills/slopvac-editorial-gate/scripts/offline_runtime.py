#!/usr/bin/env python3
"""Launch bundled SlopVac source with approved, locally provisioned tools."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import sysconfig
import tarfile


class OfflineRuntimeError(RuntimeError):
    """A required runtime cannot be trusted or used here."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_tree(root: Path) -> str:
    """Hash paths AND file data, sorted, excluding generated Python caches."""
    digest = hashlib.sha256()
    if not root.is_dir():
        raise OfflineRuntimeError(f'Bundled directory missing: {root}')
    files = sorted(p for p in root.rglob('*') if p.is_file()
                   and '__pycache__' not in p.parts and p.suffix != '.pyc')
    if not files:
        raise OfflineRuntimeError(f'Bundled directory is empty: {root}')
    for path in files:
        relative = path.relative_to(root).as_posix().encode('utf-8')
        digest.update(len(relative).to_bytes(4, 'big'))
        digest.update(relative)
        digest.update(bytes.fromhex(sha256_file(path)))
    return digest.hexdigest()


def verify_assets(assets: Path) -> dict:
    manifest_path = assets / 'offline-manifest.json'
    try:
        m = json.loads(manifest_path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise OfflineRuntimeError(f'Bundled manifest missing or invalid: {exc}') from exc
    for name, sha in m['files'].items():
        p = assets / name
        if not p.is_file() or sha256_file(p) != sha:
            raise OfflineRuntimeError(f'Bundled file failed SHA-256 integrity check: {name}')
    for name, sha in m['trees'].items():
        p = assets / name
        if sha256_tree(p) != sha:
            raise OfflineRuntimeError(f'Bundled tree failed SHA-256 integrity check: {name}')
    return m


def select_python() -> tuple[str, dict]:
    if (sys.implementation.name != 'cpython' or sys.version_info[:2] != (3, 13)
            or sysconfig.get_config_var('Py_GIL_DISABLED')):
        raise OfflineRuntimeError(
            'Use an approved GIL-enabled CPython 3.13 interpreter; no network fallback')
    return sys.executable, {
        'python_selection': 'compatible-host',
        'runtime_python': platform.python_version(),
        'python_executable': sys.executable,
    }


def vale_archive(skill_root: Path, env: dict[str, str], expected_sha256: str) -> Path:
    configured = env.get('ANYSTACK_VALE_ARCHIVE')
    if not configured:
        raise OfflineRuntimeError('Set ANYSTACK_VALE_ARCHIVE to the approved Vale v3.24.0 archive')
    archive = Path(configured)
    if (not archive.is_absolute() or archive.is_symlink() or not archive.is_file()
            or archive.resolve().is_relative_to(skill_root.resolve())):
        raise OfflineRuntimeError('Use an absolute path to a regular Vale archive outside the skill')
    if sha256_file(archive) != expected_sha256:
        raise OfflineRuntimeError('Vale archive failed SHA-256 integrity check')
    return archive


def setup_offline(skill_root: Path, scratch: Path, incoming_env: dict[str, str]) -> tuple[list[str], dict[str, str], dict]:
    if platform.system() != 'Linux' or platform.machine().lower() not in {'x86_64', 'amd64'}:
        raise OfflineRuntimeError('Pinned Vale requires Linux x86-64; cannot run offline on this platform')
    assets = skill_root / 'assets'
    m = verify_assets(assets)
    python, python_details = select_python()
    archive_path = vale_archive(skill_root, incoming_env, m['vale_archive_sha256'])
    vale_dir = scratch / 'bin'
    vale_dir.mkdir(parents=True, exist_ok=True)
    vale_path = vale_dir / 'vale'
    try:
        with tarfile.open(archive_path, mode='r:gz') as archive:
            member = archive.getmember('vale')
            if not member.isfile() or member.size > 100 * 1024 * 1024:
                raise OfflineRuntimeError('Vale release contains an invalid executable')
            stream = archive.extractfile(member)
            if stream is None:
                raise OfflineRuntimeError('Vale executable missing from archive')
            with stream, vale_path.open('wb') as output:
                shutil.copyfileobj(stream, output)
    except (OSError, tarfile.TarError, KeyError) as exc:
        raise OfflineRuntimeError(f'Cannot extract provisioned Vale executable: {exc}') from exc
    if sha256_file(vale_path) != m['vale_binary_sha256']:
        raise OfflineRuntimeError('Provisioned Vale executable failed SHA-256 integrity check')
    vale_path.chmod(0o700)
    env = dict(incoming_env)
    env['PATH'] = str(vale_dir) + os.pathsep + env.get('PATH', '')
    env.pop('PYTHONPATH', None)
    env['PYTHONNOUSERSITE'] = '1'
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    # -I ignores untrusted CWD and environment-based Python module paths.
    # offline_entry.py explicitly prepends the verified original source/vendor.
    cmd = [python, '-I', '-S', '-B', str(skill_root / 'scripts' / 'offline_entry.py')]
    return cmd, env, {
        'runtime': 'bundled-offline',
        'slopvac_pinned_version': m['slopvac_version'],
        'vale_pinned_version': m['vale_version'],
        'vendored_python': m['python_abi'],
        'network_required': False,
        'bundle_integrity_verified': True,
        'vale_archive_origin': 'operator-provisioned',
        'vale_archive_sha256': m['vale_archive_sha256'],
        'launcher_python': platform.python_version(),
        **python_details,
    }
