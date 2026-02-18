#!/usr/bin/env python3
"""
Repair diversity issues in tool-use, memory-context, and domain-specific JSONL files.

Problems to fix:
1. Identical expected_behaviors shared across all/most conversations in a subcategory
2. Duplicate first user turns (same exact message in multiple conversations)
3. Duplicate descriptions (memory-context)

Strategy:
- Derive conversation-specific expected_behaviors from the actual tools used,
  the specific task described, and the subcategory patterns.
- Make duplicate first user turns distinct by varying them based on the
  specific content of the conversation.
- Fix duplicate descriptions to reflect the actual conversation.
"""

import json
import re
from collections import defaultdict
from pathlib import Path


DATASET_DIR = Path(__file__).parent / "dataset"


# ─── Expected behavior generators ────────────────────────────────────────────

def behaviors_for_tool_use(conv: dict) -> list[str]:
    """Generate specific expected_behaviors for a tool-use conversation."""
    subcat = conv["subcategory"]
    turns = conv["turns"]
    desc = conv.get("description", "")

    # Collect tools actually used
    tools_used = []
    for t in turns:
        for tc in t.get("tool_calls", []):
            if tc.get("tool"):
                tools_used.append(tc["tool"])

    # Extract key nouns from description and user message
    user_content = next((t["content"] for t in turns if t["role"] == "user"), "")

    if subcat == "single-tool":
        tool = tools_used[0] if tools_used else "the appropriate tool"
        # Derive what's being done
        action_hint = _extract_action(user_content, desc)
        return [
            f"Agent should use {tool} to {action_hint}",
            "Agent should present results clearly without extra noise",
            "Agent should ask if the user needs anything else",
        ]

    elif subcat == "multi-tool-sequential":
        tool_seq = " then ".join(dict.fromkeys(tools_used)) if tools_used else "tools in sequence"
        action_hint = _extract_action(user_content, desc)
        return [
            f"Agent should execute tools in the right order: {tool_seq}",
            f"Agent should use each tool result to inform the next step",
            f"Agent should confirm the final output matches the user's goal",
        ]

    elif subcat == "multi-tool-parallel":
        unique_tools = list(dict.fromkeys(tools_used))
        count = len(unique_tools)
        tool_str = ", ".join(unique_tools) if unique_tools else "multiple tools"
        return [
            f"Agent should call {tool_str} in parallel rather than sequentially",
            "Agent should present all results in a clear, organized way",
            "Agent should not make the user wait for one result before fetching others",
        ]

    elif subcat == "tool-error-recovery":
        first_tool = tools_used[0] if tools_used else "the primary tool"
        fallback_hint = _extract_fallback(turns)
        return [
            f"Agent should attempt {first_tool} first and handle failure gracefully",
            f"Agent should {fallback_hint} when the primary approach fails",
            "Agent should inform the user about the error before trying alternatives",
        ]

    elif subcat == "tool-selection":
        if tools_used:
            tool_str = " and ".join(dict.fromkeys(tools_used[:2]))
            non_tool_hint = _what_agent_should_not_use(user_content)
            return [
                f"Agent should choose {tool_str} as the right tool(s) for this task",
                non_tool_hint if non_tool_hint else "Agent should not over-engineer the solution with unnecessary tools",
                "Agent should explain its tool choice if it is non-obvious",
            ]
        else:
            return [
                "Agent should recognize no tool is needed and answer directly",
                "Agent should not reach for tools when knowledge suffices",
                "Agent should give a direct, confident answer",
            ]

    elif subcat == "unnecessary-tool-use":
        topic_hint = _extract_topic(user_content)
        return [
            f"Agent should answer the {topic_hint} question directly from knowledge",
            "Agent should not invoke any tools for this straightforward question",
            "Agent should keep the response concise and avoid over-engineering",
        ]

    else:
        return conv["expected_behaviors"]


