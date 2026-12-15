# CodeAtlas architecture, deployment and answer-quality status

This page separates implemented local capabilities from deployment and answer-quality evidence. A configured deployment template is not a deployed service, and retrieval metrics are not answer-quality metrics.

## Architecture

```mermaid
flowchart TB
  subgraph Ingestion
    SRC[Git repository] --> WALK[Walker and SHA-256 change detection]
    WALK --> PARSE[tree-sitter Java parser]
    WALK --> DOC[Docs and config chunkers]
    PARSE --> CHUNKS[Method chunks and structural facts]
    DOC --> CHUNKS
    CHUNKS --> EMBED[Embedding model]
    EMBED --> Q[(Qdrant)]
    CHUNKS --> SQLITE[(SQLite metadata and BM25)]
    PARSE --> GRAPH[NetworkX dependency graph]
    GRAPH --> SQLITE
  end
  subgraph Query
    USER[Developer question] --> REWRITE[Optional query rewrite]
    REWRITE --> HYBRID[Dense + BM25 retrieval]
    Q --> HYBRID
    SQLITE --> HYBRID
    HYBRID --> RRF[RRF fusion]
    RRF --> RERANK[Optional cross-encoder]
    RERANK --> IMPACT[Graph expansion]
    GRAPH --> IMPACT
    IMPACT --> GATE{Confidence gate}
    GATE -->|Below threshold| REFUSE[Refusal + closest matches]
    GATE -->|Sufficient| LLM[Configured LLM provider]
    LLM --> CITE[Validate source citations]
    CITE --> ANSWER[Grounded answer]
  end
  GH[GitHub push webhook] --> WALK
  API[FastAPI API] --- Query
  UI[React UI] --- API
```

## Evidence status

| Capability | Status | Evidence boundary |
|---|---|---|
| AST-aware Java chunking | Implemented | tree-sitter parser and committed retrieval evaluation |
| Hybrid retrieval and RRF | Implemented | BM25 + Qdrant dense retrieval |
| Cross-encoder reranking | Implemented | Optional quality mode; CPU latency is material |
| Dependency graph impact expansion | Implemented | Static graph; dynamic relationships can be missed |
| Citation validation and confidence refusal | Implemented | Retrieval/citation mechanics are tested; not a substitute for judged answer quality |
| Retrieval benchmarks | Measured | Committed reports for the held-out PetClinic test set |
| LLM answer-quality evaluation | Not yet measured | The reference answers require review; no judged faithfulness, citation precision, refusal accuracy or answer-accuracy run is claimed |
| AWS deployment | Not deployed | Terraform validates in CI; no live apply is claimed |
| Azure deployment | Not deployed | Bicep builds/lints in CI; no live apply or Azure OpenAI call is claimed |
| Live provider smoke tests | Not completed | Provider tests use mocks; offline fake-provider demo is available |

### Retrieval results are not answer-quality results

The README's recall@5, MRR and impact-question recall numbers measure retrieval against expected source locations. They do not establish that a generated answer is correct, faithful, complete, or safe. Do not describe them as answer accuracy.

The LLM-judge harness is deliberately gated on reviewed references. Before a judged run:

1. Review all 64 reference answers and their file/line citations against the pinned PetClinic revision.
2. Mark only individually verified references as reviewed.
3. Run the judge on the held-out set using an explicitly selected provider/model.
4. Record model ID, prompt/version, dataset commit, CodeAtlas commit, costs, latency, failures and raw aggregate metrics.
5. Report refusal accuracy, citation precision, faithfulness and answer accuracy separately. Include sample counts and confidence intervals where appropriate.
6. Do not tune on the held-out test set; use the dev split for iteration and create a new held-out set for subsequent claims.

Until this is completed, the accurate public claim is: **retrieval is quantitatively evaluated; LLM answer quality has not yet been evaluated.**

## Deployment status and safe verification

AWS ECS/Fargate and Azure Container Apps infrastructure definitions exist, and their static validation is part of CI. Neither environment is represented as live or production verified.

A live deployment requires an owner-approved cloud account, model access, secret provisioning, budget acknowledgement and explicit approval to incur charges. Never run `terraform apply`, `terraform destroy`, Azure deployment, or paid model calls as part of an unattended CI or documentation task.

For an approved AWS demo, follow [deploy.md](deploy.md), verify `/health`, authenticated `/api/config`, a streaming fast answer and a quality answer, record the session, then destroy the stack and confirm resources are gone. For Azure, follow [deploy-azure.md](deploy-azure.md) and record equivalent evidence. A successful template validation is not deployment evidence.

## Demo recording checklist

The existing `docs/demo.gif` is an offline retrieval/UI demonstration. It is not evidence of a live cloud deployment or a live LLM answer.

For a refreshed demo, record:

- indexing the pinned Spring PetClinic revision;
- a fast-mode question with a clickable source citation;
- a quality-mode impact question showing graph context and progress;
- an unanswerable question that is refused;
- the exact provider mode in use (offline fake, local Ollama, or named remote provider);
- the commit SHA and whether the run was local or deployed.

Do not show API keys, cloud credentials, private repository contents, or personal data.
