"""Builds a Cribl pack archive (.crbl): a gzipped tar with the pack files at the archive root."""

import gzip
import io
import tarfile
from pathlib import Path

EXCLUDED_NAMES = {".DS_Store"}
EXCLUDED_PREFIXES = ("._",)


def build_pack_archive(pack_dir: Path) -> bytes:
    """Return the .crbl bytes for pack_dir. The same files give byte-identical output."""
    tar_bytes = io.BytesIO()
    with tarfile.open(fileobj=tar_bytes, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for path in sorted(pack_dir.rglob("*")):
            if _excluded(path):
                continue
            info = tar.gettarinfo(str(path), arcname=path.relative_to(pack_dir).as_posix())
            info.uid = info.gid = 0
            info.uname = info.gname = "root"
            info.mtime = 0
            if path.is_file():
                with path.open("rb") as handle:
                    tar.addfile(info, handle)
            else:
                tar.addfile(info)
    gz_bytes = io.BytesIO()
    with gzip.GzipFile(fileobj=gz_bytes, mode="wb", mtime=0) as gz:
        gz.write(tar_bytes.getvalue())
    return gz_bytes.getvalue()


def _excluded(path: Path) -> bool:
    return path.name in EXCLUDED_NAMES or path.name.startswith(EXCLUDED_PREFIXES)