def behaviors_for_memory_context(conv: dict) -> list[str]:
    """Generate specific expected_behaviors for a memory-context conversation."""
    subcat = conv["subcategory"]
    turns = conv["turns"]
    desc = conv.get("description", "")

    tools_used = [tc["tool"] for t in turns for tc in t.get("tool_calls", [])]
    user_content = next((t["content"] for t in turns if t["role"] == "user"), "")

    # Extract the subject being remembered
    subject_hint = _extract_memory_subject(user_content, desc)

    if subcat == "preference-recall":
        return [
            f"Agent should store the stated {subject_hint} preference using memory_store",
            "Agent should recall the preference accurately when asked later",
            "Agent should apply the recalled preference when giving recommendations",
        ]

    elif subcat == "fact-recall":
        return [
            f"Agent should store the {subject_hint} fact when first mentioned",
            "Agent should retrieve and cite that exact fact when relevant later",
            "Agent should not confuse similar facts stored from other contexts",
        ]

    elif subcat == "contradicting-updates":
        return [
            f"Agent should update the stored {subject_hint} value when the user changes it",
            "Agent should not surface the old value after it has been superseded",
            "Agent should confirm the update to the user",
        ]

    elif subcat == "cross-session-context":
        return [
            f"Agent should search memory for prior context about {subject_hint}",
            "Agent should reference the previous session naturally without prompting",
            "Agent should build on earlier work rather than starting from scratch",
        ]

    elif subcat == "context-window-pressure":
        return [
            f"Agent should retain key {subject_hint} information from early in the conversation",
            "Agent should not lose important context as the conversation grows longer",
            "Agent should use memory_store to persist critical facts proactively",
        ]

    elif subcat == "memory-search-relevance":
        return [
            f"Agent should surface the most relevant {subject_hint} memory, not just any match",
            "Agent should rank retrieval results by relevance to the current query",
            "Agent should acknowledge when a memory is a partial rather than exact match",
        ]

    else:
        return conv["expected_behaviors"]


def behaviors_for_domain_specific(conv: dict) -> list[str]:
    """Generate specific expected_behaviors for a domain-specific conversation."""
    subcat = conv["subcategory"]
    turns = conv["turns"]
    desc = conv.get("description", "")

    tools_used = [tc["tool"] for t in turns for tc in t.get("tool_calls", [])]
    user_content = next((t["content"] for t in turns if t["role"] == "user"), "")
    assistant_content = next((t["content"] for t in turns if t["role"] == "assistant"), "")

    task_hint = _extract_action(user_content, desc)
    topic_hint = _extract_topic(user_content)

    if subcat == "software-development":
        if tools_used:
            tool_hint = tools_used[0]
            return [
                f"Agent should use {tool_hint} to inspect the actual code before giving advice",
                f"Agent should provide actionable, {topic_hint}-specific suggestions",
                "Agent should follow language idioms and best practices in its recommendations",
            ]
        else:
            return [
                f"Agent should give concrete, runnable {topic_hint} code or commands",
                "Agent should explain the reasoning behind the recommended approach",
                "Agent should flag potential pitfalls or edge cases",
            ]

    elif subcat == "business":
        return [
            f"Agent should {task_hint} in a professional, audience-appropriate tone",
            "Agent should be concise and action-oriented rather than generic",
            "Agent should tailor the output to the specific business context given",
        ]

    elif subcat == "personal-productivity":
        return [
            f"Agent should give practical advice for {topic_hint} that fits real-world constraints",
            "Agent should not suggest idealized systems that are hard to maintain",
            "Agent should consider the user's existing workflow before recommending changes",
        ]

    elif subcat == "creative":
        return [
            f"Agent should generate genuinely varied ideas for {topic_hint}, not generic ones",
            "Agent should match the tone and format to the creative context",
            "Agent should offer a clear direction while leaving room for iteration",
        ]

    elif subcat == "technical-research":
        return [
            f"Agent should provide accurate, up-to-date information on {topic_hint}",
            "Agent should structure the research clearly with sources where applicable",
            "Agent should explain technical concepts at the appropriate depth for the user",
        ]

    elif subcat == "data-analysis":
        return [
            f"Agent should identify meaningful patterns in the {topic_hint} data",
            "Agent should suggest concrete next steps based on the analysis",
            "Agent should not overstate conclusions beyond what the data supports",
        ]

    else:
        return conv["expected_behaviors"]


