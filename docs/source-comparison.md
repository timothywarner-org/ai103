# Comparing the two AI-103 lesson sources

## What each source contains

| Source | Shape | Best role |
| --- | --- | --- |
| [Current 18 lesson course](../lessons/README.md) | 18 exam objective mapped lessons, each with a runnable demo, isolated `uv.lock`, setup notes, and often a recording runbook | The maintained, reproducible course path |
| [Source 2 episode guides](../lessons-source-2/guides) | 26 long-form episode guides with architecture explanations, trade-off tables, code walkthroughs, and checklists | Optional reading and source material for deeper explanations |
| [Source 2 episode code](../lessons-source-2/code) | 26 sample projects, generally using `requirements.txt` and individual README files | Examples to review, selectively adapt, and validate before teaching |

Source 2 is organized as a video episode sequence. Its numbering does not map one-to-one to the 18 lesson objective domains. Treat each comparison below as a topic match, not as equivalence between episode numbers.

For the full episode by episode crosswalk and study links, see the [companion index](../lessons-source-2/README.md).

## Topic map

| Current course lesson | Related Source 2 episode(s) | Relationship and possible use |
| --- | --- | --- |
| 01–02 Foundry services, models, and setup | 01–03 | Similar onboarding. Use episode explanations as optional reading after checking terminology, endpoint types, and model API examples against current lesson configuration. |
| 03–05 operations, security, and responsible AI | 01, 06 | Complementary coverage. Episode 06 adds scenario driven guardrail inspection. Current lessons emphasize operational checks, access boundaries, and repeatable demonstrations. |
| 06–09 applications, optimization, RAG, evaluation | 02–05, 26 | Strong overlap with different scope. Episode 05 adds a clear optimization sequence and fine tuning data exercises. Episode 26 focuses on Azure AI Search knowledge mining. Current Lessons 08–09 offer a maintained retrieval and evaluation path. |
| 10 one agent and tool use | 04, 07–09, 13 | Episode 13 explains the Agent Framework tool dispatch model. Episodes 08–09 add custom tools and MCP. Episode 07 covers Foundry agents through VS Code. These expand the topic beyond the current single agent REPL and tool calling demos. |
| 11 orchestration, approvals, monitoring | 12–14 | Episode 14 compares orchestration patterns and Episode 12 covers workflow style tasks. Useful for extending the current handoff and approval lesson after validating APIs and package versions. |
| 12–14 image, video, multimodal, responsible AI | 06, 22–25 | Complementary modality examples. Episodes 24–25 cover image and document Content Understanding. Current Lessons 13 and 18 already include validated Content Understanding code paths. |
| 15 text analysis | 15–16, 21 | Episode 15 adds purpose built Azure Language analysis. Episode 16 uses the Language MCP server. Episode 21 combines translation and speech. |
| 16 speech | 17–21 | Significant expansion, including Speech SDK, speech MCP, and Voice Live real time agents. These are candidates for optional follow on modules. |
| 17 retrieval and grounding | 10, 26 | Episode 10 covers Foundry IQ knowledge agents. Episode 26 covers direct Azure AI Search knowledge mining. They represent distinct managed agent and search pipeline approaches. |
| 18 document extraction | 25 | Direct overlap in Content Understanding document extraction. Compare service API versions, auth, sample documents, and extraction validation before replacing any current demo. |
| No current dedicated lesson | 11 | Microsoft 365 agent packaging and manifest validation is a clear extension beyond the existing 18 lessons. |

## A safe way to combine the material

1. Keep the 18 objective mapped lessons as the primary course and preserve their current runbooks.
2. Keep Source 2's original guides and code together under `lessons-source-2/`. Do not copy a full episode into a current lesson.
3. Add cross links from a current lesson README to a Source 2 episode only when the topic genuinely extends the lesson. Mark it as optional further study and retain the episode title and number.
4. When a Source 2 example fills a missing concept, adapt its explanation into the current lesson's own terms and runnable demo conventions. Add an attribution link to the original episode guide. Copy only the useful concept, then update imports, authentication, configuration, and locks.
5. Validate an adapted example using the lesson's own lockfile, dry run, and runbook. Check SDK API shapes against current official documentation. A README or code sample alone does not demonstrate that a cloud workflow has been exercised.
6. Consider a separately indexed extension track for MCP, Foundry IQ, Microsoft 365 distribution, Azure Language MCP, and real time Voice Live. Keep these optional episodes outside the exam objective lesson numbers unless the course owner decides to revise the objective mapping.

## Source 2 review notes

The guides are useful as conceptual outlines and discussion prompts. Some are written with confident claims about product support, architecture, and API behavior. Verify those claims before using them as technical authority. In particular:

- Episode 09 presents direct Foundry MCP binding and MCP approval types. The current lessons cover MCP through Foundry tools and approval flows. Treat the direct service API and Agent Framework abstractions as different integration paths, and verify each API before adapting the sample.
- Episode 13 uses `agent_framework.azure.AzureOpenAIResponseClient`, while the maintained lessons use `agent_framework.foundry.FoundryChatClient`. Treat the episode's imports as an older or incompatible surface until verified.
- Some Source 2 README files instruct learners to copy `.env.example`, but the code folders do not contain those files. Several also use historical local absolute paths. Add reproducible setup before presenting those samples as ready to run.
- Source 2 samples frequently configure API keys and broad `DefaultAzureCredential` chains. The maintained lesson pattern is `AzureCliCredential` for predictable local demonstrations. Use the identity pattern appropriate to the target deployment and explain its credential sources.
- The current course includes versioned project locks. Source 2's `requirements.txt` files do not lock full dependency resolution. Resolve and test an isolated environment before merging code.

## What was checked

This comparison is based on all 26 episode guides and code folder inventories, plus representative MCP, Agent Framework, orchestration, and Foundry IQ samples. It does not claim every Source 2 script was run or every cloud feature was checked against the live service.
