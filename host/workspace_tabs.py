#!/usr/bin/env python3
import json
import struct
import subprocess
import sys
import time

TIMEOUT = 2


def hyprctl(*args):
    return subprocess.run(["hyprctl", *args], capture_output=True, text=True, check=True).stdout


def wait_for(markers):
    """Return {marker: client} once Hyprland shows every marker in a window title."""
    deadline = time.monotonic() + TIMEOUT
    while True:
        clients = json.loads(hyprctl("clients", "-j"))
        found = {m: c for m in markers for c in clients if c["title"].startswith(m)}
        if len(found) == len(markers):
            return found
        if time.monotonic() > deadline:
            sys.exit("Timed out waiting for the window titles")
        time.sleep(0.005)


def lua(code):
    result = hyprctl("eval", code).strip()
    if result != "ok":
        sys.exit(result)


def move_next(workspace):
    """Move the next Firefox window to the workspace as it opens."""
    lua(f"""
        local opened
        opened = hl.on("window.open", function(window)
            if window.class ~= "firefox" then return end
            opened:remove()
            hl.dispatch(hl.dsp.window.move({{ workspace = {workspace}, window = window }}))
        end)
        hl.timer(function()
            if opened:is_active() then opened:remove() end
        end, {{ timeout = 3000, type = "oneshot" }})
    """)


def move(address, workspace):
    lua(f'hl.dispatch(hl.dsp.window.move({{ workspace = {workspace}, window = "address:{address}" }}))')


def focus(address):
    lua(f'hl.dispatch(hl.dsp.focus({{ window = "address:{address}" }}))')


def send(markers, source, workspace, only_tab):
    """Move the source window if that is all it takes, otherwise say what Firefox has to do."""
    windows = wait_for(markers)
    if windows[source]["workspace"].get("id") == workspace:
        return {}

    targets = [
        (client["focusHistoryID"], marker, client["address"])
        for marker, client in windows.items()
        if client["workspace"].get("id") == workspace
    ]
    if targets:
        _, marker, address = min(targets)
        return {"target": {"marker": marker, "address": address}}

    if only_tab:
        move(windows[source]["address"], workspace)
        return {}

    move_next(workspace)
    return {"openWindow": True}


ACTIONS = {"send": send, "focus": focus}

length = struct.unpack("=I", sys.stdin.buffer.read(4))[0]
request = json.loads(sys.stdin.buffer.read(length))
response = json.dumps(ACTIONS[request.pop("action")](**request)).encode()
sys.stdout.buffer.write(struct.pack("=I", len(response)) + response)
