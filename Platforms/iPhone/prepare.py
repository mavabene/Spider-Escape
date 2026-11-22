"""Prepare a self-contained Xcode project from the exact sources for one edition."""
import argparse
import hashlib
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from editions import EDITIONS, stage

TEMPLATE = "https://github.com/seekerluke/pygame-ios-templates/releases/download/v0.0.3/pygame-ios-template-2.5.6.zip"
SHA256 = "09ec4989a4e191c2bf08f2a67cd01acb62919922a1de2c85d59b13264e3cdcf5"


def prepare(edition, output, archive):
    if output.exists():
        raise SystemExit(f"Choose a new project folder to preserve signing settings in {output}")
    output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp)
        if archive is None:
            archive = work / "runtime.zip"
            subprocess.run(["curl", "-fL", "--retry", "3", "-o", str(archive), TEMPLATE], check=True)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA256:
            raise SystemExit("The iOS template checksum differs from the pinned release.")
        project = work / "project"
        subprocess.run(["unzip", "-qo", str(archive.resolve()), "-d", str(project)], check=True)
        app = project / "pygame-ios"
        module = app / "app/pygame-ios"
        stage(edition, module)
        shutil.copyfile(Path(__file__).with_name("phone_controls.py"), module / "phone_controls.py")
        info = app / "pygame-ios-Info.plist"
        with info.open("rb") as file:
            settings = plistlib.load(file)
        settings.update(CFBundleDisplayName=f"Spider Escape {edition}",
            CFBundleShortVersionString="1.0" if edition == "Original" else edition,
            UISupportedInterfaceOrientations=["UIInterfaceOrientationLandscapeLeft",
                                               "UIInterfaceOrientationLandscapeRight"],
            UIStatusBarHidden=True, UIViewControllerBasedStatusBarAppearance=False)
        with info.open("wb") as file:
            plistlib.dump(settings, file)
        pbx = project / "pygame-ios.xcodeproj/project.pbxproj"
        bundle_id = "com.mavabene.spiderescape." + ("original" if edition == "Original" else "v203")
        pbx.write_text(pbx.read_text().replace("com.example.pygame-ios", bundle_id)
                       .replace('\\"$EXPANDED_CODE_SIGN_IDENTITY\\"', '\\"${EXPANDED_CODE_SIGN_IDENTITY:--}\\"')
                       .replace('TARGETED_DEVICE_FAMILY = "1,2";', 'TARGETED_DEVICE_FAMILY = 1;'))
        project.rename(output)
    print(output / "pygame-ios.xcodeproj")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("edition", choices=EDITIONS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--template", type=Path)
    args = parser.parse_args()
    prepare(args.edition, args.output.resolve(), args.template)
