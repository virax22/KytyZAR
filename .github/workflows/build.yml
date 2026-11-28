name: Build KytyZAR

on:
  push:
    branches: [ "main" ]
    tags: [ "v*" ]
  workflow_dispatch:

permissions:
  contents: write

jobs:
  build-windows:
    runs-on: windows-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install Python dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt pyinstaller pillow

      - name: Generate icon
        run: python scripts/make_icon.py

      - name: Build Exzap/ZArchive
        shell: pwsh
        run: |
          & "$env:VCPKG_INSTALLATION_ROOT\vcpkg.exe" install zstd:x64-windows-static
          git clone --depth 1 https://github.com/Exzap/ZArchive.git zarchive_src
          cmake -S zarchive_src -B zarchive_build `
            -DCMAKE_TOOLCHAIN_FILE="$env:VCPKG_INSTALLATION_ROOT/scripts/buildsystems/vcpkg.cmake" `
            -DVCPKG_TARGET_TRIPLET=x64-windows-static `
            -DCMAKE_MSVC_RUNTIME_LIBRARY="MultiThreaded" `
            -DCMAKE_BUILD_TYPE=Release
          cmake --build zarchive_build --config Release --parallel
          New-Item -ItemType Directory -Force -Path "bin" | Out-Null
          $zexe = Get-ChildItem -Path "zarchive_build" -Recurse -Filter "zarchive.exe" | Select-Object -First 1
          if (-not $zexe) { throw "zarchive.exe not found after build" }
          Copy-Item $zexe.FullName -Destination "bin/zarchive.exe" -Force

      - name: Run self-test (pack -> SHA-256 -> extract)
        run: python main.py --self-test

      - name: Build KytyZAR
        run: pyinstaller --noconfirm --onedir --windowed --icon "assets/icon.ico" --add-data "ui;ui" --add-data "bin;bin" --collect-all webview --collect-all pythonnet --collect-all clr_loader --name "KytyZAR" main.py

      - name: Package ZIP
        shell: pwsh
        run: Compress-Archive -Path "dist/KytyZAR" -DestinationPath "KytyZAR-Windows.zip" -Force

      - name: Upload Artifact
        uses: actions/upload-artifact@v4
        with:
          name: KytyZAR-Windows
          path: KytyZAR-Windows.zip

      - name: Publish GitHub Release
        if: startsWith(github.ref, 'refs/tags/v')
        uses: softprops/action-gh-release@v2
        with:
          files: KytyZAR-Windows.zip
          generate_release_notes: true
