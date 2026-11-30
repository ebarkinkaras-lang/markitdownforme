#!/usr/bin/env zsh
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
APP_DEST="${1:-$HOME/Desktop/MarkItDown.app}"
PORT="${MARKITDOWN_PORT:-8765}"

mkdir -p "$APP_DEST/Contents/MacOS" "$APP_DEST/Contents/Resources"

if [ -f "$PROJECT_DIR/assets/AppIcon.icns" ]; then
    cp "$PROJECT_DIR/assets/AppIcon.icns" "$APP_DEST/Contents/Resources/AppIcon.icns"
fi

cat > "$APP_DEST/Contents/Info.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>MarkItDown</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>CFBundleIdentifier</key>
    <string>com.markitdownforme.app</string>
    <key>CFBundleName</key>
    <string>MarkItDown</string>
    <key>CFBundleDisplayName</key>
    <string>MarkItDown</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>0.1.9</string>
    <key>LSUIElement</key>
    <true/>
</dict>
</plist>
EOF

cat > "$APP_DEST/Contents/MacOS/MarkItDown" <<EOF
#!/bin/zsh
export PATH="\$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:\$PATH"
PROJECT_DIR="$PROJECT_DIR"
PORT=$PORT

cd "\$PROJECT_DIR" || exit 1

if ! /usr/sbin/lsof -i :\$PORT >/dev/null 2>&1; then
    nohup "\$PROJECT_DIR/.venv/bin/python" "\$PROJECT_DIR/webapp.py" >/tmp/markitdown-web.log 2>&1 &
fi

for i in {1..20}; do
    if /usr/bin/curl -s "http://127.0.0.1:\$PORT" >/dev/null 2>&1; then
        break
    fi
    sleep 0.3
done

/usr/bin/open "http://127.0.0.1:\$PORT/"
EOF

chmod +x "$APP_DEST/Contents/MacOS/MarkItDown"
echo "macOS kısayolu oluşturuldu: $APP_DEST"
