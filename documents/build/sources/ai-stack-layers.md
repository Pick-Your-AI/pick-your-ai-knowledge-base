# AI stack layers (L0–L16)

**Status:** draft proposal, not frozen. **Source:** [pick-your-ai-research `research/ai-stack/`](https://github.com/Pick-Your-AI/pick-your-ai-research/pull/581) (snapshot 2026-12-08, 0BSD), from https://wiki.verdantbloom.bar/ai-stack/.

The stack is cut into 17 **stack layers** by runtime depth: what runs on top of what, from the surface a person touches (L0) down to the chip (L16). Each layer runs on the layers below it.

These are not the contract **tiers** (T0–T6). Tiers are the decision steps a builder takes in the website and the contracts. A tier can draw on several layers, and one layer can show up under several tiers. The two are joined through the component registry (see the mapping below).

## The 17 layers

| layer | name | what sits here | product pages in snapshot |
|---|---|---|---|
| L0 | End-user surface | Where a person meets the system: chat window, IDE pane, terminal, voice, messaging bot. Surface kinds only; products that own a surface are L1. | – |
| L1 | Application / product | Finished products a person uses: chat apps, coding agents, IDEs, personal agents. | 33 |
| L2 | Agent definition | Files and conventions that define an agent without code: AGENTS.md, Agent Skills, rules files, custom-assistant configs. | 5 |
| L3 | Orchestration SDK / framework | Libraries a developer imports or self-hosts to build the agent loop. | 28 |
| L4 | Protocols / interop | Specifications several independent products implement: MCP, A2A, AG-UI, OpenAPI, tool-calling schemas. | 9 |
| L5 | Tools and supporting services | What an agent calls or is observed by: search, sandboxes, browsers, vector DBs, memory, tracing. | 28 |
| L6 | Managed agent platform | A provider runs your agent as a service resource. A tested label (three tests). | 17 |
| L7 | Model API / gateway | Tokens in and out over the network; somebody else runs the server. Includes routers and proxies. | 18 |
| L8 | Inference server | The process that loads weights and runs the forward pass. | 13 |
| L9 | Model artifact | Weights, formats, quantised files, adapters, model families, the hub. | 14 |
| L10 | ML framework / graph runtime | Tensor frameworks and graph runtimes/compilers that execute a model graph. | 10 |
| L11 | Kernels / compute libraries | Libraries of tuned kernels that frameworks call. | 8 |
| L12 | GPU runtime / compiler | The GPU programming model, its compiler and runtime. | 7 |
| L13 | Driver / OS / container | Kernel drivers, the operating system, containers and sandboxes, cluster schedulers. | 7 |
| L14 | Compute infrastructure | Machines you rent or own: cloud instances, GPU clouds, serverless GPU, desktops. | 7 |
| L15 | ISA / machine code | Instruction sets and code levels: x86-64, AArch64, RISC-V, PTX, SASS, SPIR-V. | 6 |
| L16 | Silicon / hardware | Chips and their parts: GPUs, custom accelerators, Apple silicon, HBM. | 10 |

## Placement rules
1. **One primary layer per product**: the layer where its main job is done. Distinct components elsewhere go in `also_layers` (e.g. LM Studio is an L1 app that embeds an L8 engine).
2. **Compare only within a layer.** MCP (L4), LangGraph (L3) and Bedrock (L7) stack on each other; they are not alternatives.
3. **A vendor is a group of products**, never a row in a comparison. "Anthropic" appears on six layers.
4. **L6 is a tested label** (pick-your-ai-cloud-agents#19): agent-specific execution service, plus a deploy/invoke/operate lifecycle, plus at least one agent-ops facility beyond inference. Missing evidence gives "unresolved", not "failed".
5. **Names repeat across layers.** "Claude", "Gemini", "Triton" and "Bedrock" each name products on two to five layers; "Copilot" names several separate L1 products plus one unresolved L6 candidate. Titles must say which one is meant (see [`dictionary/ambiguous_labels.json`](../../../dictionary/ambiguous_labels.json)). Boundary cases keep the snapshot's verdict: [Copilot Studio](https://github.com/Pick-Your-AI/pick-your-ai-research/blob/6b618a3c529741e00625dd5e54aaf7208194349d/research/ai-stack/products/copilot-studio.md) is L1 with its L6 test unresolved (lifecycle API not read), and Gemini has an L6 product, [Gemini Enterprise Agent Runtime](https://github.com/Pick-Your-AI/pick-your-ai-research/blob/6b618a3c529741e00625dd5e54aaf7208194349d/research/ai-stack/products/gemini-enterprise-agent-runtime.md), besides the L1 Gemini Enterprise workspace.

## Mapping: contract tiers (T0–T6) → stack layers (L0–L16)

Mapped through each component kind in `contracts/v1/schemas/component-registry.json`. **Every cell is a proposal for the leads to accept or change; none is decided.**

| tier | component kind → primary stack layer |
|---|---|
| T0 Requirements & Configuration | workload → L0/L1 · deployment_mode → *not a layer*: the wiki's `operated_by` tag (provider-managed / self-hosted / local / hybrid) |
| T1 Models | model → L9 · context_policy → setting on L7/L8 · model_provider → *a vendor* (a group of products across layers, not a layer) |
| T2 Infrastructure | inference_engine → L8 · hosting_platform → L14 (L7 when it is a hosted API) · compute_profile → L14 · accelerator → L16 · storage → L14 |
| T3 Knowledge & Retrieval | embedding_model → L9 · vector_database, knowledge_base, data_source → L5 · rag_pipeline → L3 |
| T4 Agents & Integrations | agent_framework → L3 · mcp_server → L5 (speaks the L4 MCP protocol) · tool, memory_store, integration → L5 · **(missing) managed agent platform → L6 · agent definition → L2** |
| T5 Training & Fine-Tuning | training_framework → L10 · training_compute → L14 · fine_tuned_model → L9 · training_dataset → *data, not a layer* |
| T6 Deployment & Operations | guardrail, evaluation_suite, monitoring_stack → L5 · deployment_target → L14 or L6 · cost_policy → *policy, not a layer* |

**L4, L11, L12, L13 and L15** (protocols, kernels, GPU runtime/compiler, drivers/OS, ISA) have no component kind. L4 is a property of components (an MCP server speaks MCP), not a pick of its own; the rest are implied by the accelerator and inference engine a builder picks, and are deliberately below the decision line.

**Gaps found:** there is no kind for **L6 managed agent platform** (the subject of cloud-agents#11) or **L2 agent definition**. `model_provider` is a vendor in this model (the same collision as Knowledge-Base#57).

Some cells are judgment calls and need confirming against the product pages: storage, deployment_target and hosting_platform.

## Proposed concept

```yaml
- id: term.stack.layer
  label: stack layer
  alt_labels: [AI stack layer, L-layer]
  definition: >-
    One of 17 ordered runtime-depth layers, L0 (end-user surface) to L16 (silicon), where a product's
    main job is done. Each layer runs on the layers below it. Values: L0..L16 (closed scheme).
  upper: upper.Classification
  not_to_confuse_with: [term.website.stack_tier]
  cite: pick-your-ai-research research/ai-stack/README.md
```

The reverse link also needs adding: `term.website.stack_tier` gains `not_to_confuse_with: [term.stack.layer]`. The website's display copy calls tiers "layers". The Knowledge-Base wording should be **tier = T0–T6, stack layer = L0–L16**.
