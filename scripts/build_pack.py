"""Write dist/<pack id>-<version>.crbl from pack/ for manual import into Cribl."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests.harness import config  # noqa: E402
from tests.harness.pack_archive import build_pack_archive  # noqa: E402

version = json.loads((config.PACK_DIR / "package.json").read_text())["version"]
target = config.REPO_ROOT / "dist" / f"{config.PACK_ID}-{version}.crbl"
target.parent.mkdir(exist_ok=True)
target.write_bytes(build_pack_archive(config.PACK_DIR))
print(target.relative_to(config.REPO_ROOT))
