"""Write the pack's Data Preview samples from tests/cases/. Run after adding or changing a case."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests.harness import config, wiring  # noqa: E402
from tests.harness.pack_samples import sample_files  # noqa: E402

for relative, text in sample_files(wiring.case_gateway().all()).items():
    target = config.PACK_DIR / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)
    print(target.relative_to(config.REPO_ROOT))
