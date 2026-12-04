"""The one command (#32): from an edited data file to a current dossier.

`python3 tools/dossier.py` regenerates the synthetic cohorts, solves the IPI thresholds, stamps the data files'
provenance, checks the Protocol's parameters against the code, writes the figures, tables and charts, then renders every .md and the print PDF. It stops at the first
step that fails, and ends by listing the files that changed. Where Quarto is not installed, it runs itself in the
newest local `sandbox-quarto-repo` image, which carries Quarto, its fonts and the house style (#40).
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SANDBOX = "sandbox-quarto-repo"
MISSING = (f"python3 tools/dossier.py needs Quarto, or Docker with a {SANDBOX} image: neither is on this "
           "machine, so nothing was run.")
STEP_NAMES = ["cohorts", "thresholds", "provenance", "parameters", "figures", "render"]


def _render():
    return subprocess.run(["quarto", "render"], cwd=ROOT).returncode


def steps():
    from tools import benchmark, parameters, provenance, results, synthesise
    return list(zip(STEP_NAMES, [lambda: synthesise.main([]), lambda: benchmark.main([]), lambda: provenance.main([]),
                                 lambda: parameters.main([]), lambda: results.main([]), _render]))


def changed_files():
    out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
    return [line[3:] for line in out.splitlines() if line.strip()]


def run(planned, changed=changed_files):
    for name, step in planned:
        print(f"== {name}")
        if step() != 0:
            print(f"step '{name}' failed: nothing after it ran")
            return 1
    files = changed()
    for path in files:
        print(f"changed: {path}")
    if not files:
        print("nothing changed")
    return 0


def sandbox_image(listing):
    """The newest `sandbox-quarto-repo:vN` in `docker images` output, or None."""
    versions = [int(m.group(1)) for line in listing.splitlines()
                if (m := re.fullmatch(rf"{SANDBOX}:v(\d+)", line.strip()))]
    return f"{SANDBOX}:v{max(versions)}" if versions else None


def docker_command(image, root, uid, gid):
    return ["docker", "run", "--rm", "--network", "none", "--user", f"{uid}:{gid}",
            "-e", "HOME=/tmp",
            "-v", f"{root}:/work", "-w", "/work", "--entrypoint", "python3", image, "tools/dossier.py"]


def docker_images():
    if not shutil.which("docker"):
        return ""
    return subprocess.run(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"],
                          capture_output=True, text=True).stdout


def in_docker(command):
    return subprocess.run(command).returncode


def main():
    if shutil.which("quarto"):
        return run(steps())
    image = sandbox_image(docker_images())
    if image is None:
        print(MISSING)
        return 1
    print(f"quarto is not installed here: running in {image}")
    return in_docker(docker_command(image, ROOT, os.getuid(), os.getgid()))


if __name__ == "__main__":
    sys.exit(main())
