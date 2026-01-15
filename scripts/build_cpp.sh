#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
CPP_DIR="$PROJECT_ROOT/cpp"
BUILD_DIR="$CPP_DIR/build"

echo "Building C++ ABC Algorithm..."

mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

cmake .. -DCMAKE_BUILD_TYPE=Release
cmake --build . --config Release -j$(nproc 2>/dev/null || echo 4)

if [ -f "$BUILD_DIR/abc_cli" ] || [ -f "$BUILD_DIR/Release/abc_cli.exe" ]; then
    echo "Build successful!"
    echo "Executable: $BUILD_DIR/abc_cli"
else
    echo "Build failed!"
    exit 1
fi

echo "Testing executable..."
"$BUILD_DIR/abc_cli" --help || "$BUILD_DIR/Release/abc_cli.exe" --help

echo "Done!"
