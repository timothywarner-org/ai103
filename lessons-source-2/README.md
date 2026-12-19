# AI-103 companion episodes

This index connects the 26 companion episodes to the maintained [18 lesson course](../../lessons/README.md). Use the lesson as the primary setup and validated demo. Use an episode as optional depth or a separate extension. Episode source guides and code remain together in this directory.

## Episode crosswalk

| Episode | Topic | Study alongside | Relationship |
| --- | --- | --- | --- |
| [01](guides/Episode-01-Plan-and-prepare-to-develop-AI-solutions-on-Azure.md) | Plan and prepare | [Lesson 01](../lessons/01-choose-foundry-services), [Lesson 02](../lessons/02-set-up-ai-solutions-foundry) | Setup overlap. Follow the lesson's current endpoint and identity instructions. |
| [02](guides/Episode-02-Select-deploy-and-evaluate-Foundry-models.md) | Select and evaluate models | [Lesson 01](../lessons/01-choose-foundry-services), [Lesson 09](../lessons/09-build-generative-apps-foundry) | Model comparison and evaluation extension. |
| [03](guides/Episode-03-Develop-a-generative-AI-chat-app-with-Microsoft-Foundry.md) | Generative chat app | [Lesson 06](../lessons/06-build-generative-apps-foundry) | Chat and endpoint overlap. |
| [04](guides/Episode-04-Develop-generative-AI-apps-that-use-tools.md) | Apps that use tools | [Lesson 10](../lessons/10-build-agents-foundry) | Compare client side tool calling with the course Agent Framework path. |
| [05](guides/Episode-05-Optimize-generative-AI-model-performance-with-Microsoft-Foundry.md) | Optimize model performance | [Lesson 07](../lessons/07-optimize-operationalize-genai) | Prompt and optimization overlap. Fine tuning data is a distinct optional exercise. |
| [06](guides/Episode-06-Implement-a-responsible-generative-AI-solution-in-Microsoft-Foundry.md) | Responsible AI | [Lesson 05](../lessons/05-responsible-ai-generative-agentic), [Lesson 14](../lessons/14-responsible-ai-multimodal) | Add scenario coverage after checking safety API examples. |
| [07](guides/Episode-07-Develop-AI-agents-with-Microsoft-Foundry-and-Visual-Studio-Code.md) | Foundry agents in VS Code | [Lesson 10](../lessons/10-build-agents-foundry) | Agent setup overlap. |
| [08](guides/Episode-08-Integrate-custom-tools-into-your-agent.md) | Custom agent tools | [Lesson 10](../lessons/10-build-agents-foundry) | Tool schema and invocation overlap. |
| [09](guides/Episode-09-Integrate-MCP-tools-with-Azure-AI-agents.md) | MCP tools | [Lesson 10](../lessons/10-build-agents-foundry), [Lesson 11](../lessons/11-build-agents-foundry) | MCP is already present in the canonical course's Foundry tool and approval discussion. The episode adds protocol concepts and local server examples. |
| [10](guides/Episode-10-Build-knowledge-enhanced-AI-agents-with-Foundry-IQ.md) | Foundry IQ knowledge agents | [Lesson 08](../lessons/08-build-generative-apps-foundry), [Lesson 17](../lessons/17-retrieval-grounding-pipelines) | Compare managed knowledge agents with classic RAG and retrieval pipelines. |
| [11](guides/Episode-11-Integrate-your-agent-with-Microsoft-365.md) | Microsoft 365 integration | Extension | Distinct packaging and distribution topic with no direct canonical lesson. |
| [12](guides/Episode-12-Build-agent-driven-workflows-using-Microsoft-Foundry.md) | Agent driven workflows | [Lesson 11](../lessons/11-build-agents-foundry) | Workflow schema and routing extension. |
| [13](guides/Episode-13-Develop-an-AI-agent-with-the-Microsoft-Agent-Framework.md) | Agent Framework agent | [Lesson 10](../lessons/10-build-agents-foundry) | Concept overlap. The code uses a different provider import surface. |
| [14](guides/Episode-14-Orchestrate-a-multi-agent-solution-using-the-Microsoft-Agent-Framework.md) | Multi agent orchestration | [Lesson 11](../lessons/11-build-agents-foundry) | Compare orchestration patterns with the canonical handoff and approval demo. |
| [15](guides/Episode-15-Analyze-text-with-Azure-Language-in-Foundry-Tools.md) | Azure Language analytics | [Lesson 15](../lessons/15-language-model-text-analysis) | Purpose built language service extension. |
| [16](guides/Episode-16-Develop-a-text-analysis-agent-with-the-Azure-Language-MCP-server.md) | Language MCP agent | [Lesson 15](../lessons/15-language-model-text-analysis), [Lesson 10](../lessons/10-build-agents-foundry) | Combines text analysis with an MCP tool server. |
| [17](guides/Episode-17-Develop-a-speech-capable-generative-AI-application.md) | Speech capable generative app | [Lesson 16](../lessons/16-speech-solutions) | Audio input and generation extension. |
| [18](guides/Episode-18-Create-speech-enabled-apps-with-Microsoft-Foundry.md) | Speech SDK apps | [Lesson 16](../lessons/16-speech-solutions) | Compare speech service workflows and SDK concepts. |
| [19](guides/Episode-19-Develop-a-speech-agent-with-the-Azure-Speech-MCP-server.md) | Speech MCP agent | [Lesson 16](../lessons/16-speech-solutions), [Lesson 10](../lessons/10-build-agents-foundry) | Protocol based speech tool extension. |
| [20](guides/Episode-20-Develop-an-Azure-Speech-Voice-Live-agent-in-Microsoft-Foundry.md) | Voice Live real time agent | [Lesson 16](../lessons/16-speech-solutions) | Real time voice architecture extension. |
| [21](guides/Episode-21-Translate-text-and-speech-with-Microsoft-Foundry-Tools.md) | Translation and speech | [Lesson 15](../lessons/15-language-model-text-analysis), [Lesson 16](../lessons/16-speech-solutions) | Links the text and speech objectives. |
| [22](guides/Episode-22-Develop-a-vision-enabled-generative-AI-application.md) | Vision enabled app | [Lesson 13](../lessons/13-multimodal-understanding) | Image understanding overlap. |
| [23](guides/Episode-23-Generate-images-and-video.md) | Image and video generation | [Lesson 12](../lessons/12-image-video-generation) | Generation overlap. |
| [24](guides/Episode-24-Analyze-images-with-Content-Understanding.md) | Image Content Understanding | [Lesson 13](../lessons/13-multimodal-understanding) | Structured image extraction extension. |
| [25](guides/Episode-25-Analyze-documents-with-Content-Understanding.md) | Document Content Understanding | [Lesson 18](../lessons/18-extract-content-documents) | Direct service overlap. Compare analyzer setup and extraction checks. |
| [26](guides/Episode-26-Create-a-knowledge-mining-solution-with-Azure-AI-Search.md) | Azure AI Search knowledge mining | [Lesson 08](../lessons/08-build-generative-apps-foundry), [Lesson 17](../lessons/17-retrieval-grounding-pipelines) | Search indexing and retrieval extension. |

