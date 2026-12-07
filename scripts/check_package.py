#!/usr/bin/env python3
"""Validate Galaxy plugin catalogs, connection settings and the public file inventory."""

import argparse
import json
import re
from pathlib import Path

NAME = "galaxy-plugin"
AUTHOR = "Galaxy Project from Penn State University, Johns Hopkins University, Moffitt Cancer Center, and Cleveland Clinic"
PLUGIN = f"plugins/{NAME}"
GROK = "plugins/galaxy-grok"
SKILL = "skills/galaxy-analysis"
FILES = {
    "README.md", ".gitignore", ".github/workflows/check.yml",
    ".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json",
    "scripts/check_package.py", "docs/grok.md", "docs/how-it-works.svg",
    f"{PLUGIN}/.codex-plugin/plugin.json", f"{PLUGIN}/.claude-plugin/plugin.json",
    f"{PLUGIN}/.codex-plugin/mcp.json", f"{PLUGIN}/skills/galaxy-analysis/SKILL.md",
    f"{PLUGIN}/README.md", f"{PLUGIN}/LICENSE",
    f"{PLUGIN}/skills/galaxy-analysis/agents/openai.yaml",
    f"{PLUGIN}/skills/galaxy-analysis/references/runs.md",
    f"{PLUGIN}/skills/galaxy-analysis/references/reports.md",
    f"{PLUGIN}/skills/galaxy-analysis/references/uploads.md",
    f"{PLUGIN}/assets/README.md", f"{PLUGIN}/assets/galaxy-directory.png",
    f"{PLUGIN}/assets/galaxy-logo.png",
    f"{GROK}/.grok-plugin/plugin.json", f"{GROK}/.grok-plugin/mcp.json",
    f"{GROK}/README.md", f"{GROK}/LICENSE", f"{GROK}/{SKILL}/SKILL.md",
    f"{GROK}/{SKILL}/references/runs.md", f"{GROK}/{SKILL}/references/reports.md",
    f"{GROK}/{SKILL}/references/uploads.md",
}
CODEX_MCP = {"mcpServers": {"galaxy": {
    "type": "http", "url": "https://mcp.galaxyproject.org/mcp",
}}}
CLAUDE_MCP = {"Galaxy": {
    "type": "http", "url": "https://mcp.galaxyproject.org/mcp",
    "oauth": {"clientId": "galaxy-claude-code", "callbackPort": 3118},
}}
PRIVATE = re.compile(
    r"/(?:Users|home|private)/|[A-Za-z]:\\(?:Users|Documents)\\|"
    r"https://(?:chatgpt\.com/c/|claude\.ai/chat/)|asdk_app_[A-Za-z0-9_]+|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[A-Z0-9]{16}|"
    r"(?:gh[pousr]_|sk-)[A-Za-z0-9_-]{20,}|"
    r'"(?:api_key|access_token|refresh_token|client_secret|password)"\s*:\s*"[^"\s]+"'
)