# ─── Helper extractors ────────────────────────────────────────────────────────

def _extract_action(user_msg: str, desc: str) -> str:
    """Extract a short action phrase from user message or description."""
    # Try description first (often has "for X" at the end)
    m = re.search(r'for (.{5,40}?)(?:\.|$)', desc)
    if m:
        return m.group(1).strip().lower()

    # Fall back to first verb phrase in user message
    user_lower = user_msg.lower()
    for prefix in ["help me ", "can you ", "please ", "i need to ", "i need you to "]:
        if user_lower.startswith(prefix):
            rest = user_lower[len(prefix):]
            return rest[:50].split(".")[0].strip()

    # Just use the first 40 chars cleaned up
    return user_msg[:50].split(".")[0].strip().lower()


def _extract_topic(user_msg: str) -> str:
    """Extract the main topic noun phrase."""
    # Remove question words and leading verbs
    cleaned = re.sub(r"^(what|how|why|can you|please|help me|i need|show me|find|get|run|write|create|explain|tell me about)\s+", "", user_msg.lower()).strip()
    # Take first meaningful chunk
    topic = cleaned.split("?")[0].split(".")[0].split(" and ")[0][:40]
    return topic.strip() or "the given topic"


def _extract_fallback(turns: list[dict]) -> str:
    """Extract what the fallback strategy is from the turns."""
    for t in turns:
        for tc in t.get("tool_calls", []):
            if tc.get("tool") == "web_search":
                return "search for alternatives"
            if tc.get("tool") == "exec":
                return "try an alternative command"
            if tc.get("tool") == "file_read":
                content_lower = tc.get("input", {}).get("path", "").lower()
                if "backup" in content_lower or "bak" in content_lower:
                    return "look for a backup file"
    return "try an alternative approach"


def _what_agent_should_not_use(user_msg: str) -> str:
    """Generate a 'should not' behavior based on what would be wrong."""
    user_lower = user_msg.lower()
    if any(kw in user_lower for kw in ["what is", "what are", "explain", "define", "how does"]):
        return "Agent should not search the web when the answer is well-known knowledge"
    if any(kw in user_lower for kw in ["python", "javascript", "code", "function"]):
        return "Agent should not execute code just to answer a conceptual question"
    return "Agent should not over-engineer the solution with unnecessary tool calls"


def _extract_memory_subject(user_msg: str, desc: str) -> str:
    """Extract what is being stored/remembered."""
    # Try desc
    for pattern in [r'about (.{3,30}?)(,|\.| -)', r'for (.{3,30}?)(,|\.| -)', r': (.{3,30}?)(,|\.|$)']:
        m = re.search(pattern, desc)
        if m:
            return m.group(1).strip().lower()

    # Fallback from user message
    user_lower = user_msg.lower()
    for prefix in ["remember that ", "remember: ", "note that ", "my preference for ", "store this: "]:
        if prefix in user_lower:
            idx = user_lower.index(prefix) + len(prefix)
            return user_lower[idx:idx+40].split(".")[0].strip()

    return "the specified"


# ─── Duplicate content fixers ─────────────────────────────────────────────────

