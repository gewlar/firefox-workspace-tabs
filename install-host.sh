#!/usr/bin/env bash
set -euo pipefail

host="$(cd "$(dirname "$0")" && pwd)/host/workspace_tabs.py"
dir="$HOME/.mozilla/native-messaging-hosts"

mkdir -p "$dir"
cat > "$dir/workspace_tabs.json" <<EOF
{
  "name": "workspace_tabs",
  "description": "Finds and moves Firefox windows on Hyprland",
  "path": "$host",
  "type": "stdio",
  "allowed_extensions": ["workspace-tabs@ateon.ch"]
}
EOF
echo "Installed $dir/workspace_tabs.json"
