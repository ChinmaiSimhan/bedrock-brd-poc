# Bedrock POC: Generating Business Requirements from Java Code

A proof-of-concept that uses AWS Bedrock foundation models to reverse-engineer a Business Requirements Document (BRD) from Java source code, plus research on which Bedrock models suit document extraction vs. code-to-requirements generation.

## 1. What is Amazon Bedrock (and why not call the model vendors directly)?

Bedrock is a fully managed, serverless service that exposes foundation models from many providers (Anthropic, Amazon, Meta, Mistral, Cohere, DeepSeek, Qwen and more) behind a single AWS API. Key reasons enterprises choose it:

- **One integration, many models.** The `converse` API uses the same request shape for every model, so switching models means changing one string - useful for cost/quality tradeoffs later.
- **Security & compliance.** Auth is standard IAM (SigV4-signed requests), traffic stays within AWS, prompts are not used to train models, and it plugs into CloudWatch, Guardrails, and VPC endpoints.
- **Pay per token, no infrastructure.** No GPUs to provision, no minimum commitment.

## 2. Research: which model for which job?

### Use case A - Extracting information from documents

**What the task requires:** handling varied formats (PDFs, scans, contracts, emails), extracting structured fields reliably, and doing it at a sane cost per document.

**The Bedrock toolbox for this:**

| Option | When to use |
|---|---|
| **Bedrock Data Automation (BDA)** | The managed IDP service on Bedrock. You define an extraction schema - field names, types (string, number, boolean, array, table), and instructions (explicit vs inferred fields) - and BDA auto-classifies, splits, extracts, and validates with confidence scores. Handles up to 3,000 pages / 500 MB per request. Best for production with minimal pipeline orchestration. |
| **Claude Sonnet (Anthropic)** | Best accuracy on complex, noisy, or image-based documents. Strong long-context and multimodal document understanding; proven in comparative PDF-extraction experiments. |
| **Amazon Nova Pro** | Amazon's high-capability model; competitive on image-based PDFs and document understanding, cheaper than Claude Sonnet. |
| **Claude Haiku / Nova Micro / Nova Lite** | Cost-efficient high-volume extraction (Nova Micro ~$0.035/M input tokens - cheapest on Bedrock). Fine when document formats are consistent and the task is simple structured extraction or JSON generation. |
| **Textract + Bedrock hybrid** | Textract does deterministic OCR (text, tables, key-value pairs); a Bedrock LLM does the understanding/structuring. Common cost-optimized production pattern for standardized high-volume documents. |

