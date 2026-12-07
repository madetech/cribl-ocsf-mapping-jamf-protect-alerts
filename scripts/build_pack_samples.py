"""Write each pack's Data Preview samples from tests/cases/<pack>/. Run after adding or changing a case.

Usage: uv run python scripts/build_pack_samples.py [pack name ...]   (default: every pack)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests.harness import config, wiring  # noqa: E402
from tests.harness.pack_samples import sample_files  # noqa: E402

for pack in [config.pack(name) for name in sys.argv[1:]] or config.PACKS:
    for relative, text in sample_files(wiring.case_gateway(pack).all()).items():
        target = pack.dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        print(target.relative_to(config.REPO_ROOT))
