from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
ORIGINAL = ROOT / "Spanish_Racing_Mac_Builder" / "Original_Game_Files"
EDITIONS = {"Original": (ORIGINAL / "p6.py", ORIGINAL),
            "2.0.3": (ROOT / "Trial/game.py", ROOT / "Finalp6")}
MEDIA = (".png", ".mp3", ".ttf", ".otf", ".jpg")


def stage(edition, folder):
    source, assets = EDITIONS[edition]
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, folder / "edition.py")
    if edition == "2.0.3":
        shutil.copyfile(source.with_name("rules.py"), folder / "rules.py")
    for item in assets.iterdir():
        if item.suffix.lower() in MEDIA:
            shutil.copyfile(item, folder / item.name)
    shutil.copyfile(ROOT / "Platforms/smoke.py", folder / "smoke.py")
    (folder / "__main__.py").write_text(
        "import sys\nfrom pathlib import Path\n"
        "sys.path.insert(0, str(Path(__file__).resolve().parent))\n"
        "if '--smoke-test' in sys.argv:\n"
        f"    from smoke import install\n    install({edition!r})\n"
        "import runpy\nrunpy.run_module('edition', run_name='__main__')\n")
