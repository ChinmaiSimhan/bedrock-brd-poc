"""
POC: Generate a Business Requirements Document (BRD) from Java source code
using AWS Bedrock foundation models.

WHY THIS EXISTS
---------------
Legacy code often IS the only accurate documentation of business rules.
This script demonstrates "reverse engineering" business requirements from
code using LLMs hosted on Amazon Bedrock. It runs the SAME prompt against
TWO models so we can compare quality vs cost.

HOW BEDROCK INVOCATION WORKS (the learning bit)
-----------------------------------------------
1. boto3 creates a signed HTTPS request to the Bedrock Runtime endpoint
   in your chosen region. Your IAM credentials sign it (SigV4) — no API
   keys in code, which is a big enterprise selling point.
2. We use the `converse` API. Older tutorials use `invoke_model`, which
   requires a DIFFERENT JSON body per provider (Anthropic format vs
   Amazon format vs Meta format...). `converse` unifies this: one request
   shape works across all models, so swapping models = changing one string.
3. Bedrock does not train on your prompts, and traffic stays inside AWS —
   this is why enterprises use Bedrock instead of calling model vendors
   directly.

PREREQS
-------
- pip install boto3
- aws configure   (credentials with bedrock:InvokeModel permission)
- Model access granted in Bedrock console for the models below
"""

import boto3
import json
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
REGION = "us-east-1"  # Bedrock model availability varies by region; us-east-1
                      # has the widest catalog. Change if your org mandates one.

# Model IDs — find these in Bedrock console > Model catalog.
# The "us." prefix means a cross-region INFERENCE PROFILE: AWS may route the
# request to any US region for capacity. Many newer models are ONLY invokable
# via these profiles, not by their bare model ID.
# These are the ACTUAL inference profile IDs from the Bedrock console
# (Inference profiles page). Note the two profile types:
#   global. = routes to any supported AWS region worldwide for capacity
#   us.     = routes only within US regions (us-east-1/2, us-west-2)
MODELS = {
    "claude-haiku-4-5": "global.anthropic.claude-haiku-4-5-20251001-v1:0",  # Anthropic fast/budget tier
    "nova-pro":         "us.amazon.nova-pro-v1:0",                          # mid-tier
    "nova-2-lite":      "global.amazon.nova-2-lite-v1:0",                   # budget tier
}
# NOTE: We originally targeted Claude Sonnet 5 / Fable 5 (frontier tier), but
# premium Anthropic models returned AccessDeniedException ("not available for
# this account") on a free-plan credit account — frontier access appears gated
# behind paid tiers. Haiku 4.5 is the Anthropic tier available to us. This is
# itself a real finding: model *access* is a procurement consideration on Bedrock.

JAVA_FILE = Path(__file__).parent.parent / "samples" / "LoanEligibilityService.java"
OUTPUT_DIR = Path(__file__).parent.parent / "outputs"

# ---------------------------------------------------------------------------
# PROMPT
# ---------------------------------------------------------------------------
# Prompt-engineering choices, explained:
# - We assign a ROLE (business analyst) -> steers tone away from code-speak.
# - We give an explicit OUTPUT STRUCTURE -> makes results comparable across
#   models and directly usable as a document.
# - We instruct it to surface IMPLICIT rules (thresholds, tiers) -> the real
#   value: constants like 0.43 DTI are business policy hiding in code.
# - We ask it to flag ASSUMPTIONS -> teaches the model to be honest instead
#   of hallucinating requirements that aren't in the code.
SYSTEM_PROMPT = (
    "You are a senior business analyst who specializes in reverse-engineering "
    "business requirements from legacy source code for non-technical stakeholders."
)

USER_PROMPT_TEMPLATE = """Analyze the following Java source code and produce a formal
Business Requirements Document (BRD) in Markdown with these sections:

1. Executive Summary — what business capability this code implements, in plain English
2. Business Rules — every rule, threshold, and tier found in the code, in a table
   with columns: Rule ID | Description | Values/Thresholds | Outcome
3. Decision Flow — describe the order in which rules are applied
4. Actors & Inputs — who/what provides the data this process needs
5. Assumptions & Gaps — anything ambiguous or missing that a stakeholder should verify

Do NOT mention Java, classes, or methods in sections 1-4. Translate everything
into business language a loan officer would understand.

SOURCE CODE:
```java
{code}
```"""


def invoke_model(client, model_id: str, code: str) -> dict:
    """Call Bedrock's converse API and return text + usage stats."""
    start = time.time()
    response = client.converse(
        modelId=model_id,
        system=[{"text": SYSTEM_PROMPT}],
        messages=[{
            "role": "user",
            "content": [{"text": USER_PROMPT_TEMPLATE.format(code=code)}],
        }],
        inferenceConfig={
            "maxTokens": 4000,   # BRDs are long; don't let output get cut off
            "temperature": 0.2,  # Low temp = deterministic, factual. We want
                                 # requirements extraction, not creativity.
        },
    )
    elapsed = time.time() - start

    # converse returns content as a list of blocks; join the text blocks
    text = "".join(
        block["text"]
        for block in response["output"]["message"]["content"]
        if "text" in block
    )
    usage = response["usage"]  # input/output token counts -> lets us cost it
    return {"text": text, "usage": usage, "seconds": round(elapsed, 1)}


def main():
    # encoding="utf-8" is REQUIRED on Windows: Python there defaults to the
    # legacy cp1252 codec, which crashes on characters like ≥ that models
    # love to use. Always be explicit about encoding when reading/writing text.
    code = JAVA_FILE.read_text(encoding="utf-8")
    OUTPUT_DIR.mkdir(exist_ok=True)

    # bedrock-runtime = the data-plane client for invoking models.
    # (plain "bedrock" client is the control plane: listing models, etc.)
    client = boto3.client("bedrock-runtime", region_name=REGION)

    results = {}
    for name, model_id in MODELS.items():
        print(f"\n=== Invoking {name} ({model_id}) ===")
        try:
            result = invoke_model(client, model_id, code)
        except Exception as e:
            print(f"FAILED: {e}")
            print("Common causes: model access not granted in console, wrong "
                  "region, or model requires an inference profile ID.")
            continue

        out_file = OUTPUT_DIR / f"BRD_{name}.md"
        out_file.write_text(result["text"], encoding="utf-8")
        results[name] = result
        print(f"Saved -> {out_file}")
        print(f"Tokens: {result['usage']['inputTokens']} in / "
              f"{result['usage']['outputTokens']} out | {result['seconds']}s")

    # Side-by-side summary for the README comparison table
    print("\n=== COMPARISON SUMMARY ===")
    for name, r in results.items():
        print(f"{name:15} | {r['seconds']:>5}s | "
              f"in={r['usage']['inputTokens']} out={r['usage']['outputTokens']}")


if __name__ == "__main__":
    main()
