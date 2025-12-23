#!/usr/bin/env python3
"""
action.py

Unified action client for the robot — importable and runnable.

This module exposes an importable function `trigger_action(command_cn, server=None, publish_gesture=True)`
which triggers a combined expression + gesture reaction for the robot without modifying
other project files.

Supported high-level Chinese commands (keys):
  - 静息  -> neutral + reset
  - 开心  -> happy   + happy
  - 生气  -> angry   + angry

Usage as CLI:
  python3 action.py command 开心
  python3 action.py expression happy
  python3 action.py gesture angry

Usage from other Python code:
  from action import trigger_action
  result = trigger_action('开心')

Environment variable:
  EXPRESSION_SERVER_URL - default expression server base URL (default: http://127.0.0.1:8001)

"""

import argparse
import os
import subprocess
import sys
from typing import Tuple, Any

import requests

DEFAULT_SERVER = os.getenv("EXPRESSION_SERVER_URL", "http://127.0.0.1:8001")

# Chinese command mapping to expression + gesture
command_actions = {
    "静息": {"expression": "neutral", "gesture": "reset"},
    "开心": {"expression": "happy", "gesture": "happy"},
    "生气": {"expression": "angry", "gesture": "angry"},
}


def send_expression(server: str, expression: str, timeout: float = 3.0) -> Tuple[int, Any]:
    """Call POST /expression/{expression} on the expression server."""
    url = f"{server.rstrip('/')}/expression/{expression}"
    try:
        r = requests.post(url, timeout=timeout)
        try:
            body = r.json()
        except Exception:
            body = r.text
        return r.status_code, body
    except Exception as e:
        return 0, str(e)


def reset_expression(server: str, timeout: float = 3.0) -> Tuple[int, Any]:
    url = f"{server.rstrip('/')}/reset"
    try:
        r = requests.post(url, timeout=timeout)
        try:
            body = r.json()
        except Exception:
            body = r.text
        return r.status_code, body
    except Exception as e:
        return 0, str(e)


def publish_gesture(gesture: str) -> Tuple[bool, str]:
    """Publish a one-shot message to /gesture using `ros2 topic pub` CLI.

    Returns (success, message).
    """
    cmd = [
        "ros2",
        "topic",
        "pub",
        "/gesture",
        "std_msgs/msg/String",
        f"{{data: '{gesture}'}}",
        "-1",
    ]
    try:
        subprocess.run(cmd, check=False)
        return True, "published"
    except FileNotFoundError:
        return False, "ros2 CLI not found in PATH"
    except Exception as e:
        return False, str(e)


def execute_command(server: str, cmd: str, do_gesture: bool = True) -> dict:
    if cmd not in command_actions:
        raise ValueError(f"Unknown command: {cmd}")
    action = command_actions[cmd]
    result = {}

    # set expression
    status, body = send_expression(server, action["expression"])
    result["expression"] = {"expression": action["expression"], "status": status, "body": body}

    # publish gesture
    if do_gesture:
        ok, msg = publish_gesture(action["gesture"])
        result["gesture"] = {"gesture": action["gesture"], "ok": ok, "msg": msg}

    return result


def trigger_action(command_cn: str, server: str | None = None, publish_gesture: bool = True) -> dict:
    """Importable helper to trigger one of the three high-level Chinese actions.

    Args:
        command_cn: One of the keys in `command_actions` (e.g. "静息", "开心", "生气").
        server: Base URL of the expression server (defaults to `EXPRESSION_SERVER_URL` or http://127.0.0.1:8001).
        publish_gesture: If True, also publish the gesture to `/gesture` (via ros2 CLI fallback).

    Returns:
        dict: same structure as `execute_command` result.

    Raises:
        ValueError: if `command_cn` is not a known command.
    """
    server = server or DEFAULT_SERVER
    if command_cn not in command_actions:
        raise ValueError(f"Unknown command: {command_cn}")
    return execute_command(server, command_cn, do_gesture=publish_gesture)


def main():
    parser = argparse.ArgumentParser(description="Unified robot action client")

    sub = parser.add_subparsers(dest="cmd_type", required=True)

    p_command = sub.add_parser("command", help="Execute a high-level Chinese command (静息/开心/生气)")
    p_command.add_argument("name", choices=list(command_actions.keys()), help="Chinese command")
    p_command.add_argument("--server", default=DEFAULT_SERVER, help="Expression server base URL")
    p_command.add_argument("--no-gesture", action="store_true", help="Do not publish gesture, only set expression")

    p_expr = sub.add_parser("expression", help="Directly set expression by name")
    p_expr.add_argument("name", help="Expression name (e.g. happy, neutral, angry)")
    p_expr.add_argument("--server", default=DEFAULT_SERVER, help="Expression server base URL")

    p_g = sub.add_parser("gesture", help="Only publish a gesture to /gesture topic")
    p_g.add_argument("name", help="Gesture name (e.g. greet, reset, head_shake)")

    args = parser.parse_args()

    if args.cmd_type == "command":
        try:
            out = execute_command(args.server, args.name, do_gesture=(not args.no_gesture))
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(2)
        print(out)

    elif args.cmd_type == "expression":
        status, body = send_expression(args.server, args.name)
        print({"status": status, "body": body})

    elif args.cmd_type == "gesture":
        ok, msg = publish_gesture(args.name)
        print({"ok": ok, "msg": msg})


if __name__ == "__main__":
    main()
