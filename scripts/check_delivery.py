"""Offline release checks. Run at the root of a full Git checkout."""

import hashlib
import itertools
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


def main():
    files = set(subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0"))
    files.discard("")
    root = Path.cwd()
    links = 0
    for name in sorted(files):
        if not name.endswith(".md"):
            continue
        page = Path(name)
        for href in re.findall(
            r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8-sig")
        ):
            url = urlsplit(href)
            if url.scheme or url.netloc:
                continue
            target = page.parent / unquote(url.path) if url.path else page
            rel = target.resolve().relative_to(root).as_posix()
            if rel not in files:
                raise ValueError(f"{page} links to untracked {href}")
            if url.fragment and target.suffix == ".md":
                headings = re.findall(
                    r"^#+ (.+)$", target.read_text(encoding="utf-8-sig"), re.MULTILINE
                )
                slugs = {
                    re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                    for h in headings
                }
                if unquote(url.fragment) not in slugs:
                    raise ValueError(f"{page} has missing anchor {href}")
            links += 1

    folder = Path("docs/delivery")
    manifest = (folder / "SHA256SUMS").read_text().splitlines()
    if not manifest:
        raise ValueError("empty release manifest")
    for entry in manifest:
        expected, path = entry.split("  ", 1)
        if path not in files:
            raise ValueError(f"untracked file: {path}")
        data = Path(path).read_bytes()
        if not path.endswith(".pdf"):
            data = data.replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"release hash drift: {path}")

    header, *events = [
        json.loads(x)
        for x in (folder / "demo.cast").read_text(encoding="utf8").splitlines()
    ]
    if header["version"] != 2 or any(e[1] != "o" for e in events):
        raise ValueError("unexpected terminal recording format")
    if any(a[0] >= b[0] for a, b in itertools.pairwise(events)):
        raise ValueError("unordered playback")
    actual = subprocess.check_output(
        [sys.executable, "-I", "scripts/demo.py"], text=True
    )
    recorded = "".join(e[2] for e in events[1:-1]).replace("\r\n", "\n")
    if recorded != actual:
        raise ValueError("recorded output differs from the archived demonstration")
    print(f"Verified {links} local links, {len(manifest)} hashes and offline playback")


if __name__ == "__main__":
    main()
