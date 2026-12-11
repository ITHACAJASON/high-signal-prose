# Chinese High-Signal Rules (中文去翻译腔、去车轱辘话与高信噪比规范)

Use these rules whenever generating or editing Chinese prose. Every rule targets an observable syntactic or structural defect.

## 1. Seven Translationese Syntax Defects (去翻译腔七大句法病灶)

Core principle: Strip prepositional shells and dummy verbs so concrete actors drive strong verbs directly to outcomes.

| Defect | Observable Pattern | Verbose AI Pattern (Avoid) | Natural High-Density Chinese (Prefer) |
| :--- | :--- | :--- | :--- |
| **1. Dummy Verb Nominalization** (形式动词架空) | `进行 / 实现 / 开展 / 予以 / 加以 / 完成` + `...的` + 2-char verb-noun | 团队需要对检索模块进行系统性的重构与优化的实现。 | 团队需系统重构并优化检索模块。 |
| **2. Dangling Prepositional Frames** (介词框悬垂) | Clause-initial `在...的背景下 / 在...框架下 / 基于...的视角 / 通过对...的分析` | 在算力成本攀升的背景下，通过对推理链路的改造，延迟得以降低。 | 算力持续涨价，改造推理链路可压低延迟。 |
| **3. Stacked `的` Chains** (多层“的”字长链) | 3+ `的` modifiers attached to a single head noun in one clause | 这是一个能够处理高并发请求的具备容错能力的分布式的调度架构。 | 这套分布式调度架构支持高并发，且自带容错机制。 |
| **4. Inanimate `被` Overuse** (无生命被动滥用) | Non-adversative `被认为是 / 被用于 / 被设计用来 / 被进一步放大` (exempt in `spec` state machines) | 该协议被设计用来解决跨节点同步延迟被放大的问题。 | 该协议专治跨节点同步延迟放大。 |
| **5. Western Copula Shells & `-性` Stacking** (判断壳与“性”字堆叠) | `是一个...的过程 / 作为一种...的存在`; stacked `可解释性、可扩展性与鲁棒性` | 微调是一个不断对齐分布的过程，需兼顾泛化性与稳定性。 | 微调旨在持续对齐分布，需兼顾泛化与稳定。 |
| **6. Redundant Pronouns & Plural `们`** (代词冗余与西化复数) | Repeating `它 / 它们 / 其` when subject is unchanged; adding `们` to inanimate nouns | 当数据包到达网关，它们会被校验，随后它们的头部会被剥离。 | 数据包到达网关后先做校验，再剥离头部。 |
| **7. Hollow Corporate Buzzwords** (黑话空壳词) | Unanchored `赋能 / 抓手 / 闭环 / 颗粒度 / 底层逻辑 / 组合拳 / 打法 / 心智` | 以数据治理为抓手，赋能业务形成增长闭环。 | 统一数据口径，打通从获客到复购的归因链路。 |

Also reject mechanical contrastive AI templates (such as formulaic `不是...而是...` slogans repeated across paragraphs). State what the mechanism does directly.

## 2. Six Structural Fluff Patterns (去车轱辘话六类篇章剪枝)

Delete these patterns outright during drafting and editing:

1. **Meta-discourse signposts (元话语路标):** `本文将从以下三方面展开`, `接下来让我们深入探讨`, `正如前文所述`, `值得注意的是`, `需要指出的是`, `不难发现`, `众所周知`. Cut the entire clause and enter the claim directly.
2. **Same-level synonymous restatement (同层同义复述):** Linking two information-equivalent sentences with `换言之 / 也就是说 / 简而言之` without lowering abstraction or advancing a step. Keep only the more specific sentence.
3. **Sandwich section recaps (首尾镜像三明治):** Opening a section with "X is crucial" and closing with `综上所述 / 总而言之 / 由此可见` restating the same points. Delete the closing recap paragraph.
4. **Threshold-free fence-sitting (无阈值和稀泥):** `一方面...另一方面...需要在 A 与 B 之间寻求合理的动态平衡`. Either specify the exact metric/condition where priority flips from A to B, or delete.
5. **Cheap sensationalist modifiers (廉价惊悚与情绪词):** `令人细思极恐`, `背脊发凉`, `震碎常识`, `大跌眼镜`, `史无前例`, `堪称颠覆`. Strip emotional adjectives and show the measured discrepancy.
6. **Loose everyday analogies (跨界松散比喻):** `就像盖房子要打地基一样`, `犹如人体的免疫系统`. Delete decorative analogies; keep cross-domain mappings only when strict mathematical or structural isomorphism holds.

## 3. Positive Density Contract (高信息密度正向契约)

- **Vague quantifiers -> Mechanisms or ranges:** Never rely on standalone `显著提升 / 大幅降低 / 诸多挑战 / 大量研究表明`. Provide order-of-magnitude numbers/ranges, or name the exact structural change (e.g., replace "大幅降低检索开销" with "将跨库查询从全表扫描收敛为单次索引命中").
- **Mandatory failure boundaries:** Every core architectural or strategic thesis must state the boundary condition under which it degrades, fails, or incurs unacceptable trade-offs.

## 4. Quantitative Redlines (`general` baseline)

- **Average sentence length:** Under 38 Chinese characters (split on `。！？；`).
- **Single-sentence hard warning:** Over 62 Chinese characters triggers clause splitting.
- **`的` character ratio:** Under 4.5% of total Chinese characters; 3+ `的` in a single comma-clause triggers rewrite.
- **Dummy verb + prepositional frame density:** At most 2 occurrences per 1,000 characters combined.
- **Meta-signposts & sensationalist phrases:** 0 occurrences.
- **Paragraph first/last sentence lexical overlap (Bigram Jaccard):** Under 0.45 (flags sandwich repetition).