## Consistency notes

- **One canonical setup path.** The course lesson README, `.env.example`, `pyproject.toml`, and `uv.lock` define the maintained run instructions. Companion samples may show older endpoint forms, preview packages, or unpinned requirements.
- **Authentication has a purpose.** Canonical local Python demos use `AzureCliCredential` for predictable `az login` behavior. Companion samples use `DefaultAzureCredential` or token providers. That can be appropriate in deployed applications, but learners should know which credential in the chain is active.
- **MCP is not absent from the canonical course.** Lessons 10–11 and 17 discuss MCP tools in specific Foundry workflows. Episodes 09, 16, and 19 add MCP client/server concepts for inventory, language, and speech.
- **Check SDK imports before running companion code.** For example, Episode 13 imports `agent_framework.azure.AzureOpenAIResponseClient`, while maintained lessons use `agent_framework.foundry.FoundryChatClient`. Treat these as different API surfaces, not interchangeable snippets.
- **Companion requirements are not reproducible locks.** The code directories have `requirements.txt` files, and this source tree has no `.env.example` files. Check each README against actual required variables and resolve packages in a disposable environment before relying on a sample.

## Layout

- `guides/` keeps all 26 original episode guides.
- `code/` keeps all 26 original episode sample folders.
- [`../lessons/`](../lessons/README.md) remains the objective mapped course.
- [`../docs/source-comparison.md`](../docs/source-comparison.md) explains the source differences.
- [`../docs/merge-strategy.md`](../docs/merge-strategy.md) records the non duplicating merge strategy.
