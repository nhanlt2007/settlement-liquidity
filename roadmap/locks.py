"""Fail closed on missing history, moved tags or changed study files."""

import hashlib
import json
import subprocess
from roadmap import ROOT

LOCKS = {
    "v23": (
        "dd6a846374ae44bc4cc7eabfedaa80948d8bb06a",
        "712170d37765ec7047d8cff7c44908ff73cbee05",
    ),
    "v24": (
        "ccc2b891e51544f5d7843f2dd39337553177dd49",
        "5e2cdf1badc44653c58e92ebf1936bed3f54eca8",
    ),
    "v25": (
        "d743a6dcc7797be2506c06b3eeb9481814d91c3b",
        "af7155b6b09a1e968f2e8a9ed713b78c3af963bc",
    ),
}
ARCHIVE = ROOT / "v25/results/test"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def verify():
    for version, (commit, tree) in LOCKS.items():
        ref = "refs/tags/study-" + version
        if (
            git("rev-parse", ref + "^{}") != commit
            or git("rev-parse", ref + ":" + version) != tree
            or git("rev-parse", "HEAD:" + version) != tree
            or git("diff", "--name-only", commit, "--", version)
            or git("ls-files", "--others", "--exclude-standard", "--", version)
        ):
            raise ValueError("Changed study " + version)
    meta = json.loads((ARCHIVE / "manifest.json").read_text())
    for name, digest in meta["sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Changed dependency " + name)
    return len(meta["sha256"])


def output(name):
    base = ROOT / "reruns"
    if base.is_symlink() or not name.isidentifier():
        raise ValueError("Unsafe output directory")
    path = base / name
    if path.is_symlink():
        raise ValueError("Unsafe output directory")
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    if any(
        p.is_symlink() or not p.is_file() or p.stat().st_nlink > 1
        for p in path.iterdir()
    ):
        raise ValueError("Linked output")
    return path


if __name__ == "__main__":
    print(
        "Three locked study trees verified,", verify(), "SHA-256 dependencies verified"
    )
