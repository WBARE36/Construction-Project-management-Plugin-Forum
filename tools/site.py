"""Check the published files, or refresh them from the project source."""

import argparse
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if __package__:
    from .package import ROOT, package
else:
    from package import ROOT, package


DOCS = ROOT / "docs"
DOWNLOADS = DOCS / "downloads"
MIRRORS = {
    "site/cover.png": "assets/cover.png",
    "site/cover.svg": "assets/cover.svg",
    "site/social.png": "assets/social.png",
    "site/sequence.svg": "examples/sequence.svg",
    "site/icon.png": "assets/logo.png",
    "site/LICENSE.txt": "LICENSE",
    "demo.html": "examples/report.html",
}


def check_archive(built, shipped):
    with ZipFile(built) as expected, ZipFile(shipped) as actual:
        if actual.namelist() != expected.namelist():
            raise ValueError(f"unexpected file list in {shipped.name}")
        for name in expected.namelist():
            if actual.read(name) != expected.read(name):
                raise ValueError(f"stale file in {shipped.name} at {name}")


def verify(refresh=False):
    with TemporaryDirectory() as temp:
        generated = Path(temp) / "downloads"
        package(generated)
        if refresh:
            DOWNLOADS.mkdir(parents=True, exist_ok=True)
            for path in generated.iterdir():
                copyfile(path, DOWNLOADS / path.name)
            for target, source in MIRRORS.items():
                copyfile(ROOT / source, DOCS / target)

        for target, source in MIRRORS.items():
            if (DOCS / target).read_bytes() != (ROOT / source).read_bytes():
                raise ValueError(f"stale website file {target}")
        if {p.name for p in generated.iterdir()} != {p.name for p in DOWNLOADS.iterdir()}:
            raise ValueError("review missing or obsolete files under docs/downloads")

        index = (DOCS / "index.html").read_text(encoding="utf-8")
        hashes = []
        for built in sorted(generated.glob("*.zip")):
            shipped = DOWNLOADS / built.name
            if index.count(f'href="downloads/{built.name}"') != 1:
                raise ValueError(f"expected one download link for {built.name}")
            check_archive(built, shipped)
            hashes.append(f"{sha256(shipped.read_bytes()).hexdigest()}  {shipped.name}")
        if hashes != (DOWNLOADS / "SHA256SUMS").read_text(encoding="ascii").splitlines():
            raise ValueError("download checksums are out of date")
        return len(hashes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="replace generated website files")
    count = verify(parser.parse_args().refresh)
    print(f"Verified {count} plugin downloads, their checksums and {len(MIRRORS)} static files.")
