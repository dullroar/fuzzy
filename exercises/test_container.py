#!/usr/bin/env python3
"""Gate for the container: real images, real containers.

Run me when: you change docker/, exercises/container.py or the pinned versions.

    python3 exercises/test_container.py

It builds both targets (a build that is already there is not repeated), then checks the user, the
pinned versions, the no-network default, exit codes, the writable copy and fuzzy-reset, --out
ownership, parallel builds and the image without a mount. Exit code 0 means all checks passed.
"""
import os
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import container  # noqa: E402

DUCKDB_CLI = "v1.5.6"
DUCKDB_PY = "2.0.1"
SCRIPT = os.path.join(HERE, "container.py")

failures = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"), flush=True)
    if not ok:
        failures.append(name)


def tool(*args, timeout=900):
    """Run container.py. Return (exit code, stdout, stderr)."""
    result = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True, timeout=timeout)
    return result.returncode, result.stdout, result.stderr


def inner(*cmd, target="exercises", opts=()):
    return tool("exec", "--target", target, *opts, "--", *cmd)


def main():
    # Tool behavior when Docker is missing: a clear message and a code that is not 0.
    env = dict(os.environ, PATH=tempfile.gettempdir() + os.pathsep + "/nonexistent")
    nodocker = subprocess.run([sys.executable, SCRIPT, "build"], capture_output=True, text=True, env=env)
    check("missing docker program: exit 3 and a message",
          nodocker.returncode == 3 and "docker" in nodocker.stderr, nodocker.stderr)

    # 1. Both targets build.
    for target in container.TARGETS:
        code, out, err = tool("build", "--target", target)
        check(f"build target {target}", code == 0, err[-500:])
        if code == 0:
            print("     " + err.strip().splitlines()[-1])
    if failures:
        return

    # Parallel builds of an existing image do not rebuild and do not fail.
    results = []
    threads = [threading.Thread(target=lambda: results.append(tool("build"))) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    check("three parallel builds: all exit 0, none rebuilds",
          all(r[0] == 0 and "up to date" in r[2] for r in results), str(results))

    # 2. Not root. Pinned versions.
    code, out, err = inner("id", "-u")
    check("user in the container is not root", code == 0 and out.strip() not in ("", "0"), out + err)
    code, out, err = inner("duckdb", "--version")
    check(f"duckdb program is {DUCKDB_CLI}", code == 0 and out.startswith(DUCKDB_CLI), out + err)
    code, out, err = inner("python3", "-c", "import duckdb; print(duckdb.__version__)")
    check(f"duckdb Python package is {DUCKDB_PY}", code == 0 and out.strip() == DUCKDB_PY, out + err)
    code, out, err = inner("python3", "-c", "import nbformat, nbclient, ipykernel, jupyterlab, pandas; print('ok')")
    check("notebook packages import", code == 0 and out.strip() == "ok", out + err)
    code, out, err = inner("sh", "-c", "pandoc --version | head -1; python3 -c 'import weasyprint; print(weasyprint.__version__)'; "
                           "pdftotext -v 2>&1 | head -1; fc-list | grep -c DejaVu", target="book")
    check("book target has pandoc, WeasyPrint, pdftotext and DejaVu fonts",
          code == 0 and "pandoc" in out and out.strip().splitlines()[-1] != "0", out + err)

    # 3. Lesson checks pass with no network.
    code, out, err = inner("python3", "exercises/test_load.py")
    check("exec test_load.py (no network)", code == 0 and "all checks passed" in out, out[-300:] + err[-300:])
    code, out, err = inner("python3", "exercises/run.py", "05")
    check("exec run.py 05 (no network)", code == 0, out[-500:] + err[-500:])

    # 4. The exit code of the inner command is the exit code.
    code, out, err = inner("python3", "-c", "raise SystemExit(7)")
    check("failing inner command gives exit code 7", code == 7, str(code))

    # 5. A change in /work/fuzzy stays there, and fuzzy-reset restores it.
    readme = os.path.join(REPO, "README.md")
    with open(readme, "rb") as f:
        before = f.read()
    script = ("echo 'CHANGED IN CONTAINER' >> README.md && grep -c 'CHANGED IN CONTAINER' README.md && "
              "fuzzy-reset >/dev/null && ! grep -q 'CHANGED IN CONTAINER' README.md && echo restored")
    code, out, err = inner("sh", "-c", script)
    check("change in /work/fuzzy is undone by fuzzy-reset", code == 0 and out.split() == ["1", "restored"], out + err)
    with open(readme, "rb") as f:
        after = f.read()
    check("the checkout on the host did not change", before == after)
    code, out, err = inner("sh", "-c", "touch /opt/fuzzy/new.txt")
    check("the mount at /opt/fuzzy is read-only", code != 0 and not os.path.exists(os.path.join(REPO, "new.txt")), out + err)
    code, out, err = inner("sh", "-c", "pwd; ls -d .git .venv _build 2>&1 | wc -l; ls -d .git 2>/dev/null | wc -l")
    check("working copy is /work/fuzzy and has no .git", code == 0 and out.split()[0] == "/work/fuzzy" and out.split()[-1] == "0", out + err)

    # --out: files belong to the host user, who can read and delete them.
    with tempfile.TemporaryDirectory() as tmp:
        outdir = os.path.join(tmp, "out")
        code, out, err = inner("sh", "-c", "mkdir /out/sub && echo hello > /out/sub/a.txt", opts=("--out", outdir))
        path = os.path.join(outdir, "sub", "a.txt")
        ok = code == 0 and os.path.isfile(path) and open(path).read() == "hello\n"
        if ok and hasattr(os, "getuid"):
            ok = os.stat(path).st_uid == os.getuid()
        check("--out files are readable and owned by the host user", ok, out + err)
        # tempfile cleans up at the end: that is the delete check.

    # Another user id can read the read-only mount and write /work (the host uid may differ from reader).
    code, out, err = inner("sh", "-c", "touch /work/fuzzy/probe && python3 exercises/test_load.py | tail -1", opts=("--user", "54321:54321"))
    check("any user id can read the mount and write the copy", code == 0 and "all checks passed" in out, out + err)

    # 7. No network by default; with --network the interface exists.
    probe = ("import socket,sys\ns=socket.socket(); s.settimeout(5)\n"
             "try:\n s.connect(('1.1.1.1',53)); print('connected')\nexcept OSError as e: print('blocked')\n")
    code, out, err = inner("python3", "-c", probe)
    check("a network call fails without --network", code == 0 and out.strip() == "blocked", out + err)

    # 6. The image alone, with no mount, runs the load test.
    tag = container.image_tag("exercises")
    done = subprocess.run(["docker", "run", "--rm", "--network", "none", tag, "python3", "exercises/test_load.py"],
                          capture_output=True, text=True)
    check("image alone (no mount) runs test_load.py", done.returncode == 0 and "all checks passed" in done.stdout,
          done.stdout[-300:] + done.stderr[-300:])


if __name__ == "__main__":
    main()
    if failures:
        print(f"\n{len(failures)} check(s) failed: " + "; ".join(failures))
        sys.exit(1)
    print("\nall checks passed")
