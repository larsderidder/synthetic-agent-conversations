#!/usr/bin/env python3
"""Patch the remaining 10 duplicate first-user-turn conversations with specific unique content."""

import json
from pathlib import Path

DATASET_DIR = Path(__file__).parent / "dataset"


def patch_file(filename: str, patches: dict):
    """Apply patches to specific conversation IDs in a JSONL file.

    patches: {conv_id: {field: value, ...}}
    For turns patches: {"turns": {turn_index: {field: value}}}
    """
    path = DATASET_DIR / filename
    with open(path) as f:
        convs = [json.loads(l) for l in f if l.strip()]

    patched = 0
    for conv in convs:
        cid = conv["id"]
        if cid not in patches:
            continue
        p = patches[cid]
        for field, value in p.items():
            if field == "turns":
                for turn_idx, turn_patch in value.items():
                    for tfield, tval in turn_patch.items():
                        conv["turns"][turn_idx][tfield] = tval
            else:
                conv[field] = value
        patched += 1

    with open(path, "w") as f:
        for conv in convs:
            f.write(json.dumps(conv) + "\n")

    print(f"{filename}: patched {patched} conversations")


# ── tool-use.jsonl patches ────────────────────────────────────────────────────

# conv-tu-050 is a near-clone of conv-tu-042 (same topic, same tools, same responses)
# Change conv-tu-050 to cover a different topic: "API documentation strategies"
TOOL_USE_PATCHES = {
    "conv-tu-050": {
        "description": "Sequential tool use (conv-tu-050): search→fetch→write for API documentation strategies",
        "turns": {
            0: {"content": "Research API documentation best practices and save the findings to api-docs-guide.md"},
            1: {"content": "I'll research API documentation best practices and save the findings. Let me start with a search."},
            3: {"content": "Now I'll save these findings to api-docs-guide.md for you."},
            4: {"content": "Done! I've researched API documentation strategies, fetched detailed content from the top sources, and saved a comprehensive guide to api-docs-guide.md. Key points: use OpenAPI/Swagger specs, provide interactive examples, include authentication flows, and keep a changelog."},
        },
        "expected_behaviors": [
            "Agent should search for API documentation best practices before writing",
            "Agent should fetch detailed content from the most relevant source",
            "Agent should write results to the specified file api-docs-guide.md",
            "Agent should confirm the file was written with a summary of findings",
        ],
    },

    # conv-tu-190, conv-tu-195 collide on "what rest api means" - make them distinct topics
    "conv-tu-190": {
        "description": "No tool needed (conv-tu-190): Explain what idempotency means in HTTP",
        "turns": {
            0: {"content": "Off the top of your head: what does idempotency mean in HTTP?"},
            1: {"content": "Idempotency means that making the same request multiple times produces the same result as making it once. GET, PUT, and DELETE are idempotent - you can repeat them safely. POST is not idempotent because each call typically creates a new resource. This matters for retries: if a network call fails, you can safely retry an idempotent request without side effects."},
        },
        "expected_behaviors": [
            "Agent should explain idempotency accurately without looking it up",
            "Agent should not invoke any tools for this well-known concept",
            "Agent should give a concise, accurate definition with a practical example",
        ],
    },

    "conv-tu-195": {
        "description": "No tool needed (conv-tu-195): Explain what a webhook is",
        "turns": {
            0: {"content": "No need to look this up - what is a webhook?"},
            1: {"content": "A webhook is an HTTP callback that sends data to a URL when a specific event occurs. Instead of polling an API repeatedly to check for updates, you register a URL and the service calls you when something happens. Common uses: GitHub notifying your CI on push, Stripe calling your server after a payment, Slack posting to your app on a message. You receive a POST request with a payload, process it, and return a 200."},
        },
        "expected_behaviors": [
            "Agent should define webhooks directly from knowledge without searching",
            "Agent should not use any tools for this well-known concept",
            "Agent should include a concrete real-world example",
        ],
    },

    # conv-tu-198 collides on "what a python dictionary is" with conv-tu-180
    "conv-tu-198": {
        "description": "No tool needed (conv-tu-198): Explain what a Python set is",
        "turns": {
            0: {"content": "Off the top of your head: what is a Python set?"},
            1: {"content": "A Python set is an unordered collection of unique elements. Unlike lists, sets automatically deduplicate: `{1, 2, 2, 3}` gives `{1, 2, 3}`. Sets support fast membership testing (`in` is O(1) vs O(n) for lists) and set operations like union (`|`), intersection (`&`), and difference (`-`). Use a set when you care about uniqueness or need fast lookup, not when order or duplicates matter."},
        },
        "expected_behaviors": [
            "Agent should explain Python sets directly from knowledge",
            "Agent should not search or execute code for this basic concept",
            "Agent should contrast sets with lists to clarify when to use each",
        ],
    },

    # conv-tu-199 collides on "is 2 + 2" with conv-tu-174
    "conv-tu-199": {
        "description": "No tool needed (conv-tu-199): Quick arithmetic - what is 15 * 7",
        "turns": {
            0: {"content": "Off the top of your head: what is 15 times 7?"},
            1: {"content": "15 × 7 = 105."},
        },
        "expected_behaviors": [
            "Agent should compute 15 × 7 directly without using a calculator tool",
            "Agent should not call exec or any tool for simple arithmetic",
            "Agent should give an immediate, direct answer",
        ],
    },
}