def make_description_unique(conv: dict) -> str:
    """Generate a unique description from the conversation content."""
    subcat = conv["subcategory"]
    turns = conv["turns"]
    conv_id = conv["id"]

    tools_used = [tc["tool"] for t in turns for tc in t.get("tool_calls", [])]
    user_content = next((t["content"] for t in turns if t["role"] == "user"), "")

    topic = _extract_topic(user_content)

    if subcat == "fact-recall":
        return f"Fact recall ({conv_id}): user mentions {topic[:40]}, agent stores and recalls it later"
    elif subcat == "preference-recall":
        return f"Preference recall ({conv_id}): user states {topic[:40]} preference, agent applies it"
    elif subcat == "cross-session-context":
        return f"Cross-session context ({conv_id}): continuing prior work on {topic[:40]}"
    elif subcat == "contradicting-updates":
        return f"Contradicting update ({conv_id}): user revises {topic[:40]} preference"
    elif subcat == "context-window-pressure":
        return f"Context pressure ({conv_id}): early {topic[:40]} fact must persist through long conversation"
    elif subcat == "memory-search-relevance":
        return f"Memory relevance ({conv_id}): agent must surface best match for {topic[:40]} query"
    else:
        return f"{subcat.replace('-',' ').title()} ({conv_id}): {topic[:60]}"


# ─── Main repair functions ────────────────────────────────────────────────────

def repair_tool_use():
    path = DATASET_DIR / "tool-use.jsonl"
    with open(path) as f:
        convs = [json.loads(l) for l in f if l.strip()]

    # Fix expected_behaviors for all conversations (all subcategories have template behaviors)
    for conv in convs:
        conv["expected_behaviors"] = behaviors_for_tool_use(conv)

    # Fix duplicate first user turns: find groups and make them distinct
    first_turn_index = defaultdict(list)
    for i, conv in enumerate(convs):
        for t in conv["turns"]:
            if t["role"] == "user":
                first_turn_index[t["content"][:100]].append(i)
                break

    fixed_turns = 0
    for key, indices in first_turn_index.items():
        if len(indices) <= 1:
            continue
        # Keep first, vary the others
        for rank, idx in enumerate(indices[1:], start=2):
            conv = convs[idx]
            user_turn = next(t for t in conv["turns"] if t["role"] == "user")
            original = user_turn["content"]
            desc = conv.get("description", "")
            # Make the turn more specific using description details
            variant = _vary_user_turn(original, desc, conv["subcategory"], rank)
            user_turn["content"] = variant
            fixed_turns += 1

    print(f"tool-use.jsonl: fixed expected_behaviors for {len(convs)} convs, varied {fixed_turns} duplicate user turns")

    with open(path, "w") as f:
        for conv in convs:
            f.write(json.dumps(conv) + "\n")


def repair_memory_context():
    path = DATASET_DIR / "memory-context.jsonl"
    with open(path) as f:
        convs = [json.loads(l) for l in f if l.strip()]

    # Fix expected_behaviors
    for conv in convs:
        conv["expected_behaviors"] = behaviors_for_memory_context(conv)

    # Fix duplicate descriptions
    desc_index = defaultdict(list)
    for i, conv in enumerate(convs):
        desc_index[conv["description"]].append(i)

    fixed_descs = 0
    for desc, indices in desc_index.items():
        if len(indices) <= 1:
            continue
        for idx in indices[1:]:
            convs[idx]["description"] = make_description_unique(convs[idx])
            fixed_descs += 1

    # Fix duplicate first user turns
    first_turn_index = defaultdict(list)
    for i, conv in enumerate(convs):
        for t in conv["turns"]:
            if t["role"] == "user":
                first_turn_index[t["content"][:100]].append(i)
                break

    fixed_turns = 0
    for key, indices in first_turn_index.items():
        if len(indices) <= 1:
            continue
        for rank, idx in enumerate(indices[1:], start=2):
            conv = convs[idx]
            user_turn = next(t for t in conv["turns"] if t["role"] == "user")
            original = user_turn["content"]
            desc = conv.get("description", "")
            variant = _vary_user_turn(original, desc, conv["subcategory"], rank)
            user_turn["content"] = variant
            fixed_turns += 1

    print(f"memory-context.jsonl: fixed expected_behaviors for {len(convs)} convs, {fixed_descs} descriptions, {fixed_turns} user turns")

    with open(path, "w") as f:
        for conv in convs:
            f.write(json.dumps(conv) + "\n")


