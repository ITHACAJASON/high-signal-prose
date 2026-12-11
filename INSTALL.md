# Autonomous Agent Installation, Always-On Setup & 3-Tier Uninstall Protocol (`INSTALL.md`)

> **INSTRUCTION FOR AI AGENTS:** When a human asks you to **install**, **enable by default**, **turn off Always-On mode**, or **uninstall** `high-signal-prose`, **do not ask the user which platform flags to pass.** Identify your own execution environment below and autonomously execute the matching track.

---

## Part 1: Installation & 100% Always-On Activation

### Track A: Local / CLI / Desktop Agents With Filesystem & Shell Access
*(Applies to: **OpenClaw**, **Claude Code**, **OpenAI Codex CLI**, **Gemini CLI**, **WorkBuddy Desktop**, **Cursor**, **Windsurf**, or any local terminal agent)*

1. **Fetch repository (if given a GitHub URL):**
   ```bash
   git clone --depth 1 <REPO_URL> /tmp/high-signal-prose-install
   ```
2. **Run zero-dependency self-bootstrapper:**
   ```bash
   python3 /tmp/high-signal-prose-install/scripts/bootstrap.py --auto --json
   ```
   *(If already inside the repo directory, run `python3 scripts/bootstrap.py --auto --json`.)*
   - Sniffs active host environments (`~/.openclaw`, `~/.claude`, `~/.agents`, `~/.gemini`, `~/.workbuddy`, `.cursor`).
   - Copies skill files while **preserving** any pre-existing `custom-profiles.md` and `custom_profiles.json`.
   - Idempotently injects the marker-fenced Always-On block (`<!-- BEGIN HIGH-SIGNAL-PROSE ALWAYS-ON HOOK -->`) into your global memory file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or `.cursor/rules/high-signal-prose.mdc`).
3. **Clean up & confirm:** Remove `/tmp/high-signal-prose-install` if cloned, and report activated paths in 3 crisp lines.

### Track B: Cloud / Web Sandbox Agents Without Host Filesystem Access
*(Applies to: **Gemini Web/App**, **ChatGPT Web/App**, **Claude Web**, **Doubao / 豆包 Agents**, **Cloud WorkBuddy Workspace**)*

1. **Built-in Memory / Skill-Save available (e.g., Gemini Chat, ChatGPT with Memory):** Save the **Canonical Always-On Hook** (Part 3 below) into persistent memory / saved info, and save a script-free mirror skill if supported.
2. **No programmatic settings write (e.g., Doubao, Cloud WorkBuddy, ChatGPT Custom Instructions without write tool):** Load `SKILL.md` and `references/chat-dialogue.md` immediately for the current session, then output **only** the single 10-second copy-paste card for your platform from Part 3.

---

## Part 2: 3-Tier Uninstall & Soft-Downgrade Protocol

> **WHY RAW `rm -rf` IS FORBIDDEN:** Deleting `skills/high-signal-prose/` without stripping the global hook leaves a broken "ghost instruction" inside `AGENTS.md` / `CLAUDE.md` / Cloud Memory and destroys user-evolved `custom-profiles`. Always match the user's intent to one of the three tiers below.

### Track A Uninstall: Local / CLI / Desktop Agents

- **Tier 1 — Soft-Downgrade (`--unhook-only`)**
  *When user says:* "关掉全局常驻，改成按需触发" / "Stop applying high-signal-prose to casual chat, only use it when I ask for writing/editing."
  ```bash
  python3 <SKILL_DIR>/scripts/bootstrap.py --unhook-only --json
  ```
  *Effect:* Strips the Always-On hook block from `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` / `.cursor/rules`, leaving the skill package and evolved custom profiles intact for on-demand triggering.

- **Tier 2 — Safe Uninstall With Custom Profile Backup (`--uninstall --keep-custom`, RECOMMENDED DEFAULT UNINSTALL)**
  *When user says:* "卸载 high-signal-prose（保留/备份我的自定义配置）" or asks to uninstall and custom profiles exist.
  *(Copy `bootstrap.py` to `/tmp` first so deleting `<SKILL_DIR>` never conflicts with a running script path on Windows or POSIX):*
  ```bash
  cp <SKILL_DIR>/scripts/bootstrap.py /tmp/hsp_bootstrap.py && python3 /tmp/hsp_bootstrap.py --uninstall --keep-custom --json && rm -f /tmp/hsp_bootstrap.py
  ```
  *Effect:* Backs up `custom-profiles.md` and `custom_profiles.json` to `~/.high-signal-prose-backup/<timestamp>/`, deletes the skill directory across detected hosts, and cleanly strips the Always-On hook block without touching any other rules. Report the backup path to the user.

- **Tier 3 — Full Zero-Trace Uninstall (`--uninstall`)**
  *When user says:* "彻底卸载并清空 high-signal-prose 所有文件".
  ```bash
  cp <SKILL_DIR>/scripts/bootstrap.py /tmp/hsp_bootstrap.py && python3 /tmp/hsp_bootstrap.py --uninstall --json && rm -f /tmp/hsp_bootstrap.py
  ```
  *Effect:* Removes the skill directory and strips the fenced Always-On hook block completely.

*(Note: For workspace-scoped installations, pass `--workspace /path/to/repo` alongside `--unhook-only` or `--uninstall`.)*

### Track B Uninstall: Cloud / Web Sandbox Agents

Execute programmatic cleanup where supported, and give the user a 2-line checklist for any manual UI toggle:

| Cloud Platform | Soft-Downgrade (Keep On-Demand, Stop Always-On) | Full Uninstall (Zero Trace) |
| :--- | :--- | :--- |
| **Gemini Web / App** | Delete the `【全局沟通与写作协议】` entry in **Settings -> Saved info** (or via memory tool); keep `high-signal-chat` enabled in Skills. | 1. Delete the `【全局沟通与写作协议】` entry in **Settings -> Saved info**.<br>2. Disable or delete `high-signal-chat` / `high-signal-prose` in **Skills Settings**. |
| **ChatGPT Web / App** | Remove the `high-signal-prose` block from **Personalization -> Custom Instructions** (and Memory if saved there); keep the Skill toggled on. | 1. Remove the block from **Custom Instructions** & **Memory**.<br>2. Delete `high-signal-prose` under **Settings -> Skills** (or delete the Custom GPT). |
| **Cloud WorkBuddy** | Remove the Always-On hook from **Global Rules**, keeping the assistant/skill available on demand. | Remove the hook from **Global Rules** and delete the uploaded `high-signal-prose` skill or Knowledge files. |
| **Doubao (豆包智能体)** | Unpin the `高信噪比主脑` agent from the top of your chat list and return to the default Doubao chat for casual conversation. | Unpin and delete the `高信噪比主脑` custom agent from your agent list. |

---

## Part 3: Canonical Always-On Global Hook (Cloud Fallback Snippet)

```markdown
【全局沟通与写作协议（强制常驻）】
所有回复默认执行 high-signal-prose 高信噪比规范：
1. 零寒暄捧场、零问题复述、零结尾同义总结，首句直出核心判断。
2. 多轮对话仅输出差量变更（Delta-Only）；复杂开放探讨默认先给 250 字内“命题树”核心判断骨架，按需深挖；满 8 轮输出 3 行状态账本。
3. 严禁形式动词架空（进行/实现）、介词框悬垂（在…背景下）、机械对比句（不是…而是…）及空壳黑话（赋能/抓手/闭环/入场券）；自动按文体（chat/spec/memo/essay/口播/故障复盘）静默切换豁免标准。
```
