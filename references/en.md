# English High-Signal Rules (Anti-Fluff, Anti-Nominalization, High Entropy)

Use these rules whenever generating or editing English prose. Target concrete grammatical bloat and low-information LLM habits.

## 1. Seven LLM Syntax & Lexical Defects

Core principle: Put concrete agents in the subject slot and concrete actions in the verb slot; cut throat-clearing and ornamental AI vocabulary.

| Defect | Observable Pattern | Verbose AI Pattern (Avoid) | High-Signal English (Prefer) |
| :--- | :--- | :--- | :--- |
| **1. Zombie Nominalizations** | Weak verb (`perform`, `conduct`, `achieve`, `facilitate`, `utilize`) + `-tion / -ment / -ance` noun | The gateway performs validation of token scopes to achieve mitigation of lateral movement. | The gateway validates token scopes to block lateral movement. |
| **2. Throat-Clearing Expletives** | `It is important to note that`, `It is worth mentioning that`, `There is no doubt that`, `It should be noted` | It is important to note that tail latency spikes when compaction runs. | Tail latency spikes during compaction. |
| **3. AI Cliché Lexicon** | `delve`, `tapestry`, `testament to`, `underscore`, `pivotal`, `crucial`, `foster`, `landscape`, `realm`, `multifaceted`, `seamlessly`, `leverage` (as verb) | This pivotal architecture underscores our commitment to seamlessly leveraging multifaceted data landscapes. | This architecture queries heterogeneous data stores without custom adapters. |
| **4. Prepositional Pile-Ups** | 3+ chained prepositional phrases (`of ... in ... for ... by ...`) dragging a single noun | The configuration of policies for isolation of memory in containers by the scheduler... | How the scheduler configures container memory-isolation policies... |
| **5. Participial Tail-Dragging** | Appending `, thereby ensuring...`, `, highlighting the importance of...`, `, fostering a culture of...` to sentences | We shard the state store by tenant ID, thereby ensuring optimal scalability and underscoring isolation. | We shard the state store by tenant ID to isolate faults and scale writes linearly. |
| **6. Evasive Passive Voice** | Actorless passive (`is considered to be`, `was designed to be`, `can be seen that`) outside `spec` state invariants | Mistakes were made during rollout and latency was observed to increase significantly. | The rollout misconfigured connection pools, doubling p99 latency from 40 ms to 85 ms. |
| **7. Rhetorical Contrast Clichés** | Formulaic `It's not just X - it's Y` or `Not only X, but also Y` used as dramatic padding | Context management isn't just an optimization; it's the bedrock of agent reliability. | Unbounded context degrades tool-selection accuracy past 32k tokens. |

## 2. Six Structural Fluff Patterns to Cut

1. **Opening scene-setting clichés:** `In today's fast-paced digital landscape...`, `As organizations increasingly adopt AI...`, `In an era defined by...`. Delete the opening sentence; start with the core tension or verdict.
2. **Meta-navigation announcements:** `In this document, we will explore...`, `Let's break this down into three key pillars`, `Having established X, we now turn to Y`. Let headings and topic sentences navigate.
3. **Synonymous restatement (`In other words...`):** Restating a plain sentence at the exact same abstraction level. Keep the concrete version; delete the paraphrase.
4. **Mirror conclusion paragraphs:** Ending sections or articles with `In summary`, `To wrap up`, `Ultimately`, or `All in all` followed by a recap of points just made. Stop after the last substantive point or boundary condition.
5. **Condition-free "balance" platitudes:** `Teams must strike a careful balance between speed and security.` Replace with an explicit decision rule or threshold (`Ship behind feature flags without review in dev; block production merge below 90% auth-path coverage`).
6. **Decorative analogies:** `Think of an API gateway like a bouncer at an exclusive nightclub.` Delete unless explaining to an explicit beginner audience.

## 3. Positive Density Contract

- **Replace vague intensifiers with numbers or mechanisms:** Ban standalone `significantly`, `substantially`, `various`, `numerous`, `robust`, `cutting-edge`, `seamless`. State the measured delta, latency budget, error class, or exact mechanism.
- **State failure boundaries:** Every primary recommendation or architectural pattern must specify where it breaks down or when an alternative dominates.

## 4. Quantitative Redlines (`general` baseline)

- **Average sentence length:** Under 22 words.
- **Single-sentence hard warning:** Over 35 words triggers clause splitting.
- **Nominalization + weak-verb density:** Under 2.5% of total words.
- **Banned AI clichés & meta-signposts:** 0 occurrences.
- **Paragraph first/last sentence lexical overlap (word Jaccard):** Under 0.42 (flags sandwich recaps).
