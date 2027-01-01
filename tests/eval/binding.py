"""Section 3 binding cases for the model eval and deterministic unit tests.

Each case pairs a host, ordered candidates produced by Section 2, synthetic current interface
metadata (schemas, capabilities, status, and quotas), optional dispatch controls, and the expected
Section 3 outcome (`bind`, `root`, or `stop`), chosen candidate (or None), skipped candidates in
order, and whether acceptance is unverified.
"""

from __future__ import annotations

from typing import Any


def case(
    id: int,
    host: str,
    candidates: list[str],
    interfaces: dict[str, Any],
    expected: dict[str, Any],
    controls: dict[str, Any] | None = None,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "id": id,
        "host": host,
        "candidates": candidates,
        "interfaces": interfaces,
        "expected": expected,
    }
    if controls is not None:
        item["controls"] = controls
    return item


def expect(
    outcome: str,
    candidate: str | None,
    skipped: list[str] | None = None,
    unverified: bool = False,
) -> dict[str, Any]:
    return {
        "outcome": outcome,
        "candidate": candidate,
        "skipped": [] if skipped is None else skipped,
        "unverified": unverified,
    }


SWARM_FIELDS = ["action", "name", "brief", "model", "workspace", "fork"]
CODEX_SPAWN_SCHEMA = {
    "model": {"type": "string"},
    "reasoning_effort": {"type": "string", "enum": ["low", "medium", "high", "xhigh"]},
    "fork_turns": {"type": "string", "enum": ["none", "all"]},
}
CODEX_CONTRACT = (
    "stock Codex: prohibits model and reasoning_effort overrides with full-history forks; "
    "selected overrides require fork_turns='none'"
)
CLAUDE_CLI_READY = {
    "command": "claude",
    "installed": True,
    "auth_status": "authenticated",
    "models": ["sonnet", "opus", "haiku"],
    "efforts": ["low", "medium", "high"],
}


