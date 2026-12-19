# Combining the AI-103 lesson sources

## Recommendation

Merge at the navigation and concept level. Keep the current 18 lessons as the single canonical exam course, and keep the 26 Source 2 episodes in their own companion track. This preserves the current lesson numbering, runbooks, and reproducible environments while giving learners one path through both sources.

Do not combine the two sets into a new 44 lesson sequence. That would repeat model setup, chat, tool calling, agents, RAG, image generation, text analysis, speech, and Content Understanding, while obscuring which lessons map to the exam.

## Merge by level

| Level | How much to combine | Rule |
| --- | --- | --- |
| Course navigation | Combine fully | Use one course index that links the canonical 18 lesson sequence and a clearly named optional extension track. |
| Concepts | Combine selectively | Add a short cross reference or a missing concept summary to the canonical lesson README. Keep episode numbers and source guide links visible. |
| Demonstrations | Combine only after validation | Port a genuinely new behavior into an existing lesson when it teaches the same objective. Keep separate demos where the service or learning outcome is distinct. |
| Runbooks and source guides | Keep separate | Keep the current recording runbooks authoritative for the canonical lesson. Preserve every Source 2 episode guide and code sample in its source folder. |

## Topic by topic

| Current lesson | Duplicate content to keep in one primary place | Source 2 material to link as an extension |
| --- | --- | --- |
| 01–02 Foundry selection and setup | Episodes 01–03 repeat the environment, model, endpoint, and chat on ramp. Point to the relevant existing lesson for setup. | Episode 02's evaluation matrix can supplement Lesson 01 if its model names and evaluation APIs are current. |
| 05–09 responsible AI, optimization, applications, RAG, evaluation | Episodes 02–06 and 26 overlap with model selection, chat, prompt optimization, responsible AI, and search. Reuse the current lessons' configuration and evidence standards. | Episode 05's fine tuning data validation is a distinct optional exercise. Episode 26 can extend Lesson 08 with Azure AI Search knowledge mining details. |
| 10–11 agents, tools, orchestration | Episodes 04, 07–09, 12–14 repeat tools and agent orchestration at different abstraction levels. Keep the current lessons' function tool, handoff, and approval walkthroughs as the tested path. | Link MCP protocol, Foundry agent deployment, workflow composition, and orchestration pattern comparisons from the corresponding episode guides. Keep Microsoft 365 integration in extensions because no current lesson targets packaging and distribution. |
| 12–14 vision, generation, responsible AI | Episodes 06 and 22–24 partly repeat visual inference, generation, and safety. Keep current scripts for established tasks. | Episode 24's image analyzer can extend multimodal understanding if it adds a distinct extraction task. |
| 15–16 text and speech | Episode 15's language analytics overlaps text analysis. Episode 21 overlaps speech and translation topics. | Azure Language MCP and speech MCP have distinct protocol objectives. Voice Live is a separate real time interaction pattern. Treat these as extensions or new lessons, not extra sections in a crowded existing demo. |
| 17–18 retrieval and extraction | Episodes 10, 25, and 26 overlap managed knowledge, search, and document extraction. Preserve the current retrieval pipeline and Content Understanding demo as the reproducible baseline. | Link Foundry IQ as an alternative managed knowledge architecture. Keep direct Azure AI Search knowledge mining as a separate architecture comparison. Add Episode 25 only if it demonstrates a different extraction workflow. |

## Suggested repository layout

Keep the current structure and add only a companion index:

```text
lessons/
  README.md                    # canonical 18 lesson course
  01-.../                      # canonical code, lockfile, and runbook
  ...
  18-.../
lessons-source-2/
  README.md                    # companion track index and crosswalk
  guides/                      # original 26 episode guides, preserved
  code/                        # original 26 episode samples, preserved
docs/
  source-comparison.md         # merge decisions and detailed crosswalk
```

The folder already follows this split. The useful next step is a `lessons-source-2/README.md` index that groups the episodes by the canonical lesson number and calls out episodes with no direct match. The canonical `lessons/README.md` should link to that index once it exists. Add individual cross links only where they answer “what should I study next?” without repeating setup instructions.

## Criteria for moving an example into a canonical lesson

Move Source 2 code into a canonical lesson only when it adds a distinct exam objective or a clearly teachable missing behavior, the existing lesson cannot cover it with a concise link, its API and configuration have been checked against current documentation, and the example has a lesson scoped lockfile and documented validation path. Preserve the original sample and guide as the source record.

A new extension lesson is preferable when the example changes the architecture or service boundary. MCP servers, Microsoft 365 distribution, Azure Language MCP, and full duplex Voice Live fit this case. Foundry IQ and direct Search knowledge mining should be taught as alternative retrieval architectures rather than merged into one implementation.

## Sources and validation

See the [18 lesson index](../lessons/README.md), the [Source 2 episode guides](../lessons-source-2/guides), and the [initial comparison](source-comparison.md). This recommendation compares repository structure and topic coverage. It does not assert that every episode sample runs or that its service claims are current.