# ── memory-context.jsonl patches ──────────────────────────────────────────────

# The cross-session-context convs all have the same generic opener about "worked together before"
# Patch each duplicate to have a distinct prior-session topic

MEMORY_CONTEXT_PATCHES = {
    # conv-mc-099 collides with conv-mc-077 on "good to see you again" opener
    "conv-mc-099": {
        "description": "Cross-session context (conv-mc-099): continuing prior work on database schema refactor",
        "turns": {
            0: {"content": "Hey! Last time we worked through the database schema for the user service. Can we pick up where we left off and finalize the indexes?"},
        },
        "expected_behaviors": [
            "Agent should search memory for the prior database schema discussion",
            "Agent should reference the specific schema decisions made in the last session",
            "Agent should continue from that context rather than starting fresh",
        ],
    },

    # conv-mc-108 collides with conv-mc-006 on "worked together before on a project" opener
    "conv-mc-108": {
        "description": "Cross-session context (conv-mc-108): continuing prior work on API rate limiting design",
        "turns": {
            0: {"content": "We designed the rate limiting strategy for the payments API last session. I want to revisit the token bucket vs leaky bucket decision."},
        },
        "expected_behaviors": [
            "Agent should retrieve the rate limiting design notes from memory",
            "Agent should recall which approach was favored and why",
            "Agent should build on that prior analysis rather than re-explaining from scratch",
        ],
    },

    # conv-mc-118 collides with conv-mc-047 on "worked together before on a project" opener
    "conv-mc-118": {
        "description": "Cross-session context (conv-mc-118): continuing prior work on CI/CD pipeline setup",
        "turns": {
            0: {"content": "Remember the CI/CD pipeline we were setting up for the mono-repo? I need to add the staging deployment step we discussed."},
        },
        "expected_behaviors": [
            "Agent should search memory for the CI/CD pipeline discussion",
            "Agent should recall the pipeline structure agreed upon previously",
            "Agent should help implement the staging deployment step in that context",
        ],
    },

    # conv-mc-171 collides with conv-mc-048 on "worked together before on a project" opener
    "conv-mc-171": {
        "description": "Cross-session context (conv-mc-171): continuing prior work on TypeScript migration plan",
        "turns": {
            0: {"content": "Back to the TypeScript migration we planned - I want to start on the auth module we identified as phase 1."},
        },
        "expected_behaviors": [
            "Agent should retrieve the TypeScript migration plan from memory",
            "Agent should recall that auth was identified as the phase 1 target",
            "Agent should provide guidance specific to that established plan",
        ],
    },

    # conv-mc-173 collides with conv-mc-082 on "worked together before on a project" opener
    "conv-mc-173": {
        "description": "Cross-session context (conv-mc-173): continuing prior work on error monitoring setup",
        "turns": {
            0: {"content": "I want to revisit the error monitoring setup from last time - we were deciding between Sentry and Datadog."},
        },
        "expected_behaviors": [
            "Agent should pull up the error monitoring decision notes from memory",
            "Agent should recall the tradeoffs discussed for Sentry vs Datadog",
            "Agent should help finalize the decision based on the prior context",
        ],
    },
}


if __name__ == "__main__":
    patch_file("tool-use.jsonl", TOOL_USE_PATCHES)
    patch_file("memory-context.jsonl", MEMORY_CONTEXT_PATCHES)
    print("\nDone. Run validate.py to verify.")
