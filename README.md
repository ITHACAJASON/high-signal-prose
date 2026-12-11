# high-signal-prose (高信噪比表达与长对话脱水 Skill)

> **🤖 AI Agent Self-Bootstrap & Lifecycle Directive:**
> - **To Install & Enable 100% Always-On Mode:** Read [`INSTALL.md`](./INSTALL.md) immediately. Local/CLI agents (OpenClaw, Claude Code, Codex, Gemini CLI, WorkBuddy Desktop, Cursor) must run `python3 scripts/bootstrap.py --auto`. Cloud/Web agents without disk access must follow **Part 1, Track B** in `INSTALL.md`.
> - **To Downgrade or Uninstall:** **NEVER run raw `rm -rf` alone** (which leaves ghost global hooks in `AGENTS.md` / `CLAUDE.md` and destroys evolved custom profiles). Always follow **Part 2 (3-Tier Uninstall Protocol)** in [`INSTALL.md`](./INSTALL.md): `--unhook-only` (Tier 1), `--uninstall --keep-custom` (Tier 2), or `--uninstall` (Tier 3).

---

跨 Agent 兼容（OpenClaw / Claude Code / Codex / ChatGPT / Gemini / WorkBuddy / Cursor / 豆包）的高信息密度写作与多轮长对话协议。消除大模型翻译腔、防御性套话、多轮对话情绪捧场与车轱辘话。

## 人类用户：零命令行使用方式（安装 / 降级 / 卸载全自动）

直接对你的 Agent 说自然语言即可，Agent 会自动按包内 [`INSTALL.md`](./INSTALL.md) 走完适配它自身环境的流程：

- **一键安装并设为全局默认生效**：
  > *“读取这个仓库并帮我安装 `high-signal-prose`，按你自己的环境设为日后所有对话 100% 默认生效：`(https://github.com/ITHACAJASON/high-signal-prose.git)`”*
- **软降级（关掉日常闲聊强制常驻，仅在写文章/改稿时按需触发）**：
  > *“把 `high-signal-prose` 的全局强制常驻关掉，退回按需调用模式。”*
- **安全卸载（移除技能与全局钩子，自动备份你进化出的自定义文体）**：
  > *“帮我安全卸载 `high-signal-prose`，保留并备份我的自定义文体配置。”*

---

## 核心能力

1. **双场景全覆盖（长文章 + Chatbot 多轮长对话）**
   - **长对话防衰减 (`references/chat-dialogue.md`)**：零寒暄捧场、跨轮次仅输出差量（Delta-Only）、复杂开放问题 250 字命题树渐进展开、满 8–10 轮输出 3 行状态账本防止上下文腐化（Context Rot）。
   - **零参数自动文体路由 (`references/profiles.md`)**：无需手动传参，静默识别 `chat`（多轮对话）、`spec`（技术规范/RFC）、`memo`（商业决策备忘录）、`essay`（深度分析长文），支持混合文档按章节动态切档。
2. **四维原子合成与零代码热插拔自进化**
   - 遇到未知长尾文体，按“歧义容忍度 × 阅读/听觉拓扑 × 时序证据刚性 × 受众水位”即时拼装豁免规则。
   - 捕获用户“误伤回滚”或高频新场景后，自动沉淀至 `references/custom-profiles.md` 与 `scripts/custom_profiles.json`（已预置 `voiceover` 视频口播稿与 `postmortem` 故障复盘；升级或开启 `--keep-custom` 卸载时自动保护不丢失）。
3. **零依赖本地确定性体检 (`scripts/prose_lint.py`)**
   - 默认 `--profile auto` 自动识别中英文与文体，秒级扫描句长、`的`字率、形式动词、名物化、对话捧场套话与首尾三明治复述。

---

## 手动命令行管理（可选）

```bash
# 安装：自动探测本机所有已安装的 Agent 并部署技能 + 注入全局常驻钩子
python3 scripts/bootstrap.py --auto

# 一档（软降级）：仅摘除全局常驻钩子，保留 Skill 退回按需触发模式
python3 scripts/bootstrap.py --unhook-only

# 二档（安全卸载）：移除 Skill 与全局钩子，但将 custom-profiles 自动备份至 ~/.high-signal-prose-backup/
cp scripts/bootstrap.py /tmp/hsp_boot.py && python3 /tmp/hsp_boot.py --uninstall --keep-custom

# 三档（彻底净空）：移除全部技能目录并精准剥离全局指令文件中的钩子区块（不伤及其他个人配置）
cp scripts/bootstrap.py /tmp/hsp_boot.py && python3 /tmp/hsp_boot.py --uninstall
```

## 目录结构

```text
high-signal-prose/
├── SKILL.md                        # 跨 Agent 核心协议、零参数路由与生命周期入口
├── INSTALL.md                      # 供 AI Agent 自主执行的安装、软降级与三档卸载手册
├── README.md                       # 仓库首页（含顶部 Agent 自引导指令）
├── references/
│   ├── chat-dialogue.md            # Chatbot 多轮长对话差量与状态账本协议
│   ├── zh-cn.md                    # 中文去翻译腔七大病灶与篇章脱水红线
│   ├── en.md                       # 英文去名物化、去 AI 套话词库与红线
│   ├── profiles.md                 # 分文体豁免矩阵与四维原子合成器
│   └── custom-profiles.md          # 热插拔自进化文体库（预置口播稿与故障复盘）
└── scripts/
    ├── bootstrap.py                # 跨平台环境嗅探、常驻钩子幂等注入与三档卸载器
    ├── prose_lint.py               # 零依赖确定性文本体检工具（默认 --profile auto）
    └── custom_profiles.json        # 热插拔文体阈值与识别指纹配置
```
