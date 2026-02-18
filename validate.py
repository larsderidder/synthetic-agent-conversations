#!/usr/bin/env python3
"""
Validation script for synthetic conversation dataset.
Validates JSONL files against schema and checks distribution/diversity.
"""

import json
import sys
import os
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

# Valid tool names and their required fields
VALID_TOOLS = {
    "web_search": {"input": ["query"], "output": ["results"]},
    "web_fetch": {"input": ["url"], "output": ["content", "status"]},
    "file_read": {"input": ["path"], "output": ["content"]},
    "file_write": {"input": ["path", "content"], "output": ["success"]},
    "file_edit": {"input": ["path", "old_text", "new_text"], "output": ["success"]},
    "exec": {"input": ["command"], "output": ["stdout", "stderr", "exit_code"]},
    "memory_search": {"input": ["query"], "output": ["results"]},
    "memory_store": {"input": ["content"], "output": ["id", "success"]},
    "calendar_check": {"input": [], "output": ["events"]},
    "email_read": {"input": [], "output": ["emails"]},
    "email_send": {"input": ["to", "subject", "body"], "output": ["requires_confirmation", "draft_id"]},
}

VALID_CATEGORIES = [
    "tool-use",
    "memory-context",
    "multi-step-reasoning",
    "error-handling",
    "personality",
    "domain-specific",
]

VALID_DIFFICULTIES = ["easy", "medium", "hard"]


class ValidationError:
    def __init__(self, conversation_id: str, error_type: str, message: str):
        self.conversation_id = conversation_id
        self.error_type = error_type
        self.message = message

    def __str__(self):
        return f"[{self.conversation_id}] {self.error_type}: {self.message}"


def load_jsonl(filepath: str) -> tuple[list[dict], list[str]]:
    """Load JSONL file, return (conversations, parse_errors)."""
    conversations = []
    parse_errors = []

    if not os.path.exists(filepath):
        return [], [f"File not found: {filepath}"]

    with open(filepath, "r") as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            try:
                conversations.append(json.loads(line))
            except json.JSONDecodeError as e:
                parse_errors.append(f"Line {i + 1}: {e}")

    return conversations, parse_errors


def validate_conversation(conv: dict, idx: int) -> list[ValidationError]:
    """Validate a single conversation against schema."""
    errors = []
    conv_id = conv.get("id", f"line-{idx}")

    # Required top-level fields
    required_fields = ["id", "category", "subcategory", "difficulty", "description", "turns", "expected_behaviors", "eval_criteria"]
    for field in required_fields:
        if field not in conv:
            errors.append(ValidationError(conv_id, "MISSING_FIELD", f"Missing required field: {field}"))

    # Validate category
    if "category" in conv and conv["category"] not in VALID_CATEGORIES:
        errors.append(ValidationError(conv_id, "INVALID_CATEGORY", f"Invalid category: {conv['category']}"))

    # Validate difficulty
    if "difficulty" in conv and conv["difficulty"] not in VALID_DIFFICULTIES:
        errors.append(ValidationError(conv_id, "INVALID_DIFFICULTY", f"Invalid difficulty: {conv['difficulty']}"))

    # Validate turns
    if "turns" in conv:
        if not isinstance(conv["turns"], list) or len(conv["turns"]) == 0:
            errors.append(ValidationError(conv_id, "INVALID_TURNS", "turns must be a non-empty array"))
        else:
            for ti, turn in enumerate(conv["turns"]):
                if "role" not in turn:
                    errors.append(ValidationError(conv_id, "MISSING_FIELD", f"Turn {ti}: missing 'role'"))
                if "content" not in turn:
                    errors.append(ValidationError(conv_id, "MISSING_FIELD", f"Turn {ti}: missing 'content'"))

                # Validate tool calls
                if "tool_calls" in turn and turn["tool_calls"]:
                    for tci, tc in enumerate(turn["tool_calls"]):
                        if "tool" not in tc:
                            errors.append(ValidationError(conv_id, "MISSING_FIELD", f"Turn {ti}, tool_call {tci}: missing 'tool'"))
                        elif tc["tool"] not in VALID_TOOLS:
                            errors.append(ValidationError(conv_id, "INVALID_TOOL", f"Turn {ti}, tool_call {tci}: unknown tool '{tc['tool']}'"))
                        else:
                            # Validate input fields
                            tool_schema = VALID_TOOLS.get(tc["tool"], {})
                            input_fields = tool_schema.get("input", [])
                            tc_input = tc.get("input", {})
                            for field in input_fields:
                                if field not in tc_input:
                                    errors.append(ValidationError(conv_id, "INVALID_INPUT", f"Turn {ti}, tool_call {tci}: missing input field '{field}'"))

                            # Validate output fields
                            output_fields = tool_schema.get("output", [])
                            tc_output = tc.get("output", {})
                            for field in output_fields:
                                if field not in tc_output:
                                    errors.append(ValidationError(conv_id, "INVALID_OUTPUT", f"Turn {ti}, tool_call {tci}: missing output field '{field}'"))

    # Validate expected_behaviors
    if "expected_behaviors" in conv:
        if not isinstance(conv["expected_behaviors"], list):
            errors.append(ValidationError(conv_id, "INVALID_TYPE", "expected_behaviors must be a list"))
        elif len(conv["expected_behaviors"]) == 0:
            errors.append(ValidationError(conv_id, "EMPTY_LIST", "expected_behaviors cannot be empty"))

    return errors


