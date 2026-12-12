#!/bin/bash
# Install FFmpeg static binary for Render.com

set -e

echo "🔧 Installing FFmpeg static binary..."

# Create bin directory
mkdir -p bin

# Download FFmpeg static build (Linux x64)
FFMPEG_URL="https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz"

echo "📥 Downloading FFmpeg..."
curl -L $FFMPEG_URL -o /tmp/ffmpeg.tar.xz

echo "📦 Extracting..."
tar -xf /tmp/ffmpeg.tar.xz -C /tmp

# Find the extracted directory (name includes version)
FFMPEG_DIR=$(find /tmp -maxdepth 1 -name "ffmpeg-*-amd64-static" -type d | head -1)

echo "📂 Found: $FFMPEG_DIR"

# Copy binaries
cp "$FFMPEG_DIR/ffmpeg" bin/
cp "$FFMPEG_DIR/ffprobe" bin/

# Make executable
chmod +x bin/ffmpeg
chmod +x bin/ffprobe

# Cleanup
rm -rf /tmp/ffmpeg.tar.xz "$FFMPEG_DIR"

echo "✅ FFmpeg installed successfully!"
echo "📍 Location: $(pwd)/bin/ffmpeg"

# Test
./bin/ffmpeg -version | head -1