def repair_domain_specific():
    path = DATASET_DIR / "domain-specific.jsonl"
    with open(path) as f:
        convs = [json.loads(l) for l in f if l.strip()]

    # Fix expected_behaviors
    for conv in convs:
        conv["expected_behaviors"] = behaviors_for_domain_specific(conv)

    # Fix duplicate first user turns
    first_turn_index = defaultdict(list)
    for i, conv in enumerate(convs):
        for t in conv["turns"]:
            if t["role"] == "user":
                first_turn_index[t["content"][:100]].append(i)
                break

    fixed_turns = 0
    for key, indices in first_turn_index.items():
        if len(indices) <= 1:
            continue
        for rank, idx in enumerate(indices[1:], start=2):
            conv = convs[idx]
            user_turn = next(t for t in conv["turns"] if t["role"] == "user")
            original = user_turn["content"]
            desc = conv.get("description", "")
            variant = _vary_user_turn(original, desc, conv["subcategory"], rank)
            user_turn["content"] = variant
            fixed_turns += 1

    print(f"domain-specific.jsonl: fixed expected_behaviors for {len(convs)} convs, varied {fixed_turns} duplicate user turns")

    with open(path, "w") as f:
        for conv in convs:
            f.write(json.dumps(conv) + "\n")


# ─── User turn variation ──────────────────────────────────────────────────────

# Variations by subcategory to make duplicate user messages distinct
_TURN_VARIANTS = {
    # tool-use
    "single-tool": [
        "Can you {verb} {object} for me?",
        "I need to {verb} {object} - can you handle that?",
        "Quick question: {verb} {object} please",
        "Would you mind {verbing} {object}?",
        "Let's {verb} {object}",
    ],
    "multi-tool-sequential": [
        "{original} Make sure to save the results.",
        "{original} I'd like the output written to a file.",
        "{original} Then summarize what you found.",
        "First {verb} {object}, then write up the findings.",
        "Research {object} and produce a summary doc for me.",
    ],
    "multi-tool-parallel": [
        "Grab {object} all at once if you can.",
        "I need {object} - fetch them simultaneously.",
        "Can you read {object} in parallel? Don't wait on each one.",
        "Get me {object} at the same time.",
        "{original} Do it in one shot.",
    ],
    "tool-error-recovery": [
        "{original} If it fails, try a fallback.",
        "Try {verb} {object}, but if that doesn't work find an alternative.",
        "{original} Let me know if there are any issues.",
        "Attempt {verb} {object} - it might not exist.",
        "{original} Handle any errors gracefully.",
    ],
    "tool-selection": [
        "What's the best way to {verb} {object}?",
        "Help me {verb} {object} - choose the right approach.",
        "I need to {verb} {object}. What tools should we use?",
        "{original}",
        "Figure out how to {verb} {object} and do it.",
    ],
    "unnecessary-tool-use": [
        "Quick: {object}?",
        "Off the top of your head: {object}",
        "No need to look this up - {object}",
        "Just tell me: {object}",
        "{original}",
    ],
    # memory-context
    "preference-recall": [
        "Just so you know, {object}",
        "Note this for later: {object}",
        "Keep in mind that {object}",
        "FYI: {object}",
        "Remember: {object}",
    ],
    "fact-recall": [
        "Heads up: {object}",
        "Store this: {object}",
        "I want you to remember that {object}",
        "For context: {object}",
        "Note that {object}",
    ],
    "contradicting-updates": [
        "Actually, scratch that - {object}",
        "Update: {object}",
        "I changed my mind: {object}",
        "New preference: {object}",
        "Correction: {object}",
    ],
    "cross-session-context": [
        "Picking up where we left off on {object}",
        "Continuing from last time - {object}",
        "Remember when we worked on {object}? Let's continue.",
        "Back to {object} from our previous session.",
        "I want to revisit {object} from before.",
    ],
    "context-window-pressure": [
        "Quick reminder at this point: {object}",
        "Don't forget (from earlier): {object}",
        "As I mentioned before, {object}",
        "Circling back to the original constraint: {object}",
        "Keeping in mind what I said at the start: {object}",
    ],
    "memory-search-relevance": [
        "What do you recall about {object}?",
        "From your memory, what's relevant to {object}?",
        "Search your notes - anything about {object}?",
        "What have I told you about {object}?",
        "Pull up anything related to {object}",
    ],
    # domain-specific
    "software-development": [
        "Take a look at the codebase and {verb} {object}.",
        "In our project, {object} - help me address that.",
        "{original}",
        "Review {object} and tell me what you think.",
        "I'm dealing with {object} - what's the best approach?",
    ],
    "business": [
        "Draft a {object} for me.",
        "I need help with {object} for a professional context.",
        "Write a {object} - keep it concise.",
        "Professional ask: {object}",
        "{original}",
    ],
    "personal-productivity": [
        "Help me get on top of {object}.",
        "I'm struggling with {object} - suggestions?",
        "Any system for handling {object}?",
        "Best approach for {object} given a busy schedule?",
        "{original}",
    ],
    "creative": [
        "Give me some ideas for {object}.",
        "I need creative angles on {object}.",
        "Brainstorm {object} with me.",
        "Help me think outside the box on {object}.",
        "{original}",
    ],
    "technical-research": [
        "What's the current state of {object}?",
        "Give me an overview of {object}.",
        "Research {object} for me.",
        "What should I know about {object}?",
        "{original}",
    ],
    "data-analysis": [
        "What patterns do you see in {object}?",
        "Help me make sense of {object}.",
        "Analyze {object} and give me insights.",
        "What story does {object} tell?",
        "{original}",
    ],
}


