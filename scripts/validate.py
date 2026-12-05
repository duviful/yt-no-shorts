#!/usr/bin/env python3
"""Checks the extension for mistakes the browser would only report at load time, or the
Chrome Web Store at upload time. Standard library only, so it runs anywhere."""

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "extension"
ICON_SIZES = {"16", "32", "48", "128"}

errors = []
checked_icons = set()


def fail(message):
    errors.append(message)


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"{path.relative_to(ROOT)}: {exc}")
        return None


def png_size(path):
    header = path.read_bytes()[:24]
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", header[16:24])


def check_file(rel, field):
    path = EXT / rel
    if not path.is_file():
        fail(f"manifest {field} points to missing file: {rel}")
    return path


def check_icons(icons, field):
    for size, rel in icons.items():
        if (size, rel) in checked_icons:
            continue
        checked_icons.add((size, rel))
        path = check_file(rel, field)
        if path.is_file():
            actual = png_size(path)
            if actual is None:
                fail(f"{rel}: not a PNG")
            elif actual != (int(size), int(size)):
                fail(f"{rel}: is {actual[0]}x{actual[1]}, manifest says {size}x{size}")


def check_manifest(manifest):
    referenced = set()
    for key in ("manifest_version", "name", "version", "description"):
        if key not in manifest:
            fail(f"manifest is missing {key!r}")
    if manifest.get("manifest_version") != 3:
        fail("manifest_version must be 3")
    # Chrome: one to four dot-separated integers, each 0-65535, no leading zeros.
    version = str(manifest.get("version", ""))
    parts = version.split(".")
    if not (1 <= len(parts) <= 4) or not all(
        re.fullmatch(r"0|[1-9]\d*", p) and int(p) <= 65535 for p in parts
    ):
        fail(f"invalid version {version!r}")
    if len(manifest.get("name", "")) > 75:
        fail("name is longer than 75 characters")
    if len(manifest.get("description", "")) > 132:
        fail("description is longer than 132 characters")

    icons = manifest.get("icons", {})
    if "128" not in icons:
        fail("icons must include a 128 px icon for the Web Store")
    if set(icons) - ICON_SIZES:
        fail(f"unexpected icon sizes: {sorted(set(icons) - ICON_SIZES)}")
    check_icons(icons, "icons")
    referenced.update(icons.values())
    action_icons = manifest.get("action", {}).get("default_icon", {})
    check_icons(action_icons, "action.default_icon")
    referenced.update(action_icons.values())

    for i, script in enumerate(manifest.get("content_scripts", [])):
        for kind in ("js", "css"):
            for rel in script.get(kind, []):
                check_file(rel, f"content_scripts[{i}].{kind}")
                referenced.add(rel)

    for resource in manifest.get("declarative_net_request", {}).get("rule_resources", []):
        rel = resource["path"]
        check_file(rel, "declarative_net_request")
        referenced.add(rel)
        rules = load_json(EXT / rel)
        if rules is not None:
            check_rules(rel, rules)

    return referenced


def check_rules(rel, rules):
    ids = [rule.get("id") for rule in rules]
    if len(ids) != len(set(ids)):
        fail(f"{rel}: duplicate rule ids")
    for rule in rules:
        condition = rule.get("condition", {})
        pattern = condition.get("regexFilter")
        if pattern is None:
            continue
        # Python's re is close enough to Chrome's RE2 to catch typos in these patterns.
        try:
            compiled = re.compile(pattern)
        except re.error as exc:
            fail(f"{rel}: rule {rule.get('id')} regexFilter: {exc}")
            continue
        substitution = rule.get("action", {}).get("redirect", {}).get("regexSubstitution", "")
        for group in re.findall(r"\\(\d)", substitution):
            if int(group) > compiled.groups:
                fail(f"{rel}: rule {rule.get('id')} uses \\{group} but the regex has {compiled.groups} groups")


def check_css(path):
    text = re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.S)
    depth = 0
    for char in text:
        depth += {"{": 1, "}": -1}.get(char, 0)
        if depth < 0:
            break
    if depth != 0:
        fail(f"{path.relative_to(ROOT)}: unbalanced braces")
    # A trailing comma before "{" silently drops the whole rule in the browser.
    if re.search(r",\s*\{", text):
        fail(f"{path.relative_to(ROOT)}: selector list ends with a comma")


def check_stray_files(referenced):
    for path in EXT.rglob("*"):
        if path.is_dir():
            continue
        rel = path.relative_to(EXT).as_posix()
        if rel.startswith("_metadata/"):
            continue  # created by Chrome when loaded unpacked; ignored by git and packaging
        if rel.split("/")[0].startswith("_") and not rel.startswith("_locales/"):
            fail(f"{rel}: names starting with '_' are reserved by Chrome")
        elif rel != "manifest.json" and rel not in referenced:
            fail(f"{rel}: not used by the manifest")


def main():
    manifest = load_json(EXT / "manifest.json")
    if manifest is not None:
        referenced = check_manifest(manifest)
        for rel in referenced:
            if rel.endswith(".css") and (EXT / rel).is_file():
                check_css(EXT / rel)
        check_stray_files(referenced)
    for message in errors:
        print(f"error: {message}", file=sys.stderr)
    if errors:
        return 1
    print("extension ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
