"""Safe smoke test for the configured NVIDIA NIM OpenAI-compatible endpoint.

The checker deliberately treats an assistant message with empty content, tool calls,
or a terminal finish_reason as a valid response.  NVIDIA streaming responses are SSE
frames and may put text only in delta.content, so checking one final ``content`` field
is not sufficient.
"""

from __future__ import annotations

import argparse
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"


def user_env(name: str) -> str:
    value = os.environ.get(name, "")
    if value.strip():
        return value.strip()
    if os.name != "nt":
        return ""
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
            value, _ = winreg.QueryValueEx(key, name)
        return str(value).strip()
    except (ImportError, OSError, TypeError, ValueError):
        return ""


def parse_json_response(raw: bytes) -> dict:
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"NIM returned non-JSON data: {exc}") from None
    if not isinstance(value, dict):
        raise RuntimeError("NIM returned a JSON value that was not an object")
    return value


def summarize_response(payload: dict) -> tuple[bool, str]:
    if payload.get("error"):
        error = payload["error"]
        message = error.get("message") if isinstance(error, dict) else str(error)
        return False, f"provider_error={message}"
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        return False, "valid JSON but no choices"
    choice = choices[0] if isinstance(choices[0], dict) else {}
    message = choice.get("message") if isinstance(choice.get("message"), dict) else {}
    content = message.get("content")
    tool_calls = message.get("tool_calls") or choice.get("tool_calls") or []
    finish = choice.get("finish_reason")
    # A tool call and a terminal finish are successful protocol responses even when
    # there is no assistant text in the message.
    valid = isinstance(content, (str, list, type(None))) and (
        bool(str(content or "").strip()) or bool(tool_calls) or bool(finish)
    )
    return (
        valid,
        f"finish_reason={finish!r} content_type={type(content).__name__} content_length={len(content) if isinstance(content, str) else 0} tool_calls={len(tool_calls) if isinstance(tool_calls, list) else 1}",
    )


def request(base_url: str, key: str, model: str, *, stream: bool) -> tuple[bool, str]:
    body = {
        "model": model,
        "messages": [{"role": "user", "content": "Reply with the word READY."}],
        "max_tokens": 32,
        "temperature": 0,
        "stream": stream,
    }
    req = Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream" if stream else "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(req, timeout=90) as response:
            raw = response.read()
    except HTTPError as exc:
        detail = exc.read(2048).decode("utf-8", "replace")
        try:
            detail = json.loads(detail).get("error", {}).get("message", detail)
        except (AttributeError, json.JSONDecodeError):
            pass
        return False, f"http_status={exc.code} provider_error={detail}"
    except URLError as exc:
        return False, f"network_error={exc.reason}"

    if not stream:
        return summarize_response(parse_json_response(raw))

    chunks = 0
    text_parts = []
    tool_calls = 0
    finishes = []
    for line in raw.decode("utf-8", "replace").splitlines():
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            continue
        try:
            event = json.loads(data)
        except json.JSONDecodeError:
            continue
        chunks += 1
        for choice in event.get("choices", []) if isinstance(event, dict) else []:
            if not isinstance(choice, dict):
                continue
            delta = choice.get("delta") if isinstance(choice.get("delta"), dict) else {}
            if isinstance(delta.get("content"), str):
                text_parts.append(delta["content"])
            if delta.get("tool_calls"):
                tool_calls += len(delta["tool_calls"])
            if choice.get("finish_reason"):
                finishes.append(choice["finish_reason"])
    valid = chunks > 0 and (bool("".join(text_parts).strip()) or tool_calls > 0 or bool(finishes))
    return (
        valid,
        f"stream_chunks={chunks} finish_reason={finishes[-1] if finishes else None!r} content_length={len(''.join(text_parts))} tool_calls={tool_calls}",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stream", action="store_true")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()
    key = user_env("NVIDIA_API_KEY")
    if not key:
        print("credential_present=False")
        return 2
    base_url = user_env("NVIDIA_BASE_URL") or DEFAULT_BASE_URL
    print(
        f"credential_present=True credential_length={len(key)} base_url={base_url} model={args.model}"
    )
    ok, summary = request(base_url, key, args.model, stream=args.stream)
    print(f"request_ok={ok} {summary}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
