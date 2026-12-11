#!/usr/bin/env python3
"""Self-bootstrapping installer, Always-On toggle & 3-tier uninstaller for high-signal-prose.

Zero external dependencies. Designed to be executed autonomously by AI Agents
(OpenClaw, Claude Code, OpenAI Codex, Gemini CLI, WorkBuddy, Cursor) after
cloning/downloading the repository or when asked to downgrade/uninstall.

Capabilities:
  1. Auto-Install + 100% Always-On (`--auto`):
     Sniffs installed Agent hosts, copies skill files (preserving user-evolved
     `custom-profiles.md` and `custom_profiles.json`), and idempotently injects
     the Always-On hook block into `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` / `.cursor/rules/`.
  2. Tier 1 Soft-Downgrade (`--unhook-only`):
     Strips ONLY the global Always-On hook block while keeping the skill installed,
     reverting the agent to standard on-demand skill triggering.
  3. Tier 2 Safe Uninstall (`--uninstall --keep-custom`):
     Backs up user-evolved `custom-profiles.md` and `custom_profiles.json` to a safe
     backup folder before removing the skill directory and stripping global hooks.
  4. Tier 3 Full Clean Uninstall (`--uninstall`):
     Removes both the skill directory and global Always-On hook blocks cleanly
     without touching any other user instructions.

Usage:
    python3 scripts/bootstrap.py --auto
    python3 scripts/bootstrap.py --unhook-only
    python3 scripts/bootstrap.py --uninstall --keep-custom
    python3 scripts/bootstrap.py --uninstall
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SKILL_NAME = "high-signal-prose"
HOOK_START = "<!-- BEGIN HIGH-SIGNAL-PROSE ALWAYS-ON HOOK -->"
HOOK_END = "<!-- END HIGH-SIGNAL-PROSE ALWAYS-ON HOOK -->"

ALWAYS_ON_HOOK_CONTENT = (
    f"{HOOK_START}\n"
    f"## Communication Protocol (Always Active: {SKILL_NAME})\n"
    f"- Default to `{SKILL_NAME}` across ALL conversation turns and document deliverables without waiting for explicit trigger keywords.\n"
    f"- **Multi-turn chat:** Zero sycophancy (\"Great question!\"), zero prompt echoing, zero closing recaps. Output delta-only updates on iterative turns; cap open-ended exploratory replies at ~250 words (Thesis-Tree) unless full text is requested; emit a 3-line State Ledger every 8-10 turns.\n"
    f"- **Drafting & editing:** Silently route genre (`spec` | `memo` | `essay` | `voiceover` | `postmortem` | 4-Axis dynamic synthesis). Strip dummy verbs (`进行/实现`), dangling frames (`在...背景下`), formulaic `不是...而是...`, hollow buzzwords (`赋能/抓手/闭环/入场券`), and English AI clichés (`delve`, `tapestry`, `pivotal`, `It is worth noting`).\n"
    f"{HOOK_END}\n"
)

CURSOR_MDC_CONTENT = (
    f"---\n"
    f"description: Always-on high-signal communication and prose protocol ({SKILL_NAME})\n"
    f"globs:\n"
    f"alwaysApply: true\n"
    f"---\n\n"
    f"{ALWAYS_ON_HOOK_CONTENT}"
)

CUSTOM_RELATIVE_PATHS = [
    Path("references") / "custom-profiles.md",
    Path("scripts") / "custom_profiles.json",
]


def get_agent_targets(home: Path, workspace: Path | None) -> dict[str, dict[str, Any]]:
    """Define canonical skill directories and global Always-On hook files per agent."""
    return {
        "openclaw": {
            "label": "OpenClaw",
            "env_hints": ["OPENCLAW_HOME", "OPENCLAW_SESSION", "CLAW_ENV"],
            "probe_dirs": [home / ".openclaw"],
            "skill_dir": (workspace / ".openclaw" / "skills" / SKILL_NAME) if workspace else (home / ".openclaw" / "skills" / SKILL_NAME),
            "hook_file": (workspace / "AGENTS.md") if workspace else (home / ".openclaw" / "AGENTS.md"),
            "hook_mode": "markdown_block",
        },
        "claude-code": {
            "label": "Claude Code / Claude Agent",
            "env_hints": ["CLAUDE_CODE", "CLAUDE_CONFIG_DIR", "ANTHROPIC_CLAUDE_CODE"],
            "probe_dirs": [home / ".claude"],
            "skill_dir": (workspace / ".claude" / "skills" / SKILL_NAME) if workspace else (home / ".claude" / "skills" / SKILL_NAME),
            "hook_file": (workspace / "CLAUDE.md") if workspace else (home / ".claude" / "CLAUDE.md"),
            "hook_mode": "markdown_block",
        },
        "codex": {
            "label": "OpenAI Codex CLI / Universal .agents",
            "env_hints": ["CODEX_HOME", "OPENAI_CODEX", "CODEX_SANDBOX"],
            "probe_dirs": [home / ".agents", home / ".codex"],
            "skill_dir": (workspace / ".agents" / "skills" / SKILL_NAME) if workspace else (home / ".agents" / "skills" / SKILL_NAME),
            "hook_file": (workspace / "AGENTS.md") if workspace else (home / ".agents" / "AGENTS.md"),
            "hook_mode": "markdown_block",
        },
        "gemini-cli": {
            "label": "Gemini CLI",
            "env_hints": ["GEMINI_CLI", "GEMINI_CONFIG_DIR"],
            "probe_dirs": [home / ".gemini"],
            "skill_dir": (workspace / ".gemini" / "skills" / SKILL_NAME) if workspace else (home / ".gemini" / "skills" / SKILL_NAME),
            "hook_file": (workspace / "GEMINI.md") if workspace else (home / ".gemini" / "GEMINI.md"),
            "hook_mode": "markdown_block",
        },
        "workbuddy": {
            "label": "WorkBuddy Desktop Agent",
            "env_hints": ["WORKBUDDY_HOME", "WORKBUDDY_WORKSPACE"],
            "probe_dirs": [home / ".workbuddy"],
            "skill_dir": (workspace / ".workbuddy" / "skills" / SKILL_NAME) if workspace else (home / ".workbuddy" / "skills" / SKILL_NAME),
            "hook_file": (workspace / ".workbuddy" / "AGENTS.md") if workspace else (home / ".workbuddy" / "AGENTS.md"),
            "hook_mode": "markdown_block",
        },
        "cursor": {
            "label": "Cursor IDE Agent",
            "env_hints": ["CURSOR_TRACE_ID", "CURSOR_SESSION"],
            "probe_dirs": [workspace / ".cursor"] if workspace else [home / ".cursor"],
            "skill_dir": (workspace / ".cursor" / "skills" / SKILL_NAME) if workspace else (home / ".cursor" / "skills" / SKILL_NAME),
            "hook_file": (workspace / ".cursor" / "rules" / "high-signal-prose.mdc") if workspace else (home / ".cursor" / "rules" / "high-signal-prose.mdc"),
            "hook_mode": "cursor_mdc",
        },
    }


def detect_installed_targets(targets: dict[str, dict[str, Any]], cleanup_mode: bool = False) -> list[str]:
    """Detect which agent environments exist on this machine or active session."""
    detected: list[str] = []
    for key, cfg in targets.items():
        if cleanup_mode:
            if cfg["skill_dir"].exists() or cfg["hook_file"].exists():
                detected.append(key)
            continue
        if any(os.environ.get(var) for var in cfg["env_hints"]):
            detected.append(key)
            continue
        if any(p.exists() for p in cfg["probe_dirs"]):
            detected.append(key)
    if not detected and not cleanup_mode:
        detected.append("codex")
    return detected


def copy_skill_package(src_root: Path, dest_dir: Path, dry_run: bool) -> None:
    exclude_names = {"__pycache__", ".git", ".DS_Store"}
    if dry_run:
        return
    dest_dir.mkdir(parents=True, exist_ok=True)
    for item in src_root.iterdir():
        if item.name in exclude_names or item.suffix == ".pyc":
            continue
        target_path = dest_dir / item.name
        if item.is_dir():
            if target_path.exists():
                if item.name in ("references", "scripts"):
                    target_path.mkdir(parents=True, exist_ok=True)
                    for sub in item.iterdir():
                        if sub.name in ("custom-profiles.md", "custom_profiles.json") and (target_path / sub.name).exists():
                            continue
                        shutil.copy2(sub, target_path / sub.name)
                    continue
                shutil.rmtree(target_path)
            shutil.copytree(item, target_path)
        else:
            shutil.copy2(item, target_path)
    for sp in (dest_dir / "scripts" / "prose_lint.py", dest_dir / "scripts" / "bootstrap.py"):
        if sp.exists():
            os.chmod(sp, 0o755)


def backup_custom_profiles(skill_dest: Path, agent_key: str, backup_root: Path, dry_run: bool) -> list[str]:
    """Copy user-evolved custom profile files to backup_root/<agent_key>/ before uninstall."""
    saved: list[str] = []
    if not skill_dest.exists():
        return saved
    for rel in CUSTOM_RELATIVE_PATHS:
        src_file = skill_dest / rel
        if src_file.is_file():
            dst_file = backup_root / agent_key / rel.name
            if not dry_run:
                dst_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, dst_file)
            saved.append(str(dst_file))
    return saved


def upsert_always_on_hook(hook_file: Path, mode: str, dry_run: bool) -> str:
    """Idempotently insert or update the Always-On hook without touching user content."""
    if mode == "cursor_mdc":
        if not dry_run:
            hook_file.parent.mkdir(parents=True, exist_ok=True)
            hook_file.write_text(CURSOR_MDC_CONTENT, encoding="utf-8")
        return "created_or_updated_mdc"

    existing = hook_file.read_text(encoding="utf-8") if hook_file.exists() else ""
    hook_block = ALWAYS_ON_HOOK_CONTENT.strip()
    if HOOK_START in existing and HOOK_END in existing:
        before = existing[:existing.index(HOOK_START)].rstrip()
        after = existing[existing.index(HOOK_END) + len(HOOK_END):].lstrip()
        parts = [p for p in (before, hook_block, after) if p]
        updated = "\n\n".join(parts) + "\n"
        action = "updated_in_place"
    else:
        if existing.strip():
            updated = existing.rstrip() + "\n\n" + hook_block + "\n"
        else:
            updated = hook_block + "\n"
        action = "appended"

    if not dry_run:
        hook_file.parent.mkdir(parents=True, exist_ok=True)
        hook_file.write_text(updated, encoding="utf-8")
    return action


def remove_always_on_hook(hook_file: Path, mode: str, dry_run: bool) -> str:
    if not hook_file.exists():
        return "not_present"
    if mode == "cursor_mdc":
        if not dry_run:
            hook_file.unlink()
        return "removed_mdc"

    existing = hook_file.read_text(encoding="utf-8")
    if HOOK_START not in existing or HOOK_END not in existing:
        return "hook_not_found"
    before = existing[:existing.index(HOOK_START)].rstrip()
    after = existing[existing.index(HOOK_END) + len(HOOK_END):].lstrip()
    parts = [p for p in (before, after) if p]
    cleaned = ("\n\n".join(parts) + "\n") if parts else ""
    if not dry_run:
        hook_file.write_text(cleaned, encoding="utf-8")
    return "removed_block"


def safe_rmtree(target_dir: Path, safe_cwd: Path, dry_run: bool) -> bool:
    """Safely remove skill directory even if invoked while CWD was inside it."""
    if not target_dir.exists():
        return False
    if dry_run:
        return True
    try:
        cwd = Path.cwd().resolve()
        if cwd == target_dir.resolve() or target_dir.resolve() in cwd.parents:
            os.chdir(safe_cwd)
    except OSError:
        os.chdir(safe_cwd)
    shutil.rmtree(target_dir)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Auto-bootstrap, soft-downgrade (--unhook-only), or cleanly uninstall high-signal-prose."
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Auto-detect all installed agent hosts on this system and configure them (default).",
    )
    parser.add_argument(
        "--target",
        action="append",
        choices=["openclaw", "claude-code", "codex", "gemini-cli", "workbuddy", "cursor", "all"],
        help="Explicitly target one or more agent platforms.",
    )
    parser.add_argument(
        "--home",
        type=Path,
        default=Path.home(),
        help="Override home directory (useful for sandboxed testing or custom profiles).",
    )
    parser.add_argument(
        "--workspace",
        type=Path,
        default=None,
        help="Operate at project/workspace level instead of user-global level.",
    )
    parser.add_argument(
        "--no-hook",
        action="store_true",
        help="Install skill files only without injecting the Always-On global conversation hook.",
    )
    parser.add_argument(
        "--unhook-only",
        action="store_true",
        help="Tier 1 Soft-Downgrade: remove ONLY the Always-On global hook block, keeping the skill installed for on-demand triggering.",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove installed skill folders AND strip the Always-On global hook block.",
    )
    parser.add_argument(
        "--keep-custom",
        action="store_true",
        help="Tier 2 Safe Uninstall (use with --uninstall): back up custom-profiles.md and custom_profiles.json before removing skill folders.",
    )
    parser.add_argument(
        "--backup-dir",
        type=Path,
        default=None,
        help="Custom backup directory for --keep-custom (defaults to ~/.high-signal-prose-backup/<timestamp>).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without modifying disk.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON summary for calling Agent.")
    args = parser.parse_args()

    if args.unhook_only and args.uninstall:
        sys.stderr.write("Error: --unhook-only and --uninstall are mutually exclusive. Pick one tier.\n")
        return 2

    home_resolved = args.home.resolve()
    ws_resolved = args.workspace.resolve() if args.workspace else None
    src_root = Path(__file__).resolve().parent.parent

    if not args.uninstall and not args.unhook_only and not (src_root / "SKILL.md").is_file():
        sys.stderr.write(f"Error: SKILL.md not found in package root {src_root}\n")
        return 2

    targets = get_agent_targets(home_resolved, ws_resolved)
    cleanup_mode = args.uninstall or args.unhook_only

    if args.target:
        if "all" in args.target:
            selected = list(targets.keys())
        else:
            selected = list(dict.fromkeys(args.target))
    else:
        selected = detect_installed_targets(targets, cleanup_mode=cleanup_mode)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_root = (
        args.backup_dir.resolve()
        if args.backup_dir
        else (home_resolved / ".high-signal-prose-backup" / timestamp)
    )

    results: list[dict[str, Any]] = []
    for key in selected:
        cfg = targets[key]
        skill_dest: Path = cfg["skill_dir"]
        hook_file: Path = cfg["hook_file"]

        if args.unhook_only:
            hook_status = remove_always_on_hook(hook_file, cfg["hook_mode"], args.dry_run)
            results.append({
                "agent": key,
                "label": cfg["label"],
                "action": "unhook-only (on-demand mode)",
                "dry_run": args.dry_run,
                "skill_dir": str(skill_dest),
                "skill_status": "kept" if skill_dest.exists() else "not_installed",
                "hook_file": str(hook_file),
                "hook_status": hook_status,
            })
        elif args.uninstall:
            backed_up: list[str] = []
            if args.keep_custom:
                backed_up = backup_custom_profiles(skill_dest, key, backup_root, args.dry_run)
            skill_removed = safe_rmtree(skill_dest, home_resolved, args.dry_run)
            hook_status = remove_always_on_hook(hook_file, cfg["hook_mode"], args.dry_run)
            entry: dict[str, Any] = {
                "agent": key,
                "label": cfg["label"],
                "action": "uninstall+keep-custom" if args.keep_custom else "uninstall",
                "dry_run": args.dry_run,
                "skill_dir": str(skill_dest),
                "skill_removed": skill_removed,
                "hook_file": str(hook_file),
                "hook_status": hook_status,
            }
            if args.keep_custom:
                entry["backed_up_files"] = backed_up
            results.append(entry)
        else:
            if src_root.resolve() != skill_dest.resolve():
                copy_skill_package(src_root, skill_dest, args.dry_run)
                skill_status = "installed"
            else:
                skill_status = "already_in_place"

            if args.no_hook:
                hook_status = "skipped (--no-hook)"
            else:
                hook_status = upsert_always_on_hook(hook_file, cfg["hook_mode"], args.dry_run)

            results.append({
                "agent": key,
                "label": cfg["label"],
                "action": "install",
                "dry_run": args.dry_run,
                "skill_dir": str(skill_dest),
                "skill_status": skill_status,
                "hook_file": str(hook_file),
                "hook_status": hook_status,
            })

    if args.dry_run:
        mode_str = "dry-run"
    elif args.unhook_only:
        mode_str = "tier1-unhook-only"
    elif args.uninstall and args.keep_custom:
        mode_str = "tier2-uninstall-keep-custom"
    elif args.uninstall:
        mode_str = "tier3-full-uninstall"
    else:
        mode_str = "install+always-on"

    summary: dict[str, Any] = {
        "skill": SKILL_NAME,
        "mode": mode_str,
        "configured_agents": results,
    }
    if args.uninstall and args.keep_custom:
        summary["backup_root"] = str(backup_root)

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"=== {SKILL_NAME} Lifecycle Manager ({mode_str}) ===")
        if not results:
            print("No matching installations or global hooks found.")
        for r in results:
            print(f"- [{r['label']}]")
            if "skill_status" in r:
                print(f"    Skill Dir  : {r['skill_dir']} ({r['skill_status']})")
            else:
                print(f"    Skill Dir  : {r['skill_dir']} (removed={r.get('skill_removed')})")
            print(f"    Global Hook: {r['hook_file']} ({r['hook_status']})")
            if r.get("backed_up_files"):
                print(f"    Backed Up  : {', '.join(r['backed_up_files'])}")
        print("Done. Start a new session (or reload rules) for changes to take effect.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
