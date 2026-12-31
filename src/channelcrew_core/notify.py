"""Desktop notifications. Best effort: a missing notifier never stops the work."""

from __future__ import annotations

import os
import subprocess
import sys

from .safety import clean_text

# Text is passed as arguments or environment variables, never pasted into a script.
_MAC = "on run argv\ndisplay notification (item 2 of argv) with title (item 1 of argv)\nend run"
_WINDOWS = (
    "Add-Type -AssemblyName System.Windows.Forms, System.Drawing;"
    "$n = New-Object System.Windows.Forms.NotifyIcon;"
    "$n.Icon = [System.Drawing.SystemIcons]::Information; $n.Visible = $true;"
    "$n.ShowBalloonTip(8000, $env:CC_TITLE, $env:CC_BODY, 'Info');"
    "Start-Sleep -Seconds 8; $n.Dispose()"
)


def notify(title: str, body: str, urgent: bool = False) -> bool:
    """Show a notification. Returns False if it could not be sent."""
    title, body = clean_text(title, 100) or "ChannelCrew", clean_text(body, 900) or " "
    try:
        if sys.platform == "win32":
            subprocess.Popen(["powershell", "-NoProfile", "-NonInteractive", "-Command", _WINDOWS],
                             env={**os.environ, "CC_TITLE": title, "CC_BODY": body},
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             creationflags=subprocess.CREATE_NO_WINDOW)
            return True                 # started; stays up for a few seconds without holding us back
        if sys.platform == "darwin":
            cmd = ["osascript", "-e", _MAC, title, body]
        else:
            cmd = ["notify-send", "-u", "critical" if urgent else "normal", "--", title, body]
        return subprocess.run(cmd, timeout=5, check=False, stdin=subprocess.DEVNULL,
                              capture_output=True).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False
