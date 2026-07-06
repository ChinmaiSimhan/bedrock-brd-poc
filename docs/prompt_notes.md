# Prompt Design Notes

Why the prompt in `generate_brd.py` looks the way it does:

1. **Role assignment (system prompt).** "Senior business analyst" pushes the
   model's vocabulary toward stakeholder language before it sees any code.

2. **Explicit section structure.** Fixed sections make outputs from different
   models directly comparable, and produce a document you can hand over as-is.

3. **"Do NOT mention Java/classes/methods".** Negative constraint that stops the
   most common failure mode: the model writing a code walkthrough instead of a BRD.

4. **Rules table with columns.** Forcing tabular output makes the model enumerate
   every threshold instead of summarizing vaguely. Easy to audit against the code.

5. **Assumptions & Gaps section.** Gives the model a sanctioned place to express
   uncertainty — dramatically reduces hallucinated requirements.

6. **temperature=0.2.** Requirements extraction is a factual task; low temperature
   trades creativity for consistency and repeatability.

Experiment ideas if you have time:
- Remove the "Do NOT mention Java" line and watch quality drop — great demo of prompt impact.
- Raise temperature to 0.9 and compare run-to-run variance.
- Ask for JSON output instead of Markdown (path toward automation).
