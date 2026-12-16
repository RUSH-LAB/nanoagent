"""The student's unpacking of an arXiv source download (src/plugin/download.py): a tar archive's files, else the one
gzipped file saved as main.tex; and a paper's folder name, its id with a legacy id's slash made an underscore."""

import gzip
import io
import tarfile
from pathlib import Path, PurePosixPath

MAX_EXTRACTED = 500 * 1024 * 1024
MAX_FILES = 10_000


def _safe_name(name: str) -> Path:
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError(f"unsafe archive path: {name}")
    return Path(*path.parts)


def _extract_tar(data: bytes, destination: Path) -> list[str]:
    files: list[str] = []
    total = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as archive:
        members = archive.getmembers()
        if len(members) > MAX_FILES:
            raise ValueError("arXiv source archive contains too many files")
        for member in members:
            relative = _safe_name(member.name)
            if member.issym() or member.islnk() or not (member.isfile() or member.isdir()):
                raise ValueError(f"unsupported archive entry: {member.name}")
            target = destination / relative
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            total += member.size
            if total > MAX_EXTRACTED:
                raise ValueError("arXiv source archive exceeds the extraction limit")
            source = archive.extractfile(member)
            if source is None:
                raise ValueError(f"could not read archive entry: {member.name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read())
            files.append(relative.as_posix())
    return sorted(files)


def unpack_source(data: bytes, destination: Path) -> list[str]:
    try:
        return _extract_tar(data, destination)
    except tarfile.ReadError:
        try:
            content = gzip.decompress(data)
        except gzip.BadGzipFile:
            content = data
        if len(content) > MAX_EXTRACTED:
            raise ValueError("arXiv source file exceeds the extraction limit")
        (destination / "main.tex").write_bytes(content)
        return ["main.tex"]


def paper_folder(arxiv_id: str) -> str:
    """The folder name for one paper, its id: legacy IDs (`hep-th/9901001`) contain a slash."""
    return arxiv_id.replace("/", "_")
