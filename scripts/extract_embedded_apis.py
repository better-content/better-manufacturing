#!/usr/bin/env python3
"""Extract only pinned compile APIs from the pinned, cached native mod archives."""
import hashlib
from pathlib import Path
import sys
from zipfile import ZipFile

APIS = (
    ("valkyrienskies-120-2.4.11.jar", "f99f24de62015451a047f90484cf9d25970cac350105b581c22b2d5247ebfd53",
     "META-INF/jars/api-1.1.0+cf208d8b56.jar", "e53d131bc7d0bcf9a5470c81b960a327aabfe51a467250d390d7fb35ac6f201e", "valkyrienskies-api-1.1.0.jar"),
    ("kelvin-1.20.1-0.5.2.jar", "1f70e4ada1f35d86d4e6000ad6908596865ddf471204c87e2fe0d8859f31e926",
     None, None, "kelvin-1.20.1-0.5.2.jar"),
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def extract(cache: Path, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for archive, expected_archive, member, expected_member, name in APIS:
        source = cache / archive
        raw = source.read_bytes()  # Missing cached native mods fail, never fall back to stale .tmp jars.
        if digest(raw) != expected_archive:
            raise ValueError(f"Pinned upstream archive changed: {source}")
        if member is None:  # Clockwork 0.5.7.2 requires a standalone Kelvin provider.
            data, expected_member = raw, expected_archive
        else:
            with ZipFile(source) as nested:
                data = nested.read(member)
        if digest(data) != expected_member:
            raise ValueError(f"Pinned embedded API changed: {archive}!/{member}")
        target = output / name
        if not target.is_file() or digest(target.read_bytes()) != expected_member:
            temp = output / (name + ".pending")
            temp.write_bytes(data)
            temp.replace(target)
        print(f"Pinned API: {source.name}!/{member} -> {target}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: extract_embedded_apis.py CACHE_DIR OUTPUT_DIR")
    extract(Path(sys.argv[1]), Path(sys.argv[2]))