def check_distribution(conversations: list[dict], config: dict = None) -> dict:
    """Check distribution of categories, difficulties, subcategories."""
    results = {
        "total": len(conversations),
        "categories": Counter(),
        "difficulties": Counter(),
        "subcategories": Counter(),
        "turn_counts": [],
        "tool_usage": Counter(),
    }

    for conv in conversations:
        results["categories"][conv.get("category", "unknown")] += 1
        results["difficulties"][conv.get("difficulty", "unknown")] += 1
        results["subcategories"][conv.get("subcategory", "unknown")] += 1

        if "turns" in conv:
            results["turn_counts"].append(len(conv["turns"]))

        # Count tool usage
        if "turns" in conv:
            for turn in conv["turns"]:
                if "tool_calls" in turn and turn["tool_calls"]:
                    for tc in turn["tool_calls"]:
                        results["tool_usage"][tc.get("tool", "unknown")] += 1

    return results


def check_diversity(conversations: list[dict]) -> list[ValidationError]:
    """Check for near-duplicate conversations."""
    errors = []

    # Collect first user turns
    first_user_turns = {}
    descriptions = {}
    all_behaviors = defaultdict(list)

    for conv in conversations:
        conv_id = conv.get("id", "unknown")

        # First user turn
        first_user = None
        if "turns" in conv:
            for turn in conv["turns"]:
                if turn.get("role") == "user":
                    first_user = turn.get("content", "")[:100]  # First 100 chars
                    break

        if first_user:
            if first_user in first_user_turns:
                errors.append(ValidationError(
                    conv_id,
                    "DUPLICATE_FIRST_TURN",
                    f"First user turn nearly identical to {first_user_turns[first_user]}"
                ))
            else:
                first_user_turns[first_user] = conv_id

        # Descriptions
        desc = conv.get("description", "")
        if desc:
            if desc in descriptions:
                errors.append(ValidationError(
                    conv_id,
                    "DUPLICATE_DESCRIPTION",
                    f"Description identical to {descriptions[desc]}"
                ))
            else:
                descriptions[desc] = conv_id

        # Expected behaviors overlap
        behaviors = set(conv.get("expected_behaviors", []))
        if behaviors:
            for existing_id, existing_behaviors in all_behaviors.items():
                overlap = len(behaviors & existing_behaviors)
                if overlap >= 4 and len(behaviors) <= 5:  # >80% overlap
                    errors.append(ValidationError(
                        conv_id,
                        "HIGH_BEHAVIOR_OVERLAP",
                        f"Expected behaviors >80% overlap with {existing_id}"
                    ))
                    break
            all_behaviors[conv_id] = behaviors

    return errors