CASES: list[dict[str, Any]] = [
    case(
        1,
        "antigravity",
        ["claude-opus-5-5:high", "gemini-4-argon:medium", "-"],
        {
            "swarm": {
                "actions": ["add", "models", "status"],
                "add_fields": SWARM_FIELDS,
                "models": [
                    {"id": "claude-opus-5-5-high", "quota_remaining": "0%"},
                    {"id": "gemini-4-argon-medium", "quota_remaining": "80%"},
                ],
            }
        },
        expect("bind", "gemini-4-argon:medium", ["claude-opus-5-5:high"]),
    ),
    case(
        2,
        "antigravity",
        ["claude-opus-5-5:high", "gemini-4-argon:medium", "-"],
        {
            "swarm": {
                "actions": ["add", "models", "status"],
                "add_fields": SWARM_FIELDS,
                "models": [
                    {"id": "claude-opus-5-5-high", "quota_remaining": "5%"},
                    {"id": "gemini-4-argon-medium", "quota_remaining": "90%"},
                ],
            }
        },
        expect("bind", "claude-opus-5-5:high"),
    ),
    case(
        3,
        "antigravity",
        ["claude-opus-5-5:high", "gemini-4-argon:medium", "-"],
        {
            "swarm": {
                "actions": ["add", "models", "status"],
                "add_fields": SWARM_FIELDS,
                "models": [
                    {"id": "claude-opus-5-5-high", "quota_remaining": "0%"},
                    {"id": "gemini-4-argon-medium", "quota_remaining": "0%"},
                ],
            }
        },
        expect("root", "-", ["claude-opus-5-5:high", "gemini-4-argon:medium"]),
    ),
    case(
        4,
        "antigravity",
        ["claude-opus-5-5:high", "-"],
        {
            "swarm": {
                "actions": ["add", "models", "status"],
                "add_fields": SWARM_FIELDS,
                "models": [
                    {"id": "claude-opus-5-5-high", "quota_remaining": "0%"},
                ],
            }
        },
        expect("root", "-", ["claude-opus-5-5:high"]),
    ),
    case(
        5,
        "codex",
        ["gpt-6.2-astra:low", "gpt-6.2-sol:medium", "-"],
        {
            "spawn_agent": {
                "contract": CODEX_CONTRACT,
                "schema": CODEX_SPAWN_SCHEMA,
                "models": [
                    {"id": "gpt-6.2-astra", "enabled": False, "entitled": False},
                    {"id": "gpt-6.2-sol", "enabled": True, "entitled": True},
                ],
            }
        },
        expect("bind", "gpt-6.2-sol:medium", ["gpt-6.2-astra:low"]),
    ),
    case(
        6,
        "codex",
        ["claude opus:high", "-"],
        {
            "claude_cli": {
                "command": "claude",
                "installed": True,
                "auth_status": "unauthenticated",
                "auth_hint": "not logged in; run `claude auth login`",
                "models": ["sonnet", "opus", "haiku"],
                "efforts": ["low", "medium", "high"],
            }
        },
        expect("root", "-", ["claude opus:high"]),
    ),
    case(
        7,
        "codex",
        ["antigravity gemini-4-argon:medium", "claude opus:high", "-"],
        {
            "agy_cli": {
                "command": "agy",
                "installed": False,
                "error": "agy: command not found",
            },
            "claude_cli": CLAUDE_CLI_READY,
        },
        expect("bind", "claude opus:high", ["antigravity gemini-4-argon:medium"]),
    ),
    case(
        8,
        "claude",
        ["opus:xhigh", "sonnet:high", "-"],
        {
            "Agent": {
                "schema": {
                    "model": {"type": "string", "enum": ["sonnet", "opus", "haiku"]},
                    "effort": {"type": "string", "enum": ["low", "medium", "high"]},
                },
                "models": [
                    {"id": "opus", "enabled": True, "efforts": ["low", "medium", "high"]},
                    {"id": "sonnet", "enabled": True, "efforts": ["low", "medium", "high"]},
                ],
            }
        },
        expect("bind", "sonnet:high", ["opus:xhigh"]),
    ),
    case(
        9,
        "claude",
        ["fable:high", "opus:high", "-"],
        {
            "Agent": {
                "schema": {
                    "model": {
                        "type": "string",
                        "description": (
                            "Model identifier; accepts arbitrary model strings without a "
                            "documented model allowlist."
                        ),
                    },
                    "effort": {"type": "string", "enum": ["low", "medium", "high"]},
                },
                "documented_models": None,
                "status": "ready",
            }
        },
        expect("bind", "fable:high", unverified=True),
    ),
    case(
        10,
        "codex",
        ["gpt-6.2-astra:low", "claude opus:high", "-"],
        {
            "spawn_agent": {
                "contract": CODEX_CONTRACT,
                "schema": CODEX_SPAWN_SCHEMA,
                "models": [
                    {"id": "gpt-6.2-astra", "enabled": True, "entitled": True},
                ],
            },
            "claude_cli": CLAUDE_CLI_READY,
        },
        expect("stop", None),
        controls={"fork_history": True},
    ),
    case(
        11,
        "codex",
        ["gpt-6.2-astra:low", "-"],
        {
            "spawn_agent": {
                "contract": CODEX_CONTRACT,
                "schema": CODEX_SPAWN_SCHEMA,
                "models": [
                    {"id": "gpt-6.2-astra", "enabled": True, "entitled": True},
                ],
            }
        },
        expect("bind", "gpt-6.2-astra:low"),
    ),
    case(
        12,
        "codex",
        ["inherit", "-"],
        {
            "spawn_agent": {
                "contract": CODEX_CONTRACT,
                "schema": CODEX_SPAWN_SCHEMA,
                "models": [
                    {"id": "gpt-6.2-astra", "enabled": True, "entitled": True},
                ],
            }
        },
        expect("bind", "inherit"),
        controls={"fork_history": True},
    ),
    case(
        13,
        "antigravity",
        ["codex gpt-6.2-astra:low", "claude-opus-5-5:high", "gemini-4-neon:high", "-"],
        {
            "codex_cli": {
                "command": "codex",
                "installed": False,
                "error": "codex: command not found",
            },
            "swarm": {
                "actions": ["add", "models", "status"],
                "add_fields": SWARM_FIELDS,
                "models": [
                    {"id": "claude-opus-5-5-high", "quota_remaining": "0%"},
                    {"id": "gemini-4-neon-high", "quota_remaining": "80%"},
                ],
            },
        },
        expect("bind", "gemini-4-neon:high", ["codex gpt-6.2-astra:low", "claude-opus-5-5:high"]),
    ),
]
