# Spider Escape test candidates

Start with **2.0.3 solo on iPhone**. Both editions use their desktop game sources and original media. The iPhone editions have separate app IDs so both can stay installed. Windows 2.0.3 also supports the existing shared-keyboard two-player mode.

## Play on your iPhone

1. Extract the **iPhone Xcode project** ZIP for your edition onto your Mac. Open the enclosed `pygame-ios.xcodeproj`.
2. In Xcode, select the blue project, then the **pygame-ios** app target. Under **Signing & Capabilities**, select your Personal Team with automatic signing enabled. Add your Apple Account in Xcode Settings if needed.
3. Connect and unlock your iPhone, trust the Mac when prompted, and select the phone in Xcode’s run destination menu. Enable Developer Mode on the phone if Xcode requests it. Press **Run**.
4. Hold the phone in landscape and tap **Start**. The lower-left pad steers in eight directions. On 2.0.3, tap **Fire** for a charged zap or hold it for flame. Type quiz answers using the on-screen letters and tap **OK**. On 2.0.3 you can toggle the quiz and change the car color before starting.

The Xcode project includes its runtime and artwork. The simulator ZIP runs on an iPhone simulator. The unsigned hardware ZIP verifies the device compilation. Xcode signs the device installation using your team. A Personal Team installation needs periodic renewal.

## Windows

Extract the entire **Windows x64** ZIP, then open the Spider Escape executable inside. Keep the executable beside its `_internal` folder. Use the keyboard or click Start. Version 2.0.3 saves scores under `%LOCALAPPDATA%\Spider Escape`.

## Build and reproduce

From the repository root on macOS, run `python3 Platforms/iPhone/prepare.py 2.0.3 build/phone-2.0.3`. Substitute `Original` and a new output folder for the earlier edition. The generator verifies the pinned [Pygame iOS template](https://github.com/seekerluke/pygame-ios-templates/releases/tag/v0.0.3). An existing project is preserved so local signing changes survive.

On Windows with x64 Python 3.11, install `pygame==2.6.1` and `pyinstaller==6.16.0`, then run `python Platforms/Windows/build.py 2.0.3` or substitute `Original`. Output goes to `build/testing`.

Pushing the testing branch runs the four builds. Each Windows job extracts and launches its packaged executable. Each iPhone job launches the simulator app, enters gameplay, and compiles for a physical device. Each records a successful menu-to-road transition. CI artifacts include checksums. Keep candidates in the shared iCloud Testing folder with their source commit and run number.

## Play-test before release

- On the physical phone, check both landscape directions, steering near each edge, sound, quiz entry, and retry after a collision. In 2.0.3, steer and fire together, check a charged shot and a flame pickup, then relaunch to verify the solo high score.
- On a Windows PC, check both editions with audio and keyboard input. In 2.0.3 also play a two-player round and confirm the two-player score persists separately.
- Record the edition, device, and result against the candidate checksum. After approval, promote the tested Windows ZIP to Distribution. A wider iPhone release needs a distribution-signed build and testing of that signed build.