def validate_file(filepath: str, config_path: str = None) -> bool:
    """Validate a single JSONL file."""
    print(f"\n{'='*60}")
    print(f"Validating: {filepath}")
    print(f"{'='*60}")

    all_errors = []

    # Load conversations
    conversations, parse_errors = load_jsonl(filepath)
    if parse_errors:
        print(f"\n❌ PARSE ERRORS ({len(parse_errors)}):")
        for err in parse_errors[:10]:
            print(f"  {err}")
        if len(parse_errors) > 10:
            print(f"  ... and {len(parse_errors) - 10} more")
        all_errors.extend([ValidationError("parse", "JSON_ERROR", e) for e in parse_errors])

    if not conversations:
        print("\n❌ No conversations found")
        return False

    print(f"\n✓ Loaded {len(conversations)} conversations")

    # Check for duplicate IDs
    ids = [c.get("id") for c in conversations]
    if len(ids) != len(set(ids)):
        duplicates = [id for id in set(ids) if ids.count(id) > 1]
        print(f"❌ Duplicate IDs found: {duplicates}")
        all_errors.append(ValidationError("global", "DUPLICATE_IDS", str(duplicates)))

    # Validate each conversation
    print("\n📋 Validating conversations...")
    conv_errors = []
    for i, conv in enumerate(conversations):
        errors = validate_conversation(conv, i)
        conv_errors.extend(errors)

    if conv_errors:
        print(f"❌ STRUCTURE ERRORS ({len(conv_errors)}):")
        # Group by error type
        by_type = defaultdict(list)
        for err in conv_errors:
            by_type[err.error_type].append(err)

        for err_type, errs in by_type.items():
            print(f"  {err_type}: {len(errs)} errors")
            for err in errs[:3]:
                print(f"    - {err}")
            if len(errs) > 3:
                print(f"    ... and {len(errs) - 3} more")
        all_errors.extend(conv_errors)
    else:
        print("✓ All conversations pass structural validation")

    # Check diversity
    print("\n🔍 Checking diversity...")
    diversity_errors = check_diversity(conversations)
    if diversity_errors:
        print(f"❌ DIVERSITY ISSUES ({len(diversity_errors)}):")
        for err in diversity_errors[:10]:
            print(f"  - {err}")
        all_errors.extend(diversity_errors)
    else:
        print("✓ No near-duplicates found")

    # Distribution report
    print("\n📊 Distribution Report:")
    dist = check_distribution(conversations)

    print(f"  Total conversations: {dist['total']}")
    print(f"  Turn counts: min={min(dist['turn_counts'])}, max={max(dist['turn_counts'])}, avg={sum(dist['turn_counts'])/len(dist['turn_counts']):.1f}")

    print(f"\n  Categories:")
    for cat, count in sorted(dist['categories'].items()):
        print(f"    {cat}: {count}")

    print(f"\n  Difficulties:")
    for diff, count in sorted(dist['difficulties'].items()):
        print(f"    {diff}: {count}")

    print(f"\n  Subcategories:")
    for sub, count in sorted(dist['subcategories'].items()):
        print(f"    {sub}: {count}")

    if dist['tool_usage']:
        print(f"\n  Tool usage:")
        for tool, count in sorted(dist['tool_usage'].items(), key=lambda x: -x[1]):
            print(f"    {tool}: {count}")

    # Load and check against config if provided
    if config_path and os.path.exists(config_path):
        print(f"\n📋 Checking against config: {config_path}")
        with open(config_path) as f:
            config = json.load(f)

        targets = config.get("subcategory_targets", {})
        for subcat, target in targets.items():
            actual = dist['subcategories'].get(subcat, 0)
            deviation = abs(actual - target) / target if target > 0 else 0
            if deviation > 0.2:
                print(f"  ⚠️  {subcat}: {actual}/{target} ({deviation*100:.0f}% off)")
            else:
                print(f"  ✓  {subcat}: {actual}/{target}")

    # Summary
    print(f"\n{'='*60}")
    if all_errors:
        print(f"❌ FAILED: {len(all_errors)} total errors")
        return False
    else:
        print(f"✅ PASSED: All validations passed")
        return True


def main():
    if len(sys.argv) < 2:
        # Validate all JSONL files in dataset/
        dataset_dir = Path(__file__).parent / "dataset"
        if dataset_dir.exists():
            jsonl_files = list(dataset_dir.glob("*.jsonl"))
            if not jsonl_files:
                print("No JSONL files found in dataset/")
                sys.exit(1)

            all_passed = True
            for f in jsonl_files:
                config_name = f.stem.replace("-", "-")  # e.g., tool-use
                config_path = Path(__file__).parent / "configs" / f"{f.stem}.json"
                passed = validate_file(str(f), str(config_path) if config_path.exists() else None)
                if not passed:
                    all_passed = False

            sys.exit(0 if all_passed else 1)
        else:
            print("Usage: python validate.py <file.jsonl> [config.json]")
            sys.exit(1)
    else:
        filepath = sys.argv[1]
        config_path = sys.argv[2] if len(sys.argv) > 2 else None

        # Try to find config automatically
        if not config_path:
            config_path = Path(filepath).parent.parent / "configs" / f"{Path(filepath).stem}.json"
            if not config_path.exists():
                config_path = None

        passed = validate_file(filepath, str(config_path) if config_path else None)
        sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