def validate(files):
    assert set(files) == FILES, "Public file inventory changed; review the allowlist"
    for name, data in files.items():
        if name.endswith(".png"):
            assert data.startswith(b"\x89PNG\r\n\x1a\n"), "Invalid logo"
        else:
            assert not PRIVATE.search(data.decode()), f"Potential private content in {name}"
    read = lambda name: json.loads(files[name])
    assert len(files[f"{PLUGIN}/assets/galaxy-logo.png"]) <= 10000, "Personal connection icon exceeds 10 KB"
    codex = read(f"{PLUGIN}/.codex-plugin/plugin.json")
    claude = read(f"{PLUGIN}/.claude-plugin/plugin.json")
    assert codex["name"] == claude["name"] == NAME
    grok = read(f"{GROK}/.grok-plugin/plugin.json")
    assert grok["name"] == NAME and grok["version"] == codex["version"]
    assert grok["skills"] == "./skills/" and grok["mcpServers"] == "./.grok-plugin/mcp.json"
    grok_server = read(f"{GROK}/.grok-plugin/mcp.json")["mcpServers"]["galaxy"]
    assert grok_server == {
        "type": "http", "url": "https://mcp.galaxyproject.org/mcp",
        "oauth": {"clientId": "galaxy-grok-build", "callbackPort": 3120},
    }, "Grok native HTTP endpoint or OAuth identity changed"
    assert grok["author"] == codex["author"] == {"name": AUTHOR} and grok["license"] == "MIT"
    assert claude["author"] == {"name": "Galaxy Project", "url": "https://mcp.galaxyproject.org"}
    assert "apps" not in grok and "hooks" not in grok, "No private mappings or lifecycle hooks"
    shared = {name[len(PLUGIN):] for name in files if name.startswith(f"{PLUGIN}/{SKILL}/") and "/agents/" not in name}
    assert shared | {"/LICENSE"} == {name[len(GROK):] for name in files if name.startswith(GROK) and "/.grok-plugin/" not in name and not name.endswith("/README.md")}
    for name in shared | {"/LICENSE"}:
        assert files[GROK + name] == files[PLUGIN + name], f"Grok copy differs: {name}"
    assert codex["version"] == claude["version"]
    assert "apps" not in codex and "apps" not in claude, "No private app mapping"
    assert codex["skills"] == "./skills/"
    assert codex["mcpServers"] == "./.codex-plugin/mcp.json"
    assert claude["mcpServers"] == CLAUDE_MCP
    assert claude["license"] == "MIT"
    assert claude["icon"] == "./assets/galaxy-directory.png"
    for field, url in {
        "documentationUrl": "https://github.com/galaxyproject/galaxy-hosted-plugin#install",
        "supportUrl": "https://mcp.galaxyproject.org/support",
        "privacyPolicyUrl": "https://mcp.galaxyproject.org/privacy",
        "termsOfServiceUrl": "https://mcp.galaxyproject.org/terms",
    }.items():
        assert claude[field] == url, f"Claude directory link changed: {field}"
    assert len(files[f"{PLUGIN}/README.md"].decode().split()) >= 40
    assert files[f"{PLUGIN}/LICENSE"].startswith(b"MIT License\n")
    for icon in ("logo", "composerIcon"):
        assert codex["interface"][icon] == "./assets/galaxy-directory.png"
    assert read(f"{PLUGIN}/.codex-plugin/mcp.json") == CODEX_MCP, "Codex endpoint contract changed"
    for path, source in (
        (".agents/plugins/marketplace.json", {"source": "local", "path": f"./{PLUGIN}"}),
        (".claude-plugin/marketplace.json", f"./{PLUGIN}"),
    ):
        catalog = read(path)
        assert catalog["name"] == "galaxy-plugins"
        assert len(catalog["plugins"]) == 1
        entry = catalog["plugins"][0]
        assert entry["name"] == NAME and entry["source"] == source
        if path.startswith(".agents/"):
            assert entry["policy"] == {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}
    skill = files[f"{PLUGIN}/skills/galaxy-analysis/SKILL.md"].decode()
    assert skill.startswith("---\nname: galaxy-analysis\ndescription:")
    assert "get_galaxy_connections" in skill and "read_dataset_report" in skill
    reference_root = f"{PLUGIN}/skills/galaxy-analysis/"
    targets = {reference_root + target for target in re.findall(r"\]\((references/[^)#\s]+)\)", skill)}
    references = {name for name in files if name.startswith(reference_root + "references/")}
    assert targets == references, "Skill references must be bundled and reachable from SKILL.md"
    for name in references:
        assert files[name].strip(), f"Empty skill reference: {name}"
        for target in re.findall(r"\]\(([^)\s]+\.md)\)", files[name].decode()):
            if "://" not in target:
                assert (Path(name).parent / target).as_posix() in files, f"Broken skill reference: {name} -> {target}"


def check(root):
    files = {}
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if relative.parts[0] == ".git" or relative.as_posix() == "to-do.md":
            continue
        assert not path.is_symlink(), f"Symlink is not distributable: {relative}"
        if path.is_file():
            files[relative.as_posix()] = path.read_bytes()
    validate(files)
    print(f"Public package checks passed ({len(files)} files).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    check(parser.parse_args().root)
