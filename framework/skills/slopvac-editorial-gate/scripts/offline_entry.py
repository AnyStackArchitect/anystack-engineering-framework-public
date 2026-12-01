#!/usr/bin/env python3
"""Fixed-path offline SlopVac entrypoint for Python -I -S.

Ignore the current directory, user site packages, arbitrary PYTHONPATH, and
package managers. Import only the verified bundled SlopVac + dependencies.
"""
from pathlib import Path
import sys

# Keep CLI imports from writing files into the verified skill.
if __name__ == '__main__':
    sys.dont_write_bytecode = True

assets = Path(__file__).resolve().parents[1] / 'assets'
sys.path[:0] = [str(assets / 'src'), str(assets / 'vendor-py313')]
from slopvac.cli import main  # noqa: E402

if __name__ == '__main__':
    main()
