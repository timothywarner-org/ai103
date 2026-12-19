# AI-103 learning and dependency review

This course has 18 lessons and 17 independent Python environments. Lesson 04 teaches Azure security through the portal, PowerShell, and Bicep. Four lessons also include a Node demo. The [infrastructure guide](../infra/README.md) explains how to provision the Foundry account, project, and model deployment. Read the lesson runbook before making calls that consume Azure quota.

## What to practice

| Lessons | Skill to request if installed | Exercise |
| --- | --- | --- |
| [01](../lessons/01-choose-foundry-services)–[04](../lessons/04-manage-monitor-secure-ai) | `azure-identity-py`, `azure-monitor-opentelemetry-ts` for TypeScript examples | Explain which identity `AzureCliCredential` uses, which resource grants that identity access, and which deployment name the app sends. Follow a request into its trace. |
| [05](../lessons/05-responsible-ai-generative-agentic), [09](../lessons/09-build-generative-apps-foundry), [14](../lessons/14-responsible-ai-multimodal) | `agent-evaluation` | Build three evaluation cases covering a correct answer, missing evidence, and an ambiguous request. Record the grading rule and examine each failure with a trace. |
| [08](../lessons/08-build-generative-apps-foundry), [17](../lessons/17-retrieval-grounding-pipelines) | `azure-search-documents-ts` for SDK concepts, `embedding-strategies` for retrieval design | Inspect the retrieved passages for one question. Change the chunking or ranking strategy and compare the evidence before comparing the generated answers. For Python calls, consult the Python SDK reference. |
| [10](../lessons/10-build-agents-foundry), [11](../lessons/11-build-agents-foundry) | `agent-tool-builder`, `ai-agents-architect` | Explain the tool schema, argument validation, and handoff separately. Trace what happens when approval is declined or a tool returns an error. |
| [12](../lessons/12-image-video-generation)–[16](../lessons/16-speech-solutions), [18](../lessons/18-extract-content-documents) | `evaluation` | Define what success looks like for each modality. For extraction, compare a field with the source page and keep missing fields distinct from values inferred by the model. |

These names refer to optional assistant skills. The lessons can be completed from the runbooks and SDK references. A prompt to start with is “Use `agent-tool-builder` to walk me through Lesson 10. Show where the schema comes from, then ask me to predict the behavior for a missing argument.”

## Python dependency snapshot

The versions in the middle column come from lesson lockfiles at baseline commit `55aca6d`. The last column records the package index version at review time. The package index describes what has shipped. The resolver also considers the lesson's declared Python range and constraints from its other packages.

