"""Read-only input checks for the packed11 prefix replay. Never execute a codec."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from .donor_prefix import LIMIT, published_assets
from .repaired_pair import native_reference
from .research_status import audit, verify_pair
from .weight_integration import ROOT, T, W, meta, need, sandbox, sha
from .weight_tables import SRC_PIN

# Fingerprints of the retained packed11 build, not the unpatched upstream tree.
PATCH = "218b44248dd03b0e58b48cf267755a97c20d42088bbf75407f9226b91403e4b9"
PROFILE = "a83989060f65b73608daa03549f9160626887a13cbbd6c52b85472796aa8fdb7"
LLVM = "2232c3fbd0bfe98480c3cf8936b3a7371c28c66bf4ff43f7f1a82ef41c12e2f2"
HEADER = bytes.fromhex(
    "8022f4a78ce8160400ffffff0301fc0ff9feffff07ffffffffffffffffffffffffffffffff"
)
TOOLS = (
    "bin/clang++-17",
    "lib/x86_64-linux-gnu/libclang-cpp.so.17",
    "lib/x86_64-linux-gnu/libLLVM-17.so.1",
    "lib/llvm-17/lib/LLVMgold.so",
)


def release_dir():
    selected = os.environ.get("HUTTER_PAIR")
    if selected:
        return Path(selected).resolve()
    pairs = list(W.glob("packed11-release-*"))
    need(len(pairs) == 1, "set HUTTER_PAIR to one retained packed11 release directory")
    return pairs[0]


def build_inputs(src):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=src, timeout=15)

    need(git("rev-parse", "HEAD").decode().strip() == SRC_PIN, "source pin drift")
    diff = git(
        "-c",
        "color.ui=never",
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        "--no-renames",
        "--binary",
        "--full-index",
        "HEAD",
        "--",
    )
    need(sha(diff) == PATCH, "retained source patch drift")
    profile = (src / "pgo_data/default.profdata").read_bytes()
    need(sha(profile) == PROFILE, "PGO profile drift")
    tools = {}
    for name in TOOLS:
        with (W / "sysroot/usr" / name).open("rb") as f:
            tools[name] = hashlib.file_digest(f, "sha256").hexdigest()
    need(sha(bytes.fromhex("".join(tools.values()))) == LLVM, "Clang/LLVM drift")
    return {
        "revision": SRC_PIN,
        "patch": meta(diff),
        "profile": meta(profile),
        "tools": tools,
    }


def inputs():
    pair = release_dir()
    release, asset = audit()
    verify_pair(pair, release, asset)
    checks = release["checks"]
    payload = checks["unchanged_corpus_payload"]
    with (pair / "archive9").open("rb") as f:
        f.seek(-T.size - payload["bytes"], os.SEEK_END)
        header = f.read(len(HEADER))
    need(header == HEADER, "wrong donor header")
    prefix = native_reference()
    vocab = {i for i in range(256) if header[5 + i // 8] & (1 << (i % 8))}
    need(len(vocab) == 205 and set(prefix) <= vocab, "incompatible vocabulary")
    dictionary = (
        ROOT / "build/weight-research-src/dictionary/english.dic"
    ).read_bytes()
    need(meta(dictionary) == published_assets()["lex/english.dic"], "wrong .dict")
    return {
        "pair": str(pair),
        "programs": {k: checks[k] for k in ("cmix", "archive9")},
        "build": build_inputs(pair / "src"),
        "payload": payload,
        "weights": asset["candidate"],
        "dictionary": meta(dictionary),
        "header_hex": header.hex(),
        "predictive_length": int.from_bytes(header[:5], "big") - (1 << 39),
        "vocabulary": len(vocab),
        "prefix": meta(prefix),
        "bits": LIMIT * 8,
    }


def compare_settled(donor, body, *, bits, settled):
    """Compare one flushed, headerless capture to an already verified donor payload."""
    # Encode drains all common high bytes after every bit, so the pinned
    # Flush loop cannot iterate here. Its final WriteByte adds exactly one.
    if not (
        type(bits) is int
        and bits == LIMIT * 8
        and type(settled) is int
        and settled > 0
        and len(body) == settled + 1
        and donor.startswith(HEADER)
        and len(donor) >= len(HEADER) + settled
    ):
        return {"status": "incomplete"}
    for i in range(settled):
        expected = donor[len(HEADER) + i]
        if expected != body[i]:
            return {
                "status": "differ",
                "offset": i,
                "donor": expected,
                "actual": body[i],
            }
    return {"status": "match", "compared": settled}


def isolation():
    """Exercise the actual user scope and empty codec box, with no study inputs."""
    need(shutil.disk_usage(W).free >= 5_000_000_000, "insufficient scratch space")
    cpu = min(os.sched_getaffinity(0))
    cmd = [
        "systemd-run",
        "--user",
        "--quiet",
        "--scope",
        "-p",
        "MemoryMax=8500M",
        "-p",
        "MemorySwapMax=0",
        "taskset",
        "-c",
        str(cpu),
        "timeout",
        "12",
        "/usr/bin/python3",
        "-B",
        "-m",
        "research.tools.encoder_control",
    ]
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=20))


def probe():
    group = Path("/proc/self/cgroup").read_text().strip()
    need(group.startswith("0::/"), "cgroup v2 required")
    base = Path("/sys/fs/cgroup") / group.removeprefix("0::/")
    memory = int((base / "memory.max").read_text())
    swap = int((base / "memory.swap.max").read_text())
    need(memory == 8500 * 1024**2 and swap == 0, "missing memory or swap cap")
    inspect = (
        "import os, socket, json; "
        "print(json.dumps(dict(cpu=sorted(os.sched_getaffinity(0)), "
        "uid=os.geteuid(), network=os.readlink('/proc/self/ns/net'), "
        "interfaces=[i for _, i in socket.if_nameindex()], "
        "home=os.path.exists('/home') or bool(os.getenv('HOME')))))"
    )
    with tempfile.TemporaryDirectory() as tmp:
        cmd = sandbox(Path(tmp), {}) + ["/usr/bin/python3", "-I", "-c", inspect]
        state = json.loads(subprocess.check_output(cmd, timeout=5))
    need(
        state["uid"] != 0
        and len(state["cpu"]) == 1
        and not state["home"]
        and state["network"] != os.readlink("/proc/self/ns/net")
        and state["interfaces"] == ["lo"],
        "missing codec isolation",
    )
    return {"memory_max": memory, "swap_max": swap, **state}


if __name__ == "__main__":
    print(json.dumps(probe()))
