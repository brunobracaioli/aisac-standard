"""Frontmatter + body parsing for workloop definitions.

The frontmatter parser deliberately supports only the restricted YAML subset
the schema uses (two nesting levels, block lists, scalar values) — ADR 0004.
Definitions are data, not a programming language.
"""
from __future__ import annotations

import re


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def parse_frontmatter(text: str) -> tuple[dict | None, str, list[str]]:
    """Split a loop.md into (frontmatter dict, body, parse errors)."""
    match = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", text, re.DOTALL)
    if not match:
        return None, "", ["missing YAML frontmatter delimited by ---"]
    raw, body = match.group(1), match.group(2)

    data: dict = {}
    errors: list[str] = []
    current_key: str | None = None
    current_subkey: str | None = None

    for raw_line in raw.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        line = raw_line.strip()

        if indent == 0:
            current_subkey = None
            key, sep, value = line.partition(":")
            if not sep or line.startswith("- "):
                errors.append(f"cannot parse top-level line: {line!r}")
                current_key = None
                continue
            key = key.strip()
            value = value.strip()
            if value:
                data[key] = unquote(value)
                current_key = None
            else:
                data[key] = {}
                current_key = key
        elif current_key is None:
            errors.append(f"indented line without a parent key: {line!r}")
        elif indent >= 4 or (line.startswith("- ") and current_subkey is not None):
            # third level: list item under <current_key>.<current_subkey>
            if not line.startswith("- ") or current_subkey is None:
                errors.append(f"cannot parse nested line: {line!r}")
                continue
            container = data[current_key].setdefault(current_subkey, [])
            if not isinstance(container, list):
                errors.append(f"{current_key}.{current_subkey}: mixes scalar and list")
                continue
            container.append(unquote(line[2:]))
        elif line.startswith("- "):
            # second level: list item directly under <current_key>
            if data[current_key] == {}:
                data[current_key] = []
            if not isinstance(data[current_key], list):
                errors.append(f"{current_key}: mixes mapping and list")
                continue
            data[current_key].append(unquote(line[2:]))
        else:
            key, sep, value = line.partition(":")
            if not sep:
                errors.append(f"cannot parse line: {line!r}")
                continue
            if not isinstance(data[current_key], dict):
                errors.append(f"{current_key}: mixes list and mapping")
                continue
            key = key.strip()
            value = value.strip()
            if value:
                data[current_key][key] = unquote(value)
                current_subkey = None
            else:
                data[current_key][key] = []
                current_subkey = key

    return data, body, errors


def body_sections(body: str) -> tuple[dict[str, str], list[str]]:
    """Return ({section title: content}, [duplicated titles]).

    Duplicates matter: without tracking them, a second `## Monitor` would
    silently shadow the first and still validate.
    """
    sections: dict[str, str] = {}
    duplicates: list[str] = []
    current: str | None = None
    lines: list[str] = []
    for line in body.splitlines():
        if line.startswith("## "):
            if current is not None:
                sections[current] = "\n".join(lines)
            current = line[3:].strip()
            if current in sections and current not in duplicates:
                duplicates.append(current)
            lines = []
        elif current is not None:
            lines.append(line)
    if current is not None:
        sections[current] = "\n".join(lines)
    return sections, duplicates
