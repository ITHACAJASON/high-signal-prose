# Genre Profiles, Auto-Detection & 4-Axis Dynamic Synthesis

Never ask the user to pass a manual genre parameter. Infer the active genre silently from intent and lexical fingerprints, support section-level switching on hybrid documents, and synthesize custom exemptions on the fly for unlisted genres.

## 1. Silent Genre Auto-Detection Fingerprints

Evaluate custom fingerprints in `references/custom-profiles.md` first, then score the three built-in specialist profiles (2+ signals lock the profile; hybrid multi-section docs route per H2/H3 section):

| Profile | Intent & Lexical Fingerprints (Auto-Lock on 2+ Signals) | Hybrid Section Routing Example |
| :--- | :--- | :--- |
| **`spec`** | Protocol/API/schema/architecture definitions; normative modals (`MUST`, `SHALL`, `SHOULD`, `必须`, `禁止`, `不得`); error codes (`ERR_*`, HTTP codes); state transitions, token/permission invariants, input/output contracts | Apply `spec` to `# 2. Protocol Specification & State Invariants` |
| **`memo`** | Decision/approval requests, option matrices (`方案 A/B`, `Option A/B`), ROI/cost/budget/headcount/latency trade-offs, timeline milestones (`工期`, `Q3`, `工作日前`), explicit owners & action items | Apply `memo` to `# 1. Executive Decision (BLUF) & Rollout Plan` |
| **`essay`** | Causal mechanism analysis (`底层成因`, `为什么`, `二阶后果`), industry/research critique, paradigm comparison, multi-paragraph continuous argumentation without normative spec modals | Apply `essay` to standalone commentary, reviews, and deep dives |

## 2. Built-In Profile Exemption Matrix

| Dimension | `general` (Fallback) | `spec` (RFC / Architecture / Security) | `essay` (Deep Analysis / Critique) | `memo` (Decision Memo / 6-Pager) |
| :--- | :--- | :--- | :--- | :--- |
| **Top Priority** | Signal-to-noise clarity | **Zero ambiguity** (implementable precision) | **Causal depth** (non-obvious insight) | **Decision velocity** (accountability & thresholds) |
| **Structural Exemptions** | Tables for 3+ item comparisons | Explicit term definitions, preconditions, state invariants, exhaustive error branches | Multi-order causal chains, steelman counter-arguments, strict structural isomorphisms | **Opening BLUF block** restating metrics later proven in body tables; mandatory option matrix for 2+ choices |
| **Syntactic Exemptions** | Standard active prose | **Exact term repetition** (zero synonym swapping); state-transition passives; multi-condition compound clauses | Long-short sentence cadence; continuous prose narrative (unordered lists capped at 20% of length) | Imperative mood; named responsible owners; terse assertions paired with hard metrics |
| **Genre Kill-List (Zero Tolerance)** | Throat-clearing, mirror recaps, clichés | Industry background fluff; self-praise (`elegant`, `advanced`); **unquantified adverbs** (`promptly`, `appropriately`, `尽快`, `适当`) | Slide-deck bullet fragmentation; textbook primers; cheap everyday analogies; sensationalist adjectives; section recaps | Effort diaries ("held 3 alignment meetings"); ownerless actions ("推进协同"); threshold-free compromises |

## 3. Quantitative Thresholds (`scripts/prose_lint.py --profile auto`)

| Metric | `general` | `spec` | `essay` | `memo` |
| :--- | :--- | :--- | :--- | :--- |
| **ZH Avg Sentence Length Max** | 38 chars | **45 chars** | **42 chars** | **32 chars** |
| **ZH Single Sentence Warn** | 62 chars | **80 chars** | **72 chars** | **52 chars** |
| **ZH `的` Ratio Max** | 4.5% | **5.2%** | **4.5%** | **3.8%** |
| **EN Avg Sentence Length Max** | 22 words | **26 words** | **25 words** | **18 words** |
| **EN Single Sentence Warn** | 35 words | **45 words** | **42 words** | **28 words** |
| **Passive Voice Check** | Strict warn | **Exempt** | Strict warn | Strict warn |
| **Opening-to-Body Overlap** | Warn | Warn | Strict warn | **BLUF Exempt** |
| **Bullet List Ratio Cap** | Uncapped | Uncapped | **Max 20%** | Uncapped (tables preferred) |
| **Vague Modifier Severity** | Warning | **Error (blocker)** | Warning | **Error (blocker)** |
| **Meta-Signposts & Clichés** | **0 (Error)** | **0 (Error)** | **0 (Error)** | **0 (Error)** |

## 4. Dynamic 4-Axis Profile Composer (For Unseen / Long-Tail Genres)

When a task falls outside `spec`, `essay`, `memo`, and `custom-profiles.md` (e.g., incident postmortem, video/podcast voiceover script, policy grant proposal, academic abstract, legal compliance notice), synthesize its rules dynamically across four orthogonal axes before writing:

1. **Axis 1 - Ambiguity Tolerance (`strict-contract` vs. `directional`):**
   - Legal, compliance, financial settlement, policy grants, or engineering contracts -> **Enable** canonical term locking, passive voice exemption, and strict vague-adverb blocking (`尽快/适当/appropriately` = Error).
2. **Axis 2 - Consumption Topology (`skim-decide` vs. `linear-read` vs. `spoken-audio`):**
   - `skim-decide` (weekly status, grant executive summary, audit findings) -> **Enable** BLUF upfront summary + compact tables.
   - `linear-read` (case study, investigative feature, academic introduction) -> **Cap** bullet lists at 20%; enforce continuous paragraph transitions.
   - `spoken-audio` (video script, keynote, podcast commentary) -> **Ban all Markdown tables and deep nested clauses**; lower Chinese avg sentence cap to **26 chars** (English **15 words**); allow natural spoken cadence markers while banning written bureaucratic clichés (`综上所述`, `赋能`) and manufactured panic adjectives.
3. **Axis 3 - Chronology & Evidence Rigor (`outcome-only` vs. `forensic-timeline`):**
   - Standard business docs cut process diaries.
   - Incident Postmortems, security forensics, and audit trails -> **Exempt exact timestamp sequences, raw log observations, and root-cause chains**, while cutting defensive excuses and vague remediation promises ("strengthen monitoring" -> must specify alert threshold and owner).
4. **Axis 4 - Audience Prior Baseline (`domain-peer` vs. `cross-functional-exec`):**
   - `domain-peer` -> Prune 100% of domain definitions.
   - `cross-functional-exec` -> Allow **one sentence** translating a specialist mechanism into risk, cost, or latency impact; still ban generic industry history.
