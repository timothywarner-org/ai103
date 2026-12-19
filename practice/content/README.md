# Practice content

This directory holds the current 18-lesson course bank. [catalog.json](catalog.json) defines the five domains and maps assessment form names to their shared blueprint. Each domain directory contains one JSON file per lesson. The local app also loads [the original pilot bank](../bank.json) so existing question history and retrieval drills remain available.

## Assessment blueprint

| Domain | Per form | Share | Microsoft range |
| --- | ---: | ---: | ---: |
| Plan and manage an Azure AI solution | 5 | 25% | 25–30% |
| Implement generative AI and agentic solutions | 7 | 35% | 30–35% |
| Implement computer vision solutions | 3 | 15% | 10–15% |
| Implement text analysis solutions | 3 | 15% | 10–15% |
| Implement information extraction solutions | 2 | 10% | 10–15% |

All four forms contain at least one question per lesson. These are local practice forms with authored difficulty labels. Compare results as study evidence. Microsoft uses a scaled certification score. See the [AI-103 objective domain](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103) and [exam scoring](https://learn.microsoft.com/en-us/credentials/certifications/exam-scoring-reports).

## Lesson index

### Plan and manage an Azure AI solution

- 01 Foundry service and model selection · [Course lesson](../../lessons/01-choose-foundry-services/README.md) · [Question file](plan/01.json)
- 02 Foundry infrastructure and deployment · [Course lesson](../../lessons/02-set-up-ai-solutions-foundry/README.md) · [Question file](plan/02.json)
- 03 Monitoring, quota, and index health · [Course lesson](../../lessons/03-manage-monitor-secure-ai/README.md) · [Question file](plan/03.json)
- 04 Identity and private networking · [Course lesson](../../lessons/04-manage-monitor-secure-ai/README.md) · [Question file](plan/04.json)
- 05 Responsible AI and oversight · [Course lesson](../../lessons/05-responsible-ai-generative-agentic/README.md) · [Question file](plan/05.json)

### Implement generative AI and agentic solutions

- 06 Foundry application integration · [Course lesson](../../lessons/06-build-generative-apps-foundry/README.md) · [Question file](generative/06.json)
- 07 Optimization and operationalization · [Course lesson](../../lessons/07-optimize-operationalize-genai/README.md) · [Question file](generative/07.json)
- 08 Retrieval-augmented applications · [Course lesson](../../lessons/08-build-generative-apps-foundry/README.md) · [Question file](generative/08.json)
- 09 Evaluation and tracing · [Course lesson](../../lessons/09-build-generative-apps-foundry/README.md) · [Question file](generative/09.json)
- 10 Agent tools, state, and function calling · [Course lesson](../../lessons/10-build-agents-foundry/README.md) · [Question file](generative/10.json)
- 11 Multi-agent orchestration and approvals · [Course lesson](../../lessons/11-build-agents-foundry/README.md) · [Question file](generative/11.json)

### Implement computer vision solutions

- 12 Image and video generation · [Course lesson](../../lessons/12-image-video-generation/README.md) · [Question file](vision/12.json)
- 13 Visual and multimodal understanding · [Course lesson](../../lessons/13-multimodal-understanding/README.md) · [Question file](vision/13.json)
- 14 Responsible multimodal AI · [Course lesson](../../lessons/14-responsible-ai-multimodal/README.md) · [Question file](vision/14.json)

### Implement text analysis solutions

- 15 Text analysis and translation · [Course lesson](../../lessons/15-language-model-text-analysis/README.md) · [Question file](text/15.json)
- 16 Speech workflows · [Course lesson](../../lessons/16-speech-solutions/README.md) · [Question file](text/16.json)

### Implement information extraction solutions

- 17 Search ingestion and grounding pipelines · [Course lesson](../../lessons/17-retrieval-grounding-pipelines/README.md) · [Question file](extraction/17.json)
- 18 Document intake and extraction · [Course lesson](../../lessons/18-extract-content-documents/README.md) · [Question file](extraction/18.json)

## Edit a scenario

1. Open the lesson README and the matching JSON file above. Check the course's [authoring skill](../../.agents/skills/ai103-course-authoring/SKILL.md).
2. Add a stable `id` and globally unique `family`. Keep IDs unchanged after learners use them. A materially different scenario should get a new family. `pool` is `practice` or one of the form names in the catalog.
3. Choose a `level` of `foundation`, `applied`, or `challenge`. Write a scenario with four distinct choices, a zero-based `answer` index, an `explanation`, and a `misconception` tag. Practice items also need a hint that nudges reasoning. Scored items should leave `hint` empty.
4. Review the question against the source, check that one answer satisfies the constraints, and check that distractors fail for a clear reason. Preserve provenance in the lesson-level `source` field and cross-check Microsoft Learn when service behavior matters.
5. Run the application's `--check` and regression suite. Startup rejects duplicate families, missing lesson practice levels and scored forms that do not match the blueprint.

To add a retake, add its distinct name to `forms` and distribute 20 reviewed, unused scenarios across the lesson files. Match both the domain totals and all 18 lessons. The app consumes the oldest unused form listed in the catalog for either assessment. Keep published forms available and keep their family IDs stable.
