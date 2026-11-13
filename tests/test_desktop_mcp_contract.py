from integrations.desktop.desktop_mcp import APP_ALIASES


def test_desktop_application_aliases_accept_hermes_executable_names():
    assert APP_ALIASES["notepad.exe"] == "notepad"
    assert APP_ALIASES["calc.exe"] == "calculator"
    assert APP_ALIASES["chrome.exe"] == "chrome"
