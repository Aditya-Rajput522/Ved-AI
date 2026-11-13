import logging
import subprocess
import os
import shutil
import time
import shlex
import tkinter as tk
from tkinter import messagebox
from pathlib import Path
from datetime import datetime

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.15
except ImportError:
    pyautogui = None

try:
    import pyperclip
except ImportError:
    pyperclip = None

try:
    import win32gui
except ImportError:
    win32gui = None

try:
    from pywinauto import Desktop
except ImportError:
    Desktop = None

try:
    from mcp.server.mcpserver import MCPServer
    mcp = MCPServer("Ved-AI Desktop Control Engine")
except ImportError:
    class _DummyMCP:
        def tool(self):
            return lambda func: func
    mcp = _DummyMCP()

ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = ROOT / "logs"
SCREEN_DIR = Path.home() / "Ved-AI" / "Screenshots"
STOP_FILE = LOG_DIR / "VED_AI_EMERGENCY_STOP"

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(LOG_DIR / "desktop_engine.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

APP_ALLOWLIST = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "explorer": "explorer.exe",
    "paint": "mspaint.exe",
    "settings": "ms-settings:",
    "chrome": "chrome.exe",
}

APP_PATH_CANDIDATES = {
    "chrome": (
        Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("PROGRAMFILES", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Google/Chrome/Application/chrome.exe",
    ),
}

APP_ALIASES = {
    "notepad.exe": "notepad",
    "calc.exe": "calculator",
    "calculator.exe": "calculator",
    "explorer.exe": "explorer",
    "mspaint.exe": "paint",
    "paint.exe": "paint",
    "chrome.exe": "chrome",
    "ms-settings:": "settings",
}

_APPROVED_ROOTS = tuple(
    Path(os.path.expandvars(value)).resolve()
    for value in os.environ.get(
        "VED_AI_APPROVED_PATHS",
        ";".join(str(p) for p in (
            ROOT,
            Path.home() / "Desktop",
            Path.home() / "Documents",
            Path.home() / "Downloads",
        )),
    ).split(";") if value.strip()
)

KEY_ALLOWLIST = {
    "enter", "tab", "esc", "space", "backspace", "delete",
    "up", "down", "left", "right", "home", "end",
    "pageup", "pagedown", "f1", "f2", "f5",
    "ctrl+a", "ctrl+c", "ctrl+v", "ctrl+x", "ctrl+s",
    "ctrl+z", "ctrl+y", "ctrl+f", "ctrl+p",
    "alt+tab", "alt+f4", "ctrl+shift+esc",
}

def check_stop():
    if STOP_FILE.exists():
        raise RuntimeError("VED-AI EMERGENCY STOP IS ACTIVE.")


def ensure_runtime_dirs():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    SCREEN_DIR.mkdir(parents=True, exist_ok=True)

def approve(title, detail):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        return messagebox.askyesno(
            title, detail + "\n\nAllow this action?", parent=root
        )
    finally:
        root.destroy()

def record(action):
    ensure_runtime_dirs()
    logging.info(action)


def _visible_window_contains(needle: str) -> bool:
    """Return whether a visible UIA window confirms an allowlisted app is open."""
    try:
        for window in Desktop(backend="uia").windows(visible_only=True):
            try:
                if needle.casefold() in window.window_text().casefold():
                    return True
            except Exception:
                continue
    except Exception:
        return False
    return False


def _image_running(image: str) -> bool:
    """Check an exact allowlisted image name without invoking a shell."""
    try:
        result = subprocess.run(
            ["tasklist.exe", "/FI", f"IMAGENAME eq {image}"],
            capture_output=True, text=True, timeout=5, check=False,
        )
        return image.casefold() in result.stdout.casefold()
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        import psutil
        return any(
            (process.info.get("name") or "").casefold() == image.casefold()
            for process in psutil.process_iter(["name"])
        )
    except Exception:
        return False


def _resolve_application_target(name: str, target: str) -> str:
    if name not in APP_PATH_CANDIDATES:
        return target
    for candidate in APP_PATH_CANDIDATES[name]:
        if candidate.is_file():
            return str(candidate)
    return target


def _application_open(name: str) -> bool:
    # Window confirmation is stronger than a launcher process: calc.exe often
    # hands off immediately to the packaged Calculator host.
    title = {
        "notepad": "notepad",
        "calculator": "calculator",
        "chrome": "chrome",
        "explorer": "file explorer",
        "paint": "paint",
        "settings": "settings",
    }.get(name, name)
    if _visible_window_contains(title):
        return True
    # Chrome and Notepad can expose a blank UIA title or hand off their
    # launcher PID, but an exact allowlisted process is still reliable proof.
    if name in {"chrome", "notepad"}:
        return _image_running(APP_ALLOWLIST[name])
    return False


def approved_path(value: str, *, allow_missing: bool = False) -> Path:
    """Resolve a path under an explicitly approved local root."""
    candidate = Path(os.path.expandvars(value)).expanduser()
    if not candidate.is_absolute():
        candidate = ROOT / candidate
    resolved = candidate.resolve(strict=not allow_missing)
    if not any(resolved == root or root in resolved.parents for root in _APPROVED_ROOTS):
        raise ValueError("Path is outside approved Ved-AI locations.")
    return resolved

def screenshot_path():
    ensure_runtime_dirs()
    return SCREEN_DIR / (
        datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".png"
    )

@mcp.tool()
def desktop_status() -> dict:
    """Check desktop engine and OCR status."""
    try:
        import pytesseract
        try:
            pytesseract.get_tesseract_version()
            ocr = "available"
        except Exception:
            ocr = "Tesseract executable unavailable"
    except ImportError:
        ocr = "pytesseract unavailable"

    return {
        "status": "ready",
        "engine": "Ved-AI Desktop Control Engine",
        "platform": "Windows",
        "emergency_stop": STOP_FILE.exists(),
        "ocr": ocr,
    }

@mcp.tool()
def capture_screen() -> str:
    """Capture the desktop and return the saved image path."""
    check_stop()
    path = screenshot_path()
    pyautogui.screenshot().save(path)
    record("Screenshot captured")
    return str(path)

@mcp.tool()
def read_screen_text() -> str:
    """Read visible desktop text using Tesseract OCR."""
    check_stop()
    try:
        import pytesseract
        return pytesseract.image_to_string(
            pyautogui.screenshot()
        ).strip() or "No readable text detected."
    except Exception as exc:
        return f"OCR unavailable: {type(exc).__name__}: {exc}"

@mcp.tool()
def get_active_window() -> dict:
    """Get active Windows window information."""
    check_stop()
    hwnd = win32gui.GetForegroundWindow()
    return {"title": win32gui.GetWindowText(hwnd), "handle": hwnd}

@mcp.tool()
def list_visible_windows() -> list:
    """List visible application windows."""
    check_stop()
    result = []
    for window in Desktop(backend="uia").windows(visible_only=True):
        try:
            title = window.window_text()
            if title.strip():
                result.append({"title": title, "handle": window.handle})
        except Exception:
            continue
    return result

def _launch_allowlisted(app: str) -> str:
    """Launch one safe, explicitly allowlisted application and verify its process."""
    check_stop()
    name = app.strip().lower()
    name = APP_ALIASES.get(name, name)
    if name not in APP_ALLOWLIST:
        return "Application not allowlisted."
    target = _resolve_application_target(name, APP_ALLOWLIST[name])
    if target.endswith(":"):
        os.startfile(target)
        pid = None
    else:
        process = subprocess.Popen([target], shell=False)
        pid = process.pid
        # calc.exe can hand off immediately to a packaged app host, so confirm
        # the visible application rather than trusting the launcher exit code.
        deadline = time.monotonic() + 5.0
        while not _application_open(name) and time.monotonic() < deadline:
            time.sleep(0.05)
        if not _application_open(name):
            return f"Launch failed: {name} was not visible after the launch request."
    record(f"Application launched: {name} pid={pid}")
    return f"{name.title()} opened successfully." + (f" PID={pid}." if pid else "")


@mcp.tool()
def open_application(application_name: str) -> str:
    """Open a safe allowlisted Windows application and return confirmed launch status."""
    return _launch_allowlisted(application_name)


@mcp.tool()
def launch_app(app: str) -> str:
    """Compatibility alias for opening an allowlisted application."""
    return _launch_allowlisted(app)


@mcp.tool()
def close_application(application_name: str) -> str:
    """Close one allowlisted application; no arbitrary process names are accepted."""
    check_stop()
    name = application_name.strip().lower()
    name = APP_ALIASES.get(name, name)
    if name not in APP_ALLOWLIST or name in {"settings", "explorer", "paint"}:
        return "Application is not safely closeable by this tool."
    image = APP_ALLOWLIST[name]
    completed = subprocess.run(
        ["taskkill.exe", "/IM", image, "/T", "/F"],
        capture_output=True, text=True, timeout=10, check=False,
    )
    if completed.returncode not in (0, 128):
        return f"Failed to close {name}: {completed.stderr.strip() or completed.stdout.strip()}"
    record(f"Application closed: {name}")
    return f"{name.title()} closed successfully."


@mcp.tool()
def execute_terminal_command(command: str) -> str:
    """Run a small read-only diagnostic command allowlist; never invokes a shell."""
    check_stop()
    if not isinstance(command, str) or not command.strip() or len(command) > 300:
        return "Command is empty or exceeds the 300-character limit."
    if any(token in command for token in ("&", "|", ">", "<", "$", "`", "\n", "\r")):
        return "Shell operators and multiline commands are not allowed."
    try:
        parts = shlex.split(command, posix=False)
    except ValueError as exc:
        return f"Invalid command syntax: {exc}"
    allowed = {"whoami.exe", "whoami", "tasklist.exe", "tasklist", "where.exe", "where", "ver.exe", "ver", "echo.exe", "echo"}
    if not parts or Path(parts[0]).name.casefold() not in allowed:
        return "Only read-only diagnostic commands are allowlisted."
    completed = subprocess.run(parts, shell=False, capture_output=True, text=True, timeout=10, check=False)
    output = (completed.stdout or completed.stderr).strip()
    return output[:4000] or f"Command exited with code {completed.returncode}."


@mcp.tool()
def keyboard_action(action: str, text: str = "") -> str:
    """Perform a validated keyboard action through the existing safe primitives."""
    action = action.strip().lower()
    if action == "type":
        return type_text(text)
    if action == "press":
        return press_key(text)
    return "Keyboard action must be 'type' or 'press'."


@mcp.tool()
def mouse_action(action: str, x: int = 0, y: int = 0, button: str = "left") -> str:
    """Perform a validated mouse action through the existing safe primitives."""
    action = action.strip().lower()
    if action == "click":
        return click(x, y, button)
    if action == "move":
        return move_mouse(x, y)
    return "Mouse action must be 'click' or 'move'."

@mcp.tool()
def activate_window(title: str) -> str:
    """Activate a window matching the supplied title."""
    check_stop()
    for window in Desktop(backend="uia").windows(visible_only=True):
        try:
            name = window.window_text()
            if title.casefold() in name.casefold() and name.strip():
                if not approve("Ved-AI Desktop", f"Activate {name}?"):
                    return "User denied activation."
                window.set_focus()
                record(f"Activated window: {name}")
                return "Window activated."
        except Exception:
            continue
    return "No matching window found."

@mcp.tool()
def click(x: int, y: int, button: str = "left", clicks: int = 1) -> str:
    """Click a screen position after approval."""
    check_stop()
    width, height = pyautogui.size()
    if not (0 <= x < width and 0 <= y < height):
        return "Coordinates outside screen."
    if button not in {"left", "right", "middle"} or clicks not in {1, 2}:
        return "Invalid click parameters."
    if not approve("Ved-AI Desktop", f"{button} click at {x},{y}, count {clicks}?"):
        return "User denied click."
    pyautogui.click(x=x, y=y, button=button, clicks=clicks)
    record(f"Clicked {x},{y}")
    return "Click executed."

@mcp.tool()
def move_mouse(x: int, y: int) -> str:
    """Move the mouse pointer after approval."""
    check_stop()
    width, height = pyautogui.size()
    if not (0 <= x < width and 0 <= y < height):
        return "Coordinates outside screen."
    if not approve("Ved-AI Desktop", f"Move mouse to {x},{y}?"):
        return "User denied movement."
    pyautogui.moveTo(x, y, duration=0.2)
    record(f"Mouse moved to {x},{y}")
    return "Mouse moved."

@mcp.tool()
def scroll_screen(amount: int) -> str:
    """Scroll the active window after approval."""
    check_stop()
    amount = max(-10, min(10, amount))
    if not approve("Ved-AI Desktop", f"Scroll {amount} units?"):
        return "User denied scrolling."
    pyautogui.scroll(amount)
    record(f"Scrolled {amount}")
    return "Scroll executed."

@mcp.tool()
def drag_mouse(start_x: int, start_y: int, end_x: int, end_y: int) -> str:
    """Drag between two screen positions after approval."""
    check_stop()
    width, height = pyautogui.size()
    if not all(0 <= v < limit for v, limit in (
        (start_x, width), (end_x, width),
        (start_y, height), (end_y, height)
    )):
        return "Coordinates outside screen."
    if not approve("Ved-AI Desktop", f"Drag from {start_x},{start_y} to {end_x},{end_y}?"):
        return "User denied drag."
    pyautogui.moveTo(start_x, start_y)
    pyautogui.dragTo(end_x, end_y, duration=0.4)
    record("Drag executed")
    return "Drag executed."

@mcp.tool()
def type_text(text: str) -> str:
    """Paste text into the active window after approval."""
    check_stop()
    if len(text) > 5000:
        return "Text exceeds 5,000-character limit."
    if not approve("Ved-AI Desktop", f"Paste into active window:\n\n{text[:700]}"):
        return "User denied text entry."
    pyperclip.copy(text)
    pyautogui.hotkey("ctrl", "v")
    record(f"Typed {len(text)} characters")
    return "Text pasted."

@mcp.tool()
def press_key(key: str) -> str:
    """Press an allowlisted keyboard shortcut after approval."""
    check_stop()
    key = key.strip().lower()
    if key not in KEY_ALLOWLIST:
        return "Key or shortcut not allowlisted."
    if not approve("Ved-AI Desktop", f"Press {key}?"):
        return "User denied key."
    pyautogui.hotkey(*key.split("+"))
    record(f"Pressed {key}")
    return f"Pressed {key}."

@mcp.tool()
def clipboard_read() -> str:
    """Read clipboard after approval."""
    check_stop()
    if not approve("Ved-AI Desktop", "Read clipboard contents?"):
        return "User denied clipboard access."
    return pyperclip.paste()[:10000]

@mcp.tool()
def clipboard_write(text: str) -> str:
    """Write clipboard after approval."""
    check_stop()
    if len(text) > 10000:
        return "Text exceeds clipboard limit."
    if not approve("Ved-AI Desktop", f"Write {len(text)} characters to clipboard?"):
        return "User denied clipboard write."
    pyperclip.copy(text)
    record("Clipboard updated")
    return "Clipboard updated."


@mcp.tool()
def list_directory(path: str = ".") -> list:
    """List entries in an approved local folder without changing it."""
    check_stop()
    folder = approved_path(path)
    if not folder.is_dir():
        return []
    return [
        {"name": item.name, "path": str(item), "directory": item.is_dir()}
        for item in sorted(folder.iterdir(), key=lambda p: (not p.is_dir(), p.name.casefold()))
    ]


@mcp.tool()
def search_files(root: str, pattern: str, max_results: int = 50) -> list:
    """Find files by glob pattern under an approved folder."""
    check_stop()
    folder = approved_path(root)
    if not folder.is_dir() or not pattern.strip():
        return []
    limit = max(1, min(200, int(max_results)))
    return [str(item) for item in sorted(folder.rglob(pattern), key=lambda p: str(p).casefold()) if item.is_file()][:limit]


@mcp.tool()
def create_folder(path: str) -> str:
    """Create an approved folder after confirmation."""
    check_stop()
    folder = approved_path(path, allow_missing=True)
    if not approve("Ved-AI File Operation", f"Create folder {folder}?"):
        return "User denied folder creation."
    folder.mkdir(parents=True, exist_ok=True)
    record(f"Folder created: {folder}")
    return f"Folder created: {folder}"


@mcp.tool()
def copy_file(source: str, destination: str, overwrite: bool = False) -> str:
    """Copy an approved file after confirmation; overwrite is never implicit."""
    check_stop()
    src = approved_path(source)
    dst = approved_path(destination, allow_missing=True)
    if not src.is_file():
        return "Source file not found."
    if dst.exists() and not overwrite:
        return "Destination exists; request overwrite explicitly."
    if overwrite and not approve("Ved-AI Destructive Operation", f"Overwrite {dst} with {src}?"):
        return "User denied overwrite."
    if not overwrite and not approve("Ved-AI File Operation", f"Copy {src} to {dst}?"):
        return "User denied copy."
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    record(f"File copied: {src} -> {dst}")
    return f"File copied: {dst}"


@mcp.tool()
def move_file(source: str, destination: str, overwrite: bool = False) -> str:
    """Move an approved file after confirmation; overwrite is never implicit."""
    check_stop()
    src = approved_path(source)
    dst = approved_path(destination, allow_missing=True)
    if not src.is_file():
        return "Source file not found."
    if dst.exists() and not overwrite:
        return "Destination exists; request overwrite explicitly."
    title = "Ved-AI Destructive Operation" if overwrite else "Ved-AI File Operation"
    if not approve(title, f"Move {src} to {dst}?" + (" This overwrites the destination." if overwrite else "")):
        return "User denied move."
    dst.parent.mkdir(parents=True, exist_ok=True)
    if overwrite and dst.exists():
        dst.unlink()
    shutil.move(str(src), str(dst))
    record(f"File moved: {src} -> {dst}")
    return f"File moved: {dst}"


@mcp.tool()
def delete_file(path: str) -> str:
    """Delete one approved file only after an explicit destructive confirmation."""
    check_stop()
    target = approved_path(path)
    if not target.is_file():
        return "File not found."
    if not approve("Ved-AI Destructive Operation", f"Permanently delete {target}?"):
        return "User denied deletion."
    target.unlink()
    record(f"File deleted: {target}")
    return f"File deleted: {target}"

@mcp.tool()
def close_window(title: str) -> str:
    """Close a matching window after approval."""
    check_stop()
    for window in Desktop(backend="uia").windows(visible_only=True):
        try:
            name = window.window_text()
            if title.casefold() in name.casefold() and name.strip():
                if not approve("Ved-AI Desktop", f"Close {name}?"):
                    return "User denied close."
                window.close()
                record(f"Close requested: {name}")
                return f"Close requested: {name}"
        except Exception:
            continue
    return "No matching window found."

@mcp.tool()
def verify_screen(expected_text: str = "") -> dict:
    """Capture screen and optionally verify text through OCR."""
    check_stop()
    path = screenshot_path()
    pyautogui.screenshot().save(path)
    result = {
        "screenshot": str(path),
        "active_window": get_active_window(),
        "expected_text": expected_text or None,
        "verified": None,
    }
    if expected_text:
        try:
            import pytesseract
            actual = pytesseract.image_to_string(pyautogui.screenshot())
            result["verified"] = expected_text.casefold() in actual.casefold()
        except Exception as exc:
            result["verification_error"] = str(exc)
    record("Screen verification performed")
    return result

@mcp.tool()
def emergency_stop(enable: bool = True) -> str:
    """Immediately block desktop actions or confirm resuming."""
    if enable:
        ensure_runtime_dirs()
        STOP_FILE.write_text("Emergency stop activated.", encoding="utf-8")
        record("EMERGENCY STOP ACTIVATED")
        return "Emergency stop active."
    if not approve("Ved-AI Safety", "Disable emergency stop?"):
        return "Emergency stop remains active."
    STOP_FILE.unlink(missing_ok=True)
    record("Emergency stop deactivated")
    return "Emergency stop disabled."

if __name__ == "__main__":
    ensure_runtime_dirs()
    mcp.run()
