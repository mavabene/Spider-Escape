"""Build, extract, and launch-test one portable Windows x64 candidate."""
import argparse
import hashlib
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from editions import EDITIONS, MEDIA, stage


def build(edition, output):
    if sys.platform != "win32" or sys.maxsize <= 2**32:
        raise SystemExit("Run with 64-bit Python on Windows.")
    output.mkdir(parents=True, exist_ok=True)
    name = f"Spider Escape {edition}"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        source = work / "src"
        stage(edition, source)
        data = []
        for item in source.iterdir():
            if item.suffix.lower() in MEDIA:
                data += ["--add-data", f"{item}{os.pathsep}."]
        subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--onedir",
            "--windowed", "--name", name, "--hidden-import", "edition",
            "--exclude-module", "phone_controls", *data, str(source / "__main__.py")],
            cwd=work, check=True)
        archive = Path(shutil.make_archive(str(work / f"{name} Windows x64"), "zip",
                                           work / "dist", name))
        verify = work / "unpacked"
        shutil.unpack_archive(archive, verify)
        subprocess.run([str(verify / name / (name + ".exe")), "--smoke-test"],
            env={**os.environ, "SDL_AUDIODRIVER":"dummy", "SDL_VIDEODRIVER":"dummy"},
            cwd=verify, timeout=45, check=True)
        import json
        report = json.loads((verify / "spider-smoke.json").read_text())
        assert report["edition"] == edition and report["menu"] and report["road_frames"] >= 3
        checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
        shutil.copy2(archive, output / archive.name)
        (output / (archive.name + ".sha256")).write_bytes(f"{checksum}  {archive.name}\n".encode())
        print(report, checksum)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("edition", choices=EDITIONS)
    parser.add_argument("--out", type=Path, default=Path("build/testing"))
    args = parser.parse_args()
    build(args.edition, args.out.resolve())
