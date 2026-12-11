# Custom Evolved Profiles (热插拔自进化文体扩展库)

This file stores user-evolved and domain-specific genre profiles captured via the Self-Evolution Protocol. It is separated from core reference files so upstream skill updates never overwrite local adaptations.

## How Evolution Entries Work

When the user rolls back an over-aggressive edit (Diff-Driven Learning) or repeats a synthesized 4-Axis genre twice, ask once in a single closing sentence whether to solidify the pattern. Upon confirmation:

1. Append the profile specification below using the template.
2. Add the corresponding threshold and `keywords` entry to `scripts/custom_profiles.json` so `prose_lint.py --profile auto` detects and lints it automatically without editing Python code.

---

## Pre-Seeded Reference Examples (Ready to Activate or Customize)

### `voiceover` (Video / Podcast Commentary Script | 口播与视频评论稿)
- **4-Axis Signature:** `directional` | `spoken-audio` | `outcome-only` | `cross-functional-exec`
- **Auto-Detect Signals:** `口播`, `逐字稿`, `视频脚本`, `讲稿`, `B站`, `抖音`, `YouTube script`, `voiceover`, `podcast`
- **Exemptions:** Conversational short-sentence rhythm, rhetorical questions that pivot directly into evidence, concrete factual juxtaposition.
- **Kill-List:** Markdown tables (unreadable on teleprompters), written bureaucratic connectives (`综上所述`, `总而言之`, `值得注意的是`), formulaic contrast clichés (`不是...而是...`), and manufactured panic phrases (`细思极恐`, `震碎常识`).
- **Redlines:** ZH avg sentence <= 26 chars (max 44); EN avg sentence <= 15 words (max 25); `的` ratio <= 3.6%; bullet share <= 10%.

### `postmortem` (Incident Postmortem & Forensic Review | 故障复盘与安全取证报告)
- **4-Axis Signature:** `strict-contract` | `skim-decide` | `forensic-timeline` | `domain-peer`
- **Auto-Detect Signals:** `故障复盘`, `事故复盘`, `Postmortem`, `RCA`, `根因分析`, `时间线`, `MTTR`, `回滚`
- **Exemptions:** Opening BLUF impact summary, exact minute-by-minute chronological timeline (exempted from "effort diary" pruning), passive state descriptions, exact log/error identifiers.
- **Kill-List:** Blame-shifting hedging, unquantified action items (`加强监控`, `提升意识`, `improve reliability` without concrete alert rule, owner, and deadline).
- **Redlines:** ZH avg sentence <= 36 chars (max 64); vague modifiers = `ERROR` blocker; BLUF opening overlap exempt.
