"""Write dist/<pack id>-<version>.crbl for each pack in packs/, for manual import into Cribl.

Usage: uv run python scripts/build_pack.py [pack name ...]   (default: every pack)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests.harness import config  # noqa: E402
from tests.harness.pack_archive import build_pack_archive  # noqa: E402

for pack in [config.pack(name) for name in sys.argv[1:]] or config.PACKS:
    target = config.REPO_ROOT / "dist" / f"{pack.id}-{pack.version}.crbl"
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(build_pack_archive(pack.dir))
    print(target.relative_to(config.REPO_ROOT))
