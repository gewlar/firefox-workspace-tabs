# Workspace Tabs

A Firefox extension that sends the current tab to a Firefox window on another Hyprland workspace.

Press `Alt+Shift+<n>` to send the active tab to workspace `n`:

- If a Firefox window is already on that workspace, the tab moves there and that window gets focus. When there are several, the most recently focused one is used.
- If the tab is the only one in its window, the whole window moves to the workspace.
- Otherwise the tab opens in a new window on that workspace.

## Requirements

- Firefox 140 or newer
- A Hyprland version with Lua `hyprctl eval` support
- Python 3

## Install

1. Register the native messaging host:

```bash
./install-host.sh
```

2. Load the extension. Open `about:debugging#/runtime/this-firefox`, click **Load Temporary Add-on…**, and select `extension/manifest.json`. A temporary add-on is removed when Firefox restarts.
