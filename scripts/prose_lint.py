#!/usr/bin/env python3
"""Deterministic prose linter with zero-parameter auto-genre routing & hot-pluggable profiles.

Zero external dependencies. Automatically detects language (zh/en), document or
section-level genre (spec, memo, essay, general, plus evolved profiles in
custom_profiles.json), and scans for LLM meta-signposts, translationese dummy
verbs, nominalizations, sentence-length bloat, `的` density, vague modifiers,
bullet fragmentation, and sandwich paragraph repetition.

Usage:
    python3 scripts/prose_lint.py draft.md                 # --profile auto --lang auto
    cat draft.md | python3 scripts/prose_lint.py - --json
    python3 scripts/prose_lint.py rfc.md --section-routing
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

BUILTIN_PROFILES: dict[str, dict[str, Any]] = {
    "chat": {
        "description": "Multi-turn interactive chatbot replies (zero sycophancy, delta-only, crisp sentences)",
        "zh_avg_sent": 30,
        "zh_max_sent": 50,
        "zh_de_ratio": 0.040,
        "en_avg_sent": 17,
        "en_max_sent": 28,
        "passive_exempt": False,
        "bluf_exempt": False,
        "bullet_ratio_cap": None,
        "forbid_tables": False,
        "vague_severity": "WARN",
        "keywords": [
            "上一轮", "刚才", "你提到", "增量变更", "已锁定", "待决分歧",
            "delta", "previous turn", "locked decisions", "open fork",
        ],
    },
    "general": {
        "description": "Balanced high-signal default",
        "zh_avg_sent": 38,
        "zh_max_sent": 62,
        "zh_de_ratio": 0.045,
        "en_avg_sent": 22,
        "en_max_sent": 35,
        "passive_exempt": False,
        "bluf_exempt": False,
        "bullet_ratio_cap": None,
        "forbid_tables": False,
        "vague_severity": "WARN",
        "keywords": [],
    },
    "spec": {
        "description": "Technical specifications, RFCs, architecture & security protocols",
        "zh_avg_sent": 45,
        "zh_max_sent": 80,
        "zh_de_ratio": 0.052,
        "en_avg_sent": 26,
        "en_max_sent": 45,
        "passive_exempt": True,
        "bluf_exempt": False,
        "bullet_ratio_cap": None,
        "forbid_tables": False,
        "vague_severity": "ERROR",
        "keywords": [
            "本规范", "本协议", "状态机", "不变量", "接口", "字段", "令牌", "鉴权",
            "必须", "禁止", "不得", "载荷", "超时", "熔断", "作用域",
            "rfc", "must not", "shall", "invariant", "payload", "endpoint",
            "schema", "state transition", "err_", "latency budget", "token scope",
        ],
    },
    "memo": {
        "description": "Executive decision memos, 6-pagers, ROI & rollout proposals",
        "zh_avg_sent": 32,
        "zh_max_sent": 52,
        "zh_de_ratio": 0.038,
        "en_avg_sent": 18,
        "en_max_sent": 28,
        "passive_exempt": False,
        "bluf_exempt": True,
        "bullet_ratio_cap": None,
        "forbid_tables": False,
        "vague_severity": "ERROR",
        "keywords": [
            "决策建议", "bluf", "方案 a", "方案 b", "方案a", "方案b", "工期",
            "人月", "工作日", "预算", "翻转阈值", "落地权责", "立项", "roi",
            "decision", "recommendation", "option a", "option b", "headcount",
            "rollout", "owner", "milestone", "cost savings", "flip threshold",
        ],
    },
    "essay": {
        "description": "Deep analytical essays, mechanism critiques & industry commentary",
        "zh_avg_sent": 42,
        "zh_max_sent": 72,
        "zh_de_ratio": 0.045,
        "en_avg_sent": 25,
        "en_max_sent": 42,
        "passive_exempt": False,
        "bluf_exempt": False,
        "bullet_ratio_cap": 0.20,
        "forbid_tables": False,
        "vague_severity": "WARN",
        "keywords": [
            "底层", "成因", "机制", "二阶", "悖论", "结构性", "失效边界", "博弈",
            "演进", "范式", "同构", "注意力", "认知",
            "mechanism", "second-order", "paradox", "structural", "incentive",
            "isomorphic", "failure boundary", "trade-off", "epistemic",
        ],
    },
}

ZH_BANNED_PHRASES: list[str] = [
    "综上所述", "总而言之", "总的来说", "由此可见", "值得注意的是",
    "需要指出的是", "不难发现", "众所周知", "毋庸置疑", "显而易见",
    "正如前文所述", "接下来让我们", "本文将从以下", "令人细思极恐",
    "背脊发凉", "震碎常识", "大跌眼镜", "史无前例", "堪称颠覆",
    "寻求合理的动态平衡", "寻求一种动态平衡",
    "非常好的问题", "这是个好问题", "这个问题非常切中要害", "正如你刚才提到",
    "正如您所说", "希望这能帮到你", "希望以上内容对你有帮助", "如果你有任何问题，请随时",
    "欢迎随时追问",
]

ZH_BUZZWORDS: list[str] = [
    "赋能", "核心抓手", "重要抓手", "形成闭环", "底层逻辑", "组合拳", "对齐颗粒度",
]

ZH_DUMMY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "dummy-verb-nominalization",
        re.compile(r"(?:进行|实现|开展|予以|加以)(?:了|着|过)?[\u4e00-\u9fff]{1,8}的[\u4e00-\u9fff]{2,4}"),
    ),
    (
        "dangling-prep-frame",
        re.compile(r"在[\u4e00-\u9fff，、]{2,18}的(?:背景|框架|视角|前提|语境|维度|基础)(?:下|上)"),
    ),
    (
        "western-passive",
        re.compile(r"被(?:认为是|设计用来|用于解决|进一步放大|广泛视为)"),
    ),
]

ZH_VAGUE_MODIFIERS: dict[str, list[str]] = {
    "common": ["显著提升", "大幅降低", "极大地", "诸多挑战", "大量研究表明", "在很大程度上"],
    "strict": ["尽快", "适当", "较高", "较好", "稳步推进", "加强联动", "协同推进", "及时处理"],
}

EN_BANNED_PHRASES: list[str] = [
    "it is important to note", "it is worth noting", "it is worth mentioning",
    "it should be noted that", "there is no doubt that", "needless to say",
    "in today's fast-paced", "in today's rapidly evolving", "in conclusion",
    "to sum up", "all in all", "as mentioned earlier", "in this article, we will",
    "let's delve into", "delve into", "rich tapestry", "testament to",
    "strike a careful balance", "strike a dynamic balance",
    "great question", "that's a great question", "excellent question",
    "you nailed a key point", "as you rightly pointed out", "i hope this helps",
    "hope this helps!", "feel free to ask if you have", "let me know if you have any other questions",
]

EN_CLICHE_WORDS: re.Pattern[str] = re.compile(
    r"\b(delve|delves|delving|tapestry|underscores|underscoring|pivotal|multifaceted|seamlessly|realm)\b",
    re.IGNORECASE,
)

EN_NOMINALIZATION_PATTERN: re.Pattern[str] = re.compile(
    r"\b(perform|performs|performed|conduct|conducts|conducted|achieve|achieves|achieved|facilitate|facilitates|make|makes)\s+"
    r"(?:a\s+|an\s+|the\s+)?[a-z]+(?:tion|ment|ance|ence)\s+of\b",
    re.IGNORECASE,
)

EN_PASSIVE_PATTERN: re.Pattern[str] = re.compile(
    r"\b(is|are|was|were)\s+(considered|designed|observed|seen|believed|thought)\s+to\b",
    re.IGNORECASE,
)

EN_VAGUE_MODIFIERS: dict[str, re.Pattern[str]] = {
    "common": re.compile(
        r"\b(significantly|substantially|numerous|various|cutting-edge|world-class)\b",
        re.IGNORECASE,
    ),
    "strict": re.compile(
        r"\b(promptly|appropriately|as soon as possible|seamless|robust|synergy|align closely)\b",
        re.IGNORECASE,
    ),
}

FENCE_RE = re.compile(r"^\s*(```|~~~)")
TABLE_RE = re.compile(r"^\s*\|.*\|\s*$")
HEADING_RE = re.compile(r"^\s*(#{1,6})\s+(.*)$")
BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
ZH_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")
EN_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?")


def load_all_profiles(custom_path: Path | None = None) -> dict[str, dict[str, Any]]:
    profiles = {k: dict(v) for k, v in BUILTIN_PROFILES.items()}
    candidates = [custom_path] if custom_path else [Path(__file__).resolve().parent / "custom_profiles.json"]
    for path in candidates:
        if path and path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                raw_map = data.get("profiles", data)
                for name, cfg in raw_map.items():
                    merged = dict(BUILTIN_PROFILES["general"])
                    merged.update(cfg)
                    profiles[name] = merged
            except Exception as exc:
                sys.stderr.write(f"Warning: failed to parse {path}: {exc}\n")
    return profiles


def strip_code_fences(lines: list[str]) -> list[tuple[int, str]]:
    kept: list[tuple[int, str]] = []
    in_fence = False
    fence_marker = ""
    for idx, raw in enumerate(lines, start=1):
        m = FENCE_RE.match(raw)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
            continue
        if not in_fence:
            kept.append((idx, raw.rstrip("\n")))
    return kept


def detect_language(text: str) -> str:
    zh_count = len(ZH_CHAR_RE.findall(text))
    en_count = len(EN_WORD_RE.findall(text))
    return "zh" if zh_count >= max(20, en_count * 0.6) else "en"


def auto_detect_profile(text: str, profiles: dict[str, dict[str, Any]]) -> tuple[str, dict[str, int]]:
    """Infer best-fit genre profile from lexical, structural, and modal fingerprints."""
    lower = text.lower()
    lines = [ln for ln in text.splitlines() if ln.strip()]
    table_lines = sum(1 for ln in lines if TABLE_RE.match(ln))
    bullet_lines = sum(1 for ln in lines if BULLET_RE.match(ln))
    prose_lines = [ln for ln in lines if not TABLE_RE.match(ln) and not HEADING_RE.match(ln) and not BULLET_RE.match(ln)]

    scores: dict[str, int] = {}
    for name, cfg in profiles.items():
        if name == "general":
            continue
        score = 0
        for kw in cfg.get("keywords", []):
            if kw.lower() in lower:
                score += 2
        scores[name] = score

    # Structural boosts
    if re.search(r"\b(MUST|SHALL|SHOULD|REQUIRED|ERR_[A-Z_]+)\b", text) or re.search(r"(必须|禁止|不得|本规范|派生令牌)", text):
        scores["spec"] = scores.get("spec", 0) + 3
    if table_lines >= 3 and re.search(r"(方案|预算|工期|人月|BLUF|决策|Option|ROI|Owner)", text, re.IGNORECASE):
        scores["memo"] = scores.get("memo", 0) + 4
    if len(prose_lines) >= 2 and bullet_lines <= max(1, len(prose_lines) // 2):
        total_chars = len(ZH_CHAR_RE.findall(text)) + len(EN_WORD_RE.findall(text))
        if total_chars >= 180 and table_lines == 0:
            scores["essay"] = scores.get("essay", 0) + 3

    best_profile = "general"
    best_score = 2  # minimum threshold of 3 points to override general
    for name, sc in scores.items():
        if sc > best_score:
            best_score = sc
            best_profile = name
    return best_profile, scores


def bigrams_zh(s: str) -> set[str]:
    chars = ZH_CHAR_RE.findall(s)
    if len(chars) < 2:
        return set(chars)
    return {chars[i] + chars[i + 1] for i in range(len(chars) - 1)}


def words_en(s: str) -> set[str]:
    stop = {"the", "a", "an", "of", "to", "in", "for", "and", "or", "is", "are", "on", "with", "that", "this", "by"}
    return {w.lower() for w in EN_WORD_RE.findall(s) if w.lower() not in stop and len(w) > 2}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def lint_lines(
    clean_lines: list[tuple[int, str]],
    profile_name: str,
    cfg: dict[str, Any],
    lang: str,
) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []

    def add_issue(severity: str, line_no: int, rule: str, detail: str) -> None:
        issues.append({
            "severity": severity,
            "line": line_no,
            "profile": profile_name,
            "rule": rule,
            "detail": detail,
        })

    total_units = 0
    bullet_units = 0
    dummy_frame_hits = 0
    table_line_hits = 0

    for line_no, line in clean_lines:
        stripped = line.strip()
        if not stripped or HEADING_RE.match(stripped):
            continue
        if TABLE_RE.match(stripped):
            table_line_hits += 1
            if cfg.get("forbid_tables") and table_line_hits == 1:
                add_issue("WARN", line_no, "forbidden-table", f"Profile '{profile_name}' forbids Markdown tables (unsuitable for audio/teleprompter)")
            continue

        unit_len = len(ZH_CHAR_RE.findall(stripped)) if lang == "zh" else len(EN_WORD_RE.findall(stripped))
        total_units += unit_len
        if BULLET_RE.match(line):
            bullet_units += unit_len

        if lang == "zh":
            for phrase in ZH_BANNED_PHRASES:
                if phrase in stripped:
                    add_issue("ERROR", line_no, "banned-signpost", f"Remove meta/filler phrase '{phrase}'")
            for buzz in ZH_BUZZWORDS:
                if buzz in stripped:
                    add_issue("WARN", line_no, "hollow-buzzword", f"Replace buzzword '{buzz}' with concrete action")

            for rule_name, pattern in ZH_DUMMY_PATTERNS:
                if rule_name == "western-passive" and cfg.get("passive_exempt"):
                    continue
                for m in pattern.finditer(stripped):
                    dummy_frame_hits += 1
                    add_issue("WARN", line_no, rule_name, f"Rewrite '{m.group(0)}' with direct active verb")

            for clause in re.split(r"[，。！？；：,.;!?]", stripped):
                if clause.count("的") >= 3:
                    add_issue("WARN", line_no, "stacked-de-chain", f"3+ '的' in one clause: '{clause[:34]}...'")

            vague_list = list(ZH_VAGUE_MODIFIERS["common"])
            if cfg["vague_severity"] == "ERROR":
                vague_list.extend(ZH_VAGUE_MODIFIERS["strict"])
            for v in vague_list:
                if v in stripped:
                    add_issue(cfg["vague_severity"], line_no, "vague-modifier", f"Quantify or state mechanism instead of '{v}'")
        else:
            lower_line = stripped.lower()
            for phrase in EN_BANNED_PHRASES:
                if phrase in lower_line:
                    add_issue("ERROR", line_no, "banned-signpost", f"Remove LLM filler phrase '{phrase}'")
            for m in EN_CLICHE_WORDS.finditer(stripped):
                add_issue("ERROR", line_no, "ai-cliche-word", f"Replace AI cliché '{m.group(0)}'")
            for m in EN_NOMINALIZATION_PATTERN.finditer(stripped):
                dummy_frame_hits += 1
                add_issue("WARN", line_no, "zombie-nominalization", f"Turn '{m.group(0)}' into a direct verb")
            if not cfg.get("passive_exempt"):
                for m in EN_PASSIVE_PATTERN.finditer(stripped):
                    add_issue("WARN", line_no, "evasive-passive", f"Name actor instead of '{m.group(0)}'")

            for m in EN_VAGUE_MODIFIERS["common"].finditer(stripped):
                add_issue(cfg["vague_severity"], line_no, "vague-modifier", f"Quantify '{m.group(0)}'")
            if cfg["vague_severity"] == "ERROR":
                for m in EN_VAGUE_MODIFIERS["strict"].finditer(stripped):
                    add_issue("ERROR", line_no, "vague-modifier", f"Specify hard metric instead of '{m.group(0)}'")

    prose_paragraphs: list[tuple[int, str]] = []
    cur_buf: list[str] = []
    cur_start = clean_lines[0][0] if clean_lines else 1
    for line_no, line in clean_lines:
        stripped = line.strip()
        if not stripped or HEADING_RE.match(stripped) or TABLE_RE.match(stripped):
            if cur_buf:
                prose_paragraphs.append((cur_start, " ".join(cur_buf)))
                cur_buf = []
            continue
        if not cur_buf:
            cur_start = line_no
        cur_buf.append(BULLET_RE.sub("", stripped))
    if cur_buf:
        prose_paragraphs.append((cur_start, " ".join(cur_buf)))

    sentence_lengths: list[int] = []
    for p_idx, (p_line, p_text) in enumerate(prose_paragraphs):
        if lang == "zh":
            sents = [s.strip() for s in re.split(r"[。！？；!?]", p_text) if len(ZH_CHAR_RE.findall(s)) > 0]
            for s in sents:
                slen = len(ZH_CHAR_RE.findall(s))
                sentence_lengths.append(slen)
                if slen > cfg["zh_max_sent"]:
                    add_issue("WARN", p_line, "long-sentence", f"Sentence has {slen} chars (max {cfg['zh_max_sent']} for {profile_name}): '{s[:28]}...'")
            if len(sents) >= 3:
                sim = jaccard(bigrams_zh(sents[0]), bigrams_zh(sents[-1]))
                if sim > 0.45 and not (cfg.get("bluf_exempt") and p_idx == 0):
                    add_issue("WARN", p_line, "sandwich-recap", f"Paragraph opening & closing overlap ({sim:.2f} > 0.45); cut mirror recap")
        else:
            sents = [s.strip() for s in re.split(r"[.!?;]+(?:\s+|$)", p_text) if len(EN_WORD_RE.findall(s)) > 0]
            for s in sents:
                slen = len(EN_WORD_RE.findall(s))
                sentence_lengths.append(slen)
                if slen > cfg["en_max_sent"]:
                    add_issue("WARN", p_line, "long-sentence", f"Sentence has {slen} words (max {cfg['en_max_sent']} for {profile_name}): '{s[:40]}...'")
            if len(sents) >= 3:
                sim = jaccard(words_en(sents[0]), words_en(sents[-1]))
                if sim > 0.42 and not (cfg.get("bluf_exempt") and p_idx == 0):
                    add_issue("WARN", p_line, "sandwich-recap", f"Paragraph opening & closing overlap ({sim:.2f} > 0.42); cut mirror recap")

    avg_sent_len = round(sum(sentence_lengths) / len(sentence_lengths), 1) if sentence_lengths else 0.0
    anchor_line = clean_lines[0][0] if clean_lines else 1
    metrics: dict[str, Any] = {
        "language": lang,
        "profile": profile_name,
        "total_units": total_units,
        "sentence_count": len(sentence_lengths),
        "avg_sentence_length": avg_sent_len,
    }

    if lang == "zh" and total_units > 0:
        all_zh_text = "".join(p for _, p in prose_paragraphs)
        zh_total = max(1, len(ZH_CHAR_RE.findall(all_zh_text)))
        de_ratio = round(all_zh_text.count("的") / zh_total, 4)
        dummy_per_k = round(dummy_frame_hits * 1000 / zh_total, 2)
        metrics["de_ratio"] = de_ratio
        metrics["dummy_frames_per_1k"] = dummy_per_k
        if avg_sent_len > cfg["zh_avg_sent"]:
            add_issue("WARN", anchor_line, "avg-sentence-length", f"Average sentence length {avg_sent_len} exceeds {cfg['zh_avg_sent']} chars ({profile_name})")
        if de_ratio > cfg["zh_de_ratio"]:
            add_issue("WARN", anchor_line, "high-de-ratio", f"'的' ratio {de_ratio:.1%} exceeds {cfg['zh_de_ratio']:.1%} ({profile_name})")
        if dummy_per_k > 2.0 and zh_total >= 250:
            add_issue("WARN", anchor_line, "dummy-frame-density", f"Dummy verbs + prep frames {dummy_per_k}/1k chars exceeds 2.0/1k limit")
    elif lang == "en" and total_units > 0:
        if avg_sent_len > cfg["en_avg_sent"]:
            add_issue("WARN", anchor_line, "avg-sentence-length", f"Average sentence length {avg_sent_len} words exceeds {cfg['en_avg_sent']} ({profile_name})")

    bullet_ratio = round(bullet_units / total_units, 3) if total_units else 0.0
    metrics["bullet_ratio"] = bullet_ratio
    if cfg.get("bullet_ratio_cap") is not None and bullet_ratio > cfg["bullet_ratio_cap"]:
        add_issue("WARN", anchor_line, "bullet-fragmentation", f"Bullet list share {bullet_ratio:.1%} exceeds {cfg['bullet_ratio_cap']:.0%} cap for {profile_name}")

    return {"metrics": metrics, "issues": issues}


def split_markdown_sections(clean_lines: list[tuple[int, str]]) -> list[tuple[str, list[tuple[int, str]]]]:
    """Split H1/H2 sections for hybrid multi-genre documents."""
    sections: list[tuple[str, list[tuple[int, str]]]] = []
    cur_title = "Opening"
    cur_lines: list[tuple[int, str]] = []
    for line_no, line in clean_lines:
        m = HEADING_RE.match(line.strip())
        if m and len(m.group(1)) <= 2:
            if cur_lines:
                sections.append((cur_title, cur_lines))
            cur_title = m.group(2).strip()
            cur_lines = [(line_no, line)]
        else:
            cur_lines.append((line_no, line))
    if cur_lines:
        sections.append((cur_title, cur_lines))
    return sections


def lint_document(
    text: str,
    profile_arg: str,
    lang_arg: str,
    profiles: dict[str, dict[str, Any]],
    section_routing: bool = False,
) -> dict[str, Any]:
    clean_lines = strip_code_fences(text.splitlines())
    prose_only = "\n".join(line for _, line in clean_lines if not TABLE_RE.match(line))
    lang = detect_language(prose_only) if lang_arg == "auto" else lang_arg

    # Check if hybrid section routing applies
    sections = split_markdown_sections(clean_lines)
    if profile_arg == "auto" and (section_routing or len(sections) >= 2):
        sec_profiles: list[tuple[str, str, list[tuple[int, str]]]] = []
        distinct: set[str] = set()
        for title, slines in sections:
            stext = "\n".join(l for _, l in slines)
            if len(stext.strip()) < 60:
                continue
            detected, _ = auto_detect_profile(stext, profiles)
            sec_profiles.append((title, detected, slines))
            if detected != "general":
                distinct.add(detected)

        if section_routing or len(distinct) >= 2:
            all_issues: list[dict[str, Any]] = []
            sec_summaries: list[dict[str, Any]] = []
            total_u = 0
            total_s = 0
            weighted_len = 0.0
            for title, p_name, slines in sec_profiles:
                res = lint_lines(slines, p_name, profiles[p_name], lang)
                all_issues.extend(res["issues"])
                m = res["metrics"]
                total_u += m["total_units"]
                total_s += m["sentence_count"]
                weighted_len += m["avg_sentence_length"] * m["sentence_count"]
                sec_summaries.append({"section": title, "detected_profile": p_name, "metrics": m})

            errors = sum(1 for i in all_issues if i["severity"] == "ERROR")
            warns = sum(1 for i in all_issues if i["severity"] == "WARN")
            return {
                "passed": errors == 0 and warns == 0,
                "routing_mode": "hybrid-section-auto",
                "error_count": errors,
                "warning_count": warns,
                "metrics": {
                    "language": lang,
                    "profile": "hybrid(" + ",".join(sorted(distinct or {"general"})) + ")",
                    "total_units": total_u,
                    "sentence_count": total_s,
                    "avg_sentence_length": round(weighted_len / total_s, 1) if total_s else 0.0,
                    "bullet_ratio": 0.0,
                },
                "sections": sec_summaries,
                "issues": all_issues,
            }

    if profile_arg == "auto":
        resolved_profile, scores = auto_detect_profile(text, profiles)
        routing_mode = "document-auto"
    else:
        resolved_profile = profile_arg
        scores = {}
        routing_mode = "explicit"

    res = lint_lines(clean_lines, resolved_profile, profiles[resolved_profile], lang)
    errors = sum(1 for i in res["issues"] if i["severity"] == "ERROR")
    warns = sum(1 for i in res["issues"] if i["severity"] == "WARN")
    return {
        "passed": errors == 0 and warns == 0,
        "routing_mode": routing_mode,
        "auto_scores": scores,
        "error_count": errors,
        "warning_count": warns,
        "metrics": res["metrics"],
        "issues": res["issues"],
    }


def format_report(report: dict[str, Any]) -> str:
    m = report["metrics"]
    unit = "chars" if m["language"] == "zh" else "words"
    mode = report.get("routing_mode", "document-auto")
    lines = [
        f"=== High-Signal Prose Lint ({m['language'].upper()} | profile={m['profile']} | mode={mode}) ===",
        f"Volume: {m['total_units']} {unit} across {m['sentence_count']} sentences | Avg sentence: {m['avg_sentence_length']} {unit}",
    ]
    if "sections" in report:
        lines.append("Section-Level Dynamic Routing:")
        for sec in report["sections"]:
            sm = sec["metrics"]
            lines.append(
                f"  - [{sec['detected_profile']}] {sec['section']}: {sm['total_units']} {unit}, avg {sm['avg_sentence_length']} {unit}"
            )
    elif m["language"] == "zh" and "de_ratio" in m:
        lines.append(
            f"'的' ratio: {m['de_ratio']:.2%} | Dummy verbs & prep frames: {m['dummy_frames_per_1k']}/1k chars | Bullet share: {m['bullet_ratio']:.1%}"
        )

    if not report["issues"]:
        lines.append("Result: PASS (0 errors, 0 warnings)")
        return "\n".join(lines)

    lines.append(f"Result: {report['error_count']} ERROR(s), {report['warning_count']} WARNING(s)")
    for item in report["issues"]:
        lines.append(f"  [{item['severity']}] L{item['line']} [{item['profile']}] ({item['rule']}): {item['detail']}")
    return "\n".join(lines)


def main() -> int:
    profiles = load_all_profiles()
    valid_choices = ["auto"] + sorted(profiles.keys())

    parser = argparse.ArgumentParser(description="Deterministic linter with auto-genre routing & custom profile loading.")
    parser.add_argument("input", help="Path to markdown/text file, or '-' for stdin.")
    parser.add_argument(
        "--profile",
        choices=valid_choices,
        default="auto",
        help="Genre profile (default: 'auto' for zero-parameter genre inference).",
    )
    parser.add_argument(
        "--lang",
        choices=["auto", "zh", "en"],
        default="auto",
        help="Language (default: auto).",
    )
    parser.add_argument(
        "--section-routing",
        action="store_true",
        help="Force section-by-section dynamic profile routing across H1/H2 headings.",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON report.")
    args = parser.parse_args()

    if args.input == "-":
        content = sys.stdin.read()
    else:
        path = Path(args.input)
        if not path.is_file():
            sys.stderr.write(f"Error: file not found: {args.input}\n")
            return 2
        content = path.read_text(encoding="utf-8")

    report = lint_document(content, args.profile, args.lang, profiles, args.section_routing)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_report(report))

    return 1 if report["error_count"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