| Package | Baseline lock versions | PyPI release |
| --- | --- | --- |
| [agent-framework-foundry](https://pypi.org/project/agent-framework-foundry/) | 1.8.2, 1.10.4, 1.11.0 | 2.1.0 |
| [agent-framework-orchestrations](https://pypi.org/project/agent-framework-orchestrations/) | 1.0.2 | 1.4.2 |
| [aiohttp](https://pypi.org/project/aiohttp/) | 3.14.1 | 3.14.5 |
| [azure-ai-contentunderstanding](https://pypi.org/project/azure-ai-contentunderstanding/) | 1.1.0 | 1.1.0 |
| [azure-ai-evaluation](https://pypi.org/project/azure-ai-evaluation/) | 1.17.0, 1.18.2 | 1.18.12 |
| [azure-ai-projects](https://pypi.org/project/azure-ai-projects/) | 2.2.0, 2.3.0 | 2.12.1 |
| [azure-cognitiveservices-speech](https://pypi.org/project/azure-cognitiveservices-speech/) | 1.51.1 | 1.53.2 |
| [azure-identity](https://pypi.org/project/azure-identity/) | 1.25.3 | 1.27.1 |
| [azure-mgmt-cognitiveservices](https://pypi.org/project/azure-mgmt-cognitiveservices/) | 14.1.0 | 15.0.0 |
| [azure-mgmt-costmanagement](https://pypi.org/project/azure-mgmt-costmanagement/) | 4.0.1 | 5.1.0 |
| [azure-monitor-opentelemetry](https://pypi.org/project/azure-monitor-opentelemetry/) | 1.8.9 | 1.8.13 |
| [azure-search-documents](https://pypi.org/project/azure-search-documents/) | 12.0.0 | 12.1.0 |
| [azure-storage-blob](https://pypi.org/project/azure-storage-blob/) | 12.30.0 | 12.31.1 |
| [c2pa-python](https://pypi.org/project/c2pa-python/) | 0.37.6 | 0.39.2 |
| [openai](https://pypi.org/project/openai/) | 2.44.0–2.54.0 and 3.0.0 | 3.74.1 |
| [opentelemetry-instrumentation-openai-v2](https://pypi.org/project/opentelemetry-instrumentation-openai-v2/) | 2.4b0 | 2.4b0 (prerelease) |
| [pillow](https://pypi.org/project/pillow/) | 12.3.0 | 13.0.0 |
| [pydantic](https://pypi.org/project/pydantic/) | 2.13.4 | 2.14.4 |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | 1.2.2 | 1.2.4 |
| [reportlab](https://pypi.org/project/reportlab/) | 5.0.0 | 5.1.3 |

The refreshed locks select the listed releases for Azure Identity, dotenv, aiohttp, Azure AI Evaluation, Speech, Azure Monitor OpenTelemetry, Azure AI Search, Azure Blob Storage, and Pydantic in lessons that declare those packages directly. Azure AI Content Understanding was already current. The resolver also updated dependencies required by those packages.

### Upgrade exercises

1. **Trace a locked dependency.** In Lesson 01, read the requirements in `pyproject.toml` and find the selected Azure Identity and dotenv versions in `uv.lock`. Run `uv sync --locked` from the lesson folder to install that resolution. On an upgrade, `uv lock --upgrade-package NAME` lets you inspect changes to the chosen package and any dependencies the resolver must move.
2. **Start with one Search lesson.** Try the Azure AI Search client update in Lesson 08 and compare retrieved documents and citations with the same source corpus and question. A correct import cannot establish that retrieval behavior stayed the same.
3. **Move Foundry, orchestration, and OpenAI together when required.** Check the Foundry integration's supported SDK range before upgrading Azure AI Projects. Projects releases from 2.5 require OpenAI 3 according to the integration's package notes. The latest Foundry and orchestration releases in the table require Python 3.11, while the course declares a 3.10 minimum. Use Lesson 10 to compare tool schemas and Lesson 11 to compare handoff and approval behavior before changing that minimum. [Foundry compatibility notes](https://pypi.org/project/agent-framework-foundry/)
4. **Treat input and output formats as part of the lesson.** Lesson 12 caps C2PA below 0.38, and Pillow 13 raises its minimum to Python 3.11. Compare generated image files, provenance readback, and the runbook output before updating either one. Lesson 18 hit the same Python limit through ReportLab 5.1.3, which requires Pillow 13. Its lock retains ReportLab 5.0.0.
5. **Inspect Node separately.** Lesson 10 has a committed npm lockfile. The other three Node lessons have manifests without a committed npm lockfile. The standalone chat app also has its own lockfiles and uses the old `@azure/openai` beta in its root package. Lesson 07 declares `@azure/openai` with a 1.x stable range. Verify that range against npm and read the migration guide before translating a Python sample or updating the Node client. [Azure OpenAI JavaScript SDK migration guide](https://learn.microsoft.com/en-us/azure/foundry-classic/openai/how-to/migration-javascript)
6. **Validate each layer.** Inspect the lockfile diff, read the [demo checker](../verify-demos.ps1) to see which lessons have dry runs, then use a lesson runbook to compare the behavior of the Azure calls when you have a configured subscription. For publishable changes, commit the manifest, lockfile, and runbook edits for each coherent update together.

The table covers direct Python lesson dependencies. It does not establish transitive dependency freshness or cover the standalone Node and Rust applications.
