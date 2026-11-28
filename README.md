# KytyZAR

Windows GUI for packing, extracting, and verifying ZArchive (`.zar`) game dumps for [KytyPS5](https://github.com/KytyPS5/KytyPS5) and other ZArchive-compatible emulators.

Uses the official [Exzap/ZArchive](https://github.com/Exzap/ZArchive) binary under the hood.

## Features
- Pack decrypted PS4/PS5 game folders into single `.zar` archives with batch queue support
- Extract `.zar` archives back to folders
- Pre-pack inspection for `eboot.bin` (ELF vs encrypted SELF), `param.json` / `param.sfo`, Title ID, and `icon0.png`
- Full SHA-256 footer integrity verification before extraction or after packing
- Live progress, speed, ETA, CPU priority control, and EN/TR UI

## Usage
1. Download `KytyZAR-Windows.zip` from [Releases](../../releases) and extract it.
2. Run `KytyZAR.exe`.

## Build from source
Place `zarchive.exe` (built from [Exzap/ZArchive](https://github.com/Exzap/ZArchive)) inside `bin/zarchive.exe`, then:

```bash
pip install -r requirements.txt pyinstaller
python main.py --self-test
pyinstaller --noconfirm --onedir --windowed --add-data "ui;ui" --add-data "bin;bin" --collect-all webview --collect-all pythonnet --collect-all clr_loader --name "KytyZAR" main.py
```

## Credits
- [Exzap/ZArchive](https://github.com/Exzap/ZArchive) for the ZArchive format and CLI encoder/decoder.
