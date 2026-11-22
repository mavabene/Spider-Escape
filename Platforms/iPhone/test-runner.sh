#!/bin/bash
# Compile for hardware and launch the simulator build through its real menu.
set -euo pipefail
edition=${1:?Pass Original or 2.0.3}
out="$PWD/build/testing"
project="$PWD/build/phone-$edition"
mkdir -p "$out"
python3 Platforms/iPhone/prepare.py "$edition" "$project"
config=(-project "$project/pygame-ios.xcodeproj" -scheme pygame-ios -configuration Debug)
device=$(xcrun simctl list devices available -j | python3 -c '
import json, sys
devices = json.load(sys.stdin)["devices"]
for runtime, models in reversed(list(devices.items())):
    for model in models:
        if ".iOS-" in runtime and model["name"].startswith("iPhone"):
            print(model["udid"])
            sys.exit()
sys.exit("No iPhone simulator installed")')
xcrun simctl boot "$device" || xcrun simctl bootstatus "$device" -b
xcodebuild "${config[@]}" -destination "id=$device" -derivedDataPath build/simulator build > build/simulator.log || { tail -100 build/simulator.log; exit 1; }
app="$PWD/build/simulator/Build/Products/Debug-iphonesimulator/pygame-ios.app"
bundle=$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$app/Info.plist")
xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" "$app"
xcrun simctl launch --stdout="$PWD/build/app.stdout" --stderr="$PWD/build/app.stderr" "$device" "$bundle" --smoke-test
data=$(xcrun simctl get_app_container "$device" "$bundle" data)
for ((i=0;i<60;i++)); do
    [[ -s "$data/Documents/spider-smoke.json" ]] && break
    sleep 1
done
if [[ ! -s "$data/Documents/spider-smoke.json" ]]; then
    cat build/app.stdout build/app.stderr
    xcrun simctl spawn "$device" log show --style compact --last 2m --predicate 'process == "pygame-ios"' | tail -150
    exit 1
fi
python3 -c 'import json,sys; r=json.load(open(sys.argv[1])); print(r); assert r["edition"]==sys.argv[2] and r["menu"] and r["road_frames"]>=3' "$data/Documents/spider-smoke.json" "$edition"
xcodebuild "${config[@]}" -destination 'generic/platform=iOS' -derivedDataPath build/device CODE_SIGNING_ALLOWED=NO 'CODESIGNING_FOLDER_PATH=$(TARGET_BUILD_DIR)/$(WRAPPER_NAME)' build > build/device.log || { tail -100 build/device.log; exit 1; }
ditto -c -k --keepParent "$app" "$out/Spider Escape $edition iPhone Simulator.zip"
ditto -c -k --keepParent build/device/Build/Products/Debug-iphoneos/pygame-ios.app "$out/Spider Escape $edition iPhone unsigned.zip"
(cd "$out" && for archive in *.zip; do shasum -a 256 "$archive" > "$archive.sha256"; done)
