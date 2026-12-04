import io
import tarfile

from tests.harness.pack_archive import build_pack_archive


def members(archive: bytes) -> dict[str, tarfile.TarInfo]:
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        return {m.name: m for m in tar.getmembers()}


def make_pack(tmp_path):
    (tmp_path / "default" / "pipelines").mkdir(parents=True)
    (tmp_path / "package.json").write_text('{"name": "x"}')
    (tmp_path / "default" / "pipelines" / "route.yml").write_text("routes: []")
    return tmp_path


def test_puts_pack_files_at_the_archive_root_with_directory_entries(tmp_path):
    names = members(build_pack_archive(make_pack(tmp_path)))

    assert sorted(names) == ["default", "default/pipelines", "default/pipelines/route.yml", "package.json"]
    assert names["default"].isdir()


def test_leaves_out_macos_metadata_files(tmp_path):
    pack = make_pack(tmp_path)
    (pack / ".DS_Store").write_text("x")
    (pack / "default" / "._route.yml").write_text("x")

    assert ".DS_Store" not in members(build_pack_archive(pack))
    assert "default/._route.yml" not in members(build_pack_archive(pack))


def test_sets_owner_to_root_and_is_byte_identical_for_the_same_files(tmp_path):
    pack = make_pack(tmp_path)

    first = build_pack_archive(pack)

    assert {(m.uid, m.gid) for m in members(first).values()} == {(0, 0)}
    assert build_pack_archive(pack) == first