**Recommendation:** For best accuracy on complex documents with no budget constraint: **BDA backed by Claude Sonnet** (or Nova Pro if you prefer Amazon's model). For high-volume simple extraction: route to **Claude Haiku or Nova Micro/Lite** - 10–100x cheaper. Results vary significantly with schema and prompt quality, so iterate on both.

### Use case B - Generating business requirements from Java code (this POC)

**What the task requires:** strong code comprehension (APIs, data flows, business logic), the ability to *abstract* technical detail into business/domain language, and long-context handling for multi-file codebases.

| Option | Verdict |
|---|---|
| **Claude Sonnet (Anthropic)** | **Recommended.** Claude models lead reasoning and code-understanding benchmarks; excellent at reasoning over large contexts and producing structured, human-readable output. Turning code into stakeholder-readable requirements needs understanding of *intent*, not just syntax. |
| **Amazon Nova Pro** | Strong, ~10x cheaper alternative; capable at code → requirements translation but less specialized for deep reasoning. We run it side-by-side as the cost baseline. |
| **Cohere Command R+** | Alternative oriented toward business tasks and documentation generation; worth considering if you're in the Cohere ecosystem, though it rarely beats Claude in code-reasoning comparisons. |
| Nova Micro / Haiku | Too small - tends to describe code line-by-line instead of abstracting business rules. |

**Recommendation:** Claude Sonnet for quality; Nova Pro if cost dominates. This POC runs both against the same prompt so the conclusion is evidence-based rather than blog-sourced.

**Prompting pattern that matters for this use case:** feed the relevant Java files plus any domain docs, and explicitly ask for business-level requirements - actors, processes, data entities, rules, and constraints - not technical summaries. For large codebases, a two-pass approach works well: first summarize the code, then convert the summary into requirements.

> **Note on model versions:** research articles frequently cite older model IDs (e.g., Claude 3.x), but the Bedrock catalog moves fast - the Claude 3 line is now largely in legacy lifecycle, replaced by the 4.x generation. Always verify the exact model ID in your account's Bedrock Model Catalog before coding against it.

## 3. Repo structure

```
├── samples/LoanEligibilityService.java   # input: Java with real business rules
├── src/generate_brd.py                   # POC: invokes 2 Bedrock models
├── outputs/                              # generated BRDs land here
└── docs/prompt_notes.md                  # why the prompt is written this way
```

The sample Java file is deliberately rich in *implicit* business policy (credit score thresholds, DTI ratio limits, rate tiering, manual-review routing) - the whole value of this exercise is showing the model surfacing policy that lives only in code.

## 4. How to run

```bash
# 1. Grant model access: AWS Console -> Bedrock -> Model access
#    Enable: Claude Sonnet, Nova Pro (approval is usually instant)

# 2. Credentials (IAM user/role needs bedrock:InvokeModel)
aws configure

# 3. Install and run
pip install boto3
python src/generate_brd.py
```

Outputs: `outputs/BRD_claude-sonnet.md` and `outputs/BRD_nova-pro.md`, plus token counts and latency printed to console.

## 5. Results

Three-way comparison run on 2026-07-06 against `samples/LoanEligibilityService.java` (all three models given the identical prompt; single run each).

| Model | Tier | Latency | Tokens in/out | Rule coverage | Decision-flow order | Business language | Assumptions quality |
|---|---|---|---|---|---|---|---|
| Claude Haiku 4.5 | Anthropic budget | 22.3s | 1120 / 2381 | **10/10** | ✅ incl. subtle detail (rate computed before routing checks) | ✅ clean | ✅ Richest - domain-aware gaps (no rate floor/ceiling, FCRA/ECOA compliance, co-signer logic, loan term undefined) |
| Nova Pro | Amazon mid-tier | 4.7s | 975 / 885 | 7/10 | ✅ mostly | ✅ clean | ✅ but generic (data accuracy, market conditions) |
| Nova 2 Lite | Amazon budget | 5.5s | 906 / 1008 | **10/10** | ✅ | ⚠️ one Java leak (`Integer.MAX_VALUE`, confined to Assumptions section) | ✅ Sharpest code-level catches (integer-cap quirk, rounding method, "is 7.50% fixed or market-driven?") |

**Scoring method:** rule coverage = how many of the 10 business rules in the Java source (5 hard rejections, 24-month routing, 3 rate discounts with magnitudes, high-amount review trigger) appear correctly in the BRD, including numeric values and correct outcomes. A rule mentioned without its threshold/magnitude, or with the wrong outcome, does not count.

**Where Nova Pro lost points:** it described the pricing logic ("rates are tiered based on credit score, customer status, and DTI") but omitted every discount magnitude (−1.25 / −0.50 / −0.25), the 7.50% base rate, and the +0.75% manual-review adjustment - structurally correct but unusable for rebuilding or auditing the system.

### Findings

Claude Haiku 4.5 produced the best BRD overall: complete rule coverage plus domain-aware analysis (regulatory flags, missing rate floors) that reads like a real analyst's work - at ~4x the latency and ~2.5x the output length. The surprise result: Nova 2 Lite (budget tier) achieved full 10/10 rule coverage and made the sharpest code-level observations, outperforming the more expensive Nova Pro.

Conclusions:
1. For code-to-requirements work, Anthropic's reasoning strength shows even at its budget tier - consistent with the research in section 2. (Frontier Anthropic models were unavailable on this account; see access note below.)
2. Bigger ≠ better within a model family - Nova 2 Lite beat Nova Pro here. Model choice must be validated empirically per task, which is exactly what Bedrock's swap-one-string flexibility makes cheap to do.
3. Thoroughness costs latency and tokens: the best output was also the slowest and longest.

**Caveats:** single Java file, single run per model, one prompt formulation. LLM output varies run to run; production adoption should evaluate across multiple codebases, repeated runs, and prompt variants (Bedrock Evaluations / LLM-as-judge can automate this).

**Access note:** premium Anthropic models (Claude Sonnet 5, Claude Fable 5) returned `AccessDeniedException - not available for this account` on a free-plan credit account, while Amazon models and Claude Haiku worked. Frontier-model access on Bedrock is itself a procurement consideration - a real finding for teams planning production use.

## 6. Key learnings

1. `converse` API > `invoke_model`: provider-agnostic request format.
2. `bedrock-runtime` (invoke models) vs `bedrock` (list/manage models) are different boto3 clients.
3. Newer models often require **cross-region inference profile IDs** (`us.` prefix), not bare model IDs.
4. Temperature 0.2 for extraction/requirements work - we want deterministic, not creative.
5. Model choice is a cost decision: route cheap tasks to cheap models.
6. On Windows, always pass `encoding="utf-8"` to Python file reads/writes - the default cp1252 codec crashes on characters like `≥` that models commonly emit. (Discovered the hard way when Nova 2 Lite's output crashed the save step.)

## 7. Next steps (production direction)

- Batch-process an entire repo (chunk by class, aggregate BRDs)
- Add Bedrock Guardrails for PII in code comments
- Evaluate Bedrock Data Automation for the document-extraction use case
- Use Bedrock Evaluations / LLM-as-judge to score BRD quality automatically