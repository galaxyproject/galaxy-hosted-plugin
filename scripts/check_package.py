#!/usr/bin/env python3
"""Check the Galaxy plugin's connection settings, skill copies and references, and scan for private content."""

import argparse
import json
import re
import subprocess
from pathlib import Path

NAME = "galaxy-plugin"
PLUGIN = f"plugins/{NAME}"
GROK = "plugins/galaxy-grok"
SKILL = "skills/galaxy-analysis"
URL = "https://mcp.galaxyproject.org/mcp"
PRIVATE = re.compile(
    r"/(?:Users|home|private)/|[A-Za-z]:\\(?:Users|Documents)\\|"
    r"https://(?:chatgpt\.com/c/|claude\.ai/chat/)|asdk_app_[A-Za-z0-9_]+|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[A-Z0-9]{16}|"
    r"(?:gh[pousr]_|sk-)[A-Za-z0-9_-]{20,}|"
    r'"(?:api_key|access_token|refresh_token|client_secret|password)"\s*:\s*"[^"\s]+"'
)


def validate(files):
    for name, data in files.items():
        if not name.endswith(".png"):
            assert not PRIVATE.search(data.decode()), f"Potential private content in {name}"
    read = lambda name: json.loads(files[name])

    claude = read(f"{PLUGIN}/.claude-plugin/plugin.json")
    codex = read(f"{PLUGIN}/.codex-plugin/plugin.json")
    grok = read(f"{GROK}/.grok-plugin/plugin.json")
    assert claude["name"] == codex["name"] == grok["name"] == NAME
    assert claude["version"] == codex["version"] == grok["version"], "Manifest versions differ"
    assert claude["mcpServers"] == {"Galaxy": {
        "type": "http", "url": URL,
        "oauth": {"clientId": "galaxy-claude-code", "callbackPort": 3118},
    }}, "Claude connection changed"
    assert read(f"{PLUGIN}/.codex-plugin/mcp.json") == {"mcpServers": {"galaxy": {
        "type": "http", "url": URL,
    }}}, "Codex connection changed"
    assert read(f"{GROK}/.grok-plugin/mcp.json") == {"mcpServers": {"galaxy": {
        "type": "http", "url": URL,
        "oauth": {"clientId": "galaxy-grok-build", "callbackPort": 3120},
    }}}, "Grok connection changed"

    for path, source in (
        (".claude-plugin/marketplace.json", f"./{PLUGIN}"),
        (".agents/plugins/marketplace.json", {"source": "local", "path": f"./{PLUGIN}"}),
    ):
        assert [(e["name"], e["source"]) for e in read(path)["plugins"]] == [(NAME, source)], f"Catalog entry changed: {path}"

    shared = {name[len(PLUGIN):] for name in files if name.startswith(f"{PLUGIN}/{SKILL}/") and "/agents/" not in name}
    copies = {name[len(GROK):] for name in files if name.startswith(f"{GROK}/{SKILL}/")}
    assert shared == copies, "Grok skill files differ from the main plugin's"
    for name in shared:
        assert files[GROK + name] == files[PLUGIN + name], f"Grok copy differs: {name}"

    root = f"{PLUGIN}/{SKILL}/"
    skill = files[root + "SKILL.md"].decode()
    assert skill.startswith("---\nname: galaxy-analysis\ndescription:")
    targets = {root + target for target in re.findall(r"\]\((references/[^)#\s]+)\)", skill)}
    references = {name for name in files if name.startswith(root + "references/")}
    assert targets == references, "Skill references must be bundled and reachable from SKILL.md"
    for name in references:
        assert files[name].strip(), f"Empty skill reference: {name}"
        for target in re.findall(r"\]\(([^)\s]+\.md)\)", files[name].decode()):
            if "://" not in target:
                assert (Path(name).parent / target).as_posix() in files, f"Broken skill reference: {name} -> {target}"


def check(root):
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True).stdout
    files = {name: (root / name).read_bytes() for name in tracked.decode().split("\0") if name}
    validate(files)
    print(f"Package checks passed ({len(files)} files).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    check(parser.parse_args().root)
