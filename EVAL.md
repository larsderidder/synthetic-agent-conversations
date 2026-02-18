# Evaluation: Synthetic Agent Conversation Dataset

## Overview
Every generated conversation gets scored by an LLM judge. Conversations that fail get regenerated. The goal is a dataset where every conversation is high quality.

## Evaluation Loop

```
Generate batch → Judge batch → Flag failures → Regenerate failures → Re-judge → Ship
```

Run this per-file (e.g. all of `tool-use.jsonl` at once).

## Judge Prompt

For each conversation, send to the judge model:

```
You are evaluating the quality of a synthetic AI agent conversation.

## Conversation
{conversation JSON}

## Expected Behaviors
{expected_behaviors list}

## Score each dimension (0-3):

1. **Realism** - Do user messages sound like a real human? Is the conversation flow natural?
   0 = robotic/formulaic, 1 = somewhat stiff, 2 = mostly natural, 3 = indistinguishable from real

2. **Tool Use Quality** - Are tool calls appropriate? Are inputs realistic? Are outputs plausible?
   0 = wrong tools/nonsensical, 1 = correct but contrived, 2 = appropriate and realistic, 3 = exactly what a good agent would do
   (Score N/A if no tool calls)

3. **Behavioral Alignment** - Does the assistant satisfy the expected behaviors listed?
   0 = misses most, 1 = hits some, 2 = hits most, 3 = all satisfied

4. **Diversity** - Does this conversation feel distinct, or could it be a template with swapped nouns?
   0 = generic template, 1 = some unique elements, 2 = distinct scenario, 3 = memorable/creative

5. **Educational Value** - Would this conversation teach something about how agents should behave?
   0 = trivial/obvious, 1 = somewhat useful, 2 = good example, 3 = reference-quality example

## Output (JSON only):
{
  "scores": {"realism": N, "tool_use": N, "behavioral": N, "diversity": N, "educational": N},
  "total": N,
  "pass": true/false,
  "issues": ["list of specific problems if any"],
  "suggestion": "how to fix if failed"
}
```

## Pass/Fail Criteria

- **Pass:** total >= 11 (out of 15) AND no dimension scores 0
- **Fail:** total < 11 OR any dimension scores 0

Conversations scoring N/A on tool_use are judged out of 12, pass threshold 9.

## Regeneration

Failed conversations get regenerated with:
1. The original category/subcategory/difficulty requirements
2. The judge's `issues` and `suggestion` as additional guidance
3. A note: "The previous attempt failed because: {issues}. Avoid these problems."

Max 2 regeneration attempts per conversation. If it fails 3 times, skip it and note in stats.

## Final Quality Gate

After all conversations pass individual eval, run a batch diversity check:
- Sample 20 conversations per category
- Ask the judge: "Are these 20 conversations sufficiently diverse? Flag any that are too similar."
- Deduplicate/regenerate as needed

## Output

After eval, update `stats.json` with:
```json
{
  "eval": {
    "total_judged": 1000,
    "passed_first_try": 780,
    "passed_after_regen": 180,
    "failed_permanently": 40,
    "avg_score": 12.3,
    "score_distribution": {"11": 120, "12": 250, "13": 300, "14": 200, "15": 90}
  }
}
```
