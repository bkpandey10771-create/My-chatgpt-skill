#!/usr/bin/env bash
set -euo pipefail

VERSION="5.3.0"
ARCHIVE="blender-${VERSION}-linux-x64.tar.xz"
URL="https://download.blender.org/release/Blender5.3/${ARCHIVE}"
INSTALL_ROOT="$HOME/apps"
INSTALL_DIR="$INSTALL_ROOT/blender-${VERSION}-linux-x64"

sudo apt-get update
sudo apt-get install -y libsm6 libxrender1 libxext6 libegl1 libgl1
mkdir -p "$INSTALL_ROOT"
cd /tmp
wget -c -O "$ARCHIVE" "$URL"
tar -xf "$ARCHIVE" -C "$INSTALL_ROOT"
"$INSTALL_DIR/blender" --version
"$INSTALL_DIR/blender" -b --factory-startup --python-expr "import bpy; print('BLENDER_TEST_OK', bpy.app.version_string)"