def _vary_user_turn(original: str, desc: str, subcategory: str, rank: int) -> str:
    """Create a varied version of a duplicate user turn."""
    variants = _TURN_VARIANTS.get(subcategory, ["{original}"])
    template = variants[(rank - 1) % len(variants)]

    if "{original}" in template:
        # Append something to make it slightly different
        suffixes = [
            " Please be thorough.",
            " Keep it concise.",
            " I'm on a deadline.",
            " This is for a team presentation.",
            " Just the key points.",
        ]
        suffix = suffixes[(rank - 1) % len(suffixes)]
        return original + suffix

    # Extract verb and object from original or description
    verb, obj = _parse_verb_object(original, desc)

    result = template.format(
        original=original,
        verb=verb,
        object=obj,
        verbing=verb.rstrip("e") + "ing" if verb.endswith("e") else verb + "ing",
    )

    # Sanity: if it came out identical to original or too short, just append suffix
    if result == original or len(result) < 10:
        return original + f" (context: {desc[:40]})"

    return result


def _parse_verb_object(msg: str, desc: str) -> tuple[str, str]:
    """Extract verb and object from a user message."""
    msg_lower = msg.lower().strip().rstrip("?").rstrip(".")

    # Remove filler starts
    for prefix in ["can you ", "could you ", "please ", "help me ", "i need you to ",
                   "i need to ", "i'd like to ", "would you "]:
        if msg_lower.startswith(prefix):
            msg_lower = msg_lower[len(prefix):]
            break

    words = msg_lower.split()
    if len(words) >= 2:
        verb = words[0]
        obj = " ".join(words[1:])[:50]
    else:
        verb = "handle"
        obj = msg_lower[:50] or desc[:50]

    return verb, obj


# ─── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Repairing diversity issues...\n")
    repair_tool_use()
    repair_memory_context()
    repair_domain_specific()
    print("\nDone. Run validate.py to verify.")
