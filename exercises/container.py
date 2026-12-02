#!/usr/bin/env python3
"""Build the course image and run commands in it.

Run me when: you want to run an example, a case or a check in the container (the reference environment).

    python3 exercises/container.py build [--target exercises|book]
    python3 exercises/container.py exec [--target T] [--network] [--port N] [--out DIR] -- CMD...
    python3 exercises/container.py shell [--target T] [--network]

`exec` mounts this checkout read-only over /opt/fuzzy in a new container. The container copies it to
/work/fuzzy, runs CMD there and is removed at the end. The exit code is the exit code of CMD.
There is no network unless you give --network (or --port, which needs one).

The image tag comes from a hash of docker/ and the requirements files, so worktrees with the same
inputs share one image. A lock makes parallel builds safe: the second caller waits, then finds the image.

On Linux and macOS the container runs with your user id, so files written to --out DIR belong to you.
Exit codes of this tool: 3 Docker program missing, 4 Docker daemon does not answer, 5 build failed.
Otherwise the exit code is the one of the command in the container (125 to 127 come from Docker itself).
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TARGETS = ("exercises", "book")
IMAGE_NAME = "fuzzy-container"
EXIT_NO_DOCKER = 3
EXIT_NO_DAEMON = 4
EXIT_BUILD_FAILED = 5


def fail(message, code):
    print(f"container.py: {message}", file=sys.stderr)
    sys.exit(code)


def check_docker():
    """Exit with a clear message when Docker is missing or the daemon does not answer."""
    if shutil.which("docker") is None:
        fail("the 'docker' program is not on PATH. Install Docker and try again.", EXIT_NO_DOCKER)
    try:
        result = subprocess.run(
            ["docker", "info", "--format", "{{.ServerVersion}}"],
            capture_output=True, text=True, timeout=60,
        )
    except subprocess.TimeoutExpired:
        fail("the Docker daemon did not answer within 60 seconds. Start Docker and try again.", EXIT_NO_DAEMON)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip().splitlines()
        fail("the Docker daemon does not answer. Start Docker and try again."
             + (f" ({detail[-1]})" if detail else ""), EXIT_NO_DAEMON)


def input_files():
    """Return the build input files (docker/ and the requirements files), sorted, as relative paths."""
    found = []
    for base in ("docker", os.path.join("exercises", "env")):
        for folder, dirs, files in os.walk(os.path.join(REPO, base)):
            dirs[:] = sorted(d for d in dirs if d != "__pycache__")
            for name in files:
                rel = os.path.relpath(os.path.join(folder, name), REPO).replace(os.sep, "/")
                if base == "docker" or name.startswith("requirements"):
                    found.append(rel)
    return sorted(found)


def input_hash():
    digest = hashlib.sha256()
    for rel in input_files():
        with open(os.path.join(REPO, rel), "rb") as f:
            data = f.read().replace(b"\r\n", b"\n")
        digest.update(rel.encode() + b"\0" + hashlib.sha256(data).hexdigest().encode() + b"\n")
    return digest.hexdigest()[:12]


def image_tag(target):
    return f"{IMAGE_NAME}:{target}-{input_hash()}"


def image_exists(tag):
    result = subprocess.run(["docker", "image", "inspect", tag], capture_output=True)
    return result.returncode == 0


@contextmanager
def build_lock(tag):
    """Hold an exclusive lock for this tag, across processes and worktrees."""
    name = "fuzzy-container-" + tag.replace(":", "-") + ".lock"
    handle = open(os.path.join(tempfile.gettempdir(), name), "a+")
    try:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            while True:
                try:
                    msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
                    break
                except OSError:
                    time.sleep(1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        yield
    finally:
        handle.close()  # closing releases the lock


def build(target, quiet=False):
    """Build the image of a target if it is not there. Return its tag."""
    check_docker()
    tag = image_tag(target)
    if image_exists(tag):
        print(f"image {tag} is up to date (no build)", file=sys.stderr)
        return tag
    with build_lock(tag):
        if image_exists(tag):  # another process built it while we waited
            print(f"image {tag} is up to date (built by another process)", file=sys.stderr)
            return tag
        print(f"building {tag} ...", file=sys.stderr, flush=True)
        command = ["docker", "build", "-f", os.path.join(REPO, "docker", "Dockerfile"),
                   "--target", target, "-t", tag, REPO]
        if quiet:
            command.insert(2, "-q")
        started = time.time()
        if subprocess.run(command, stdout=subprocess.DEVNULL if quiet else sys.stderr).returncode != 0:
            fail(f"the build of {tag} failed.", EXIT_BUILD_FAILED)
        print(f"built {tag} in {time.time() - started:.0f} s", file=sys.stderr)
    return tag


def run_args(tag, network, port, out, user, interactive):
    """Return the 'docker run' command up to the image tag."""
    cmd = ["docker", "run", "--rm"]
    if interactive:
        cmd += ["-it"]
    elif sys.stdin.isatty() and sys.stdout.isatty():
        cmd += ["-it"]
    cmd += ["--network", "bridge" if (network or port) else "none"]
    if user is None and hasattr(os, "getuid") and os.getuid() != 0:
        user = f"{os.getuid()}:{os.getgid()}"
    if user:
        cmd += ["--user", user]
    cmd += ["--mount", f"type=bind,src={REPO},dst=/opt/fuzzy,readonly"]
    if out:
        out = os.path.abspath(out)
        os.makedirs(out, exist_ok=True)  # made by you, so you own it
        cmd += ["--mount", f"type=bind,src={out},dst=/out"]
    if port:
        cmd += ["-p", f"127.0.0.1:{port}:{port}"]
    return cmd + [tag]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="build an image if it is not there")
    p_build.add_argument("--target", choices=TARGETS, default="exercises")

    for name in ("exec", "shell"):
        p = sub.add_parser(name, help="run a command" if name == "exec" else "start an interactive shell")
        p.add_argument("--target", choices=TARGETS, default="exercises")
        p.add_argument("--network", action="store_true", help="give the container a network")
        p.add_argument("--port", type=int, help="publish this port to 127.0.0.1 only (implies --network)")
        p.add_argument("--user", help="UID:GID to run as (default: your user id)")
        if name == "exec":
            p.add_argument("--out", help="host folder to mount writable at /out")
            p.add_argument("cmd", nargs=argparse.REMAINDER, help="-- CMD...")

    args = parser.parse_args(argv)
    if args.command == "build":
        build(args.target)
        return 0

    tag = build(args.target)
    if args.command == "shell":
        cmd = run_args(tag, args.network, args.port, None, args.user, True) + ["bash"]
    else:
        inner = args.cmd[1:] if args.cmd[:1] == ["--"] else args.cmd
        if not inner:
            parser.error("exec needs a command after --")
        cmd = run_args(tag, args.network, args.port, args.out, args.user, False) + inner
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
