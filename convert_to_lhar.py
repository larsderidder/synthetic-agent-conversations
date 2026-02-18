#!/usr/bin/env python3
"""Convert conversation JSONL files to LHAR format for Context Lens."""

import json
import os
from datetime import datetime, timedelta
from typing import Any

CHARS_PER_TOKEN = 4
DEFAULT_MODEL = "gpt-4o"
DEFAULT_TOOL = "synthetic-eval"
TOKENS_PER_SECOND_MIN = 80
TOKENS_PER_SECOND_MAX = 120

# Tool definitions
TOOL_DEFINITIONS = {
    "web_search": {"name": "web_search", "description": "Search the web for information"},
    "web_fetch": {"name": "web_fetch", "description": "Fetch URL content"},
    "file_read": {"name": "file_read", "description": "Read a file"},
    "file_write": {"name": "file_write", "description": "Write a file"},
    "file_edit": {"name": "file_edit", "description": "Edit a file"},
    "exec": {"name": "exec", "description": "Execute shell command"},
    "memory_search": {"name": "memory_search", "description": "Search agent memory"},
    "memory_store": {"name": "memory_store", "description": "Store to agent memory"},
    "calendar_check": {"name": "calendar_check", "description": "Check calendar"},
    "email_read": {"name": "email_read", "description": "Read emails"},
    "email_send": {"name": "email_send", "description": "Send email"},
}


def estimate_tokens(text: str) -> int:
    """Estimate token count from text."""
    if not text:
        return 0
    return max(1, len(text) // CHARS_PER_TOKEN)


def generate_timings(output_tokens: int) -> dict:
    """Generate realistic timing data."""
    tokens_per_second = TOKENS_PER_SECOND_MIN + (TOKENS_PER_SECOND_MAX - TOKENS_PER_SECOND_MIN) * 0.5
    receive_ms = int((output_tokens / tokens_per_second) * 1000)
    send_ms = int(50 + 100 * 0.5)
    wait_ms = int(100 + 500 * 0.5)
    
    return {
        "send_ms": send_ms,
        "wait_ms": wait_ms,
        "receive_ms": receive_ms,
        "total_ms": send_ms + wait_ms + receive_ms,
        "tokens_per_second": round(tokens_per_second, 1)
    }


def convert_tool_calls(tool_calls: list) -> list:
    """Convert tool calls to LHAR format."""
    return [
        {
            "name": tc["tool"],
            "call_id": f"call_{idx}_{tc['tool']}",
            "arguments": tc["input"]
        }
        for idx, tc in enumerate(tool_calls)
    ]


def calculate_composition(
    system_prompt: str,
    tool_definitions: list,
    user_messages: list,
    assistant_messages: list,
    tool_calls: list,
    tool_results: list
) -> list:
    """Calculate token composition breakdown."""
    composition = []
    
    # System prompt
    system_tokens = estimate_tokens(system_prompt)
    if system_tokens > 0:
        composition.append({"category": "system_prompt", "tokens": system_tokens, "pct": 0, "count": 1})
    
    # Tool definitions
    tools_json = json.dumps(tool_definitions)
    tool_def_tokens = estimate_tokens(tools_json)
    if tool_def_tokens > 0:
        composition.append({"category": "tool_definitions", "tokens": tool_def_tokens, "pct": 0, "count": 1})
    
    # User text
    user_text = " ".join(user_messages)
    user_tokens = estimate_tokens(user_text)
    if user_tokens > 0:
        composition.append({"category": "user_text", "tokens": user_tokens, "pct": 0, "count": len(user_messages)})
    
    # Assistant text
    assistant_text = " ".join(assistant_messages)
    assistant_tokens = estimate_tokens(assistant_text)
    if assistant_tokens > 0:
        composition.append({"category": "assistant_text", "tokens": assistant_tokens, "pct": 0, "count": len(assistant_messages)})
    
    # Tool calls
    if tool_calls:
        tool_calls_json = json.dumps([{"name": tc["name"], "arguments": tc["arguments"]} for tc in tool_calls])
        tool_calls_tokens = estimate_tokens(tool_calls_json)
        composition.append({"category": "tool_calls", "tokens": tool_calls_tokens, "pct": 0, "count": len(tool_calls)})
    
    # Tool results
    if tool_results:
        results_json = json.dumps([r["output"] for r in tool_results])
        results_tokens = estimate_tokens(results_json)
        composition.append({"category": "tool_results", "tokens": results_tokens, "pct": 0, "count": len(tool_results)})
    
    # Calculate percentages
    total_tokens = sum(c["tokens"] for c in composition)
    if total_tokens > 0:
        for entry in composition:
            entry["pct"] = round((entry["tokens"] / total_tokens) * 100, 1)
    
    return composition


def generate_system_prompt(category: str, subcategory: str) -> str:
    """Generate system prompt."""
    return f"""You are a helpful AI assistant that can use tools to help users with various tasks.
You have access to web search, file operations, memory management, calendar, and email tools.
Category: {category} - {subcategory}"""


def convert_conversation(conversation: dict, model: str = DEFAULT_MODEL) -> tuple:
    """Convert a conversation to LHAR records."""
    trace_id = conversation["id"]
    started_at = datetime.now().isoformat()
    
    # Session line
    session = {
        "type": "session",
        "trace_id": trace_id,
        "started_at": started_at,
        "tool": DEFAULT_TOOL,
        "model": model
    }
    
    entries = []
    
    # Get unique tools used
    tools_used = set()
    for turn in conversation["turns"]:
        if "tool_calls" in turn:
            for tc in turn["tool_calls"]:
                tools_used.add(tc["tool"])
    
    # Tool definitions
    tool_definitions = [TOOL_DEFINITIONS.get(t, {"name": t, "description": ""}) for t in tools_used]
    
    # Process turns
    all_user_messages = []
    all_assistant_messages = []
    cumulative_tokens = 0
    sequence = 0
    
    for turn in conversation["turns"]:
        if turn["role"] == "user":
            all_user_messages.append(turn["content"])
        elif turn["role"] == "assistant":
            all_assistant_messages.append(turn["content"])
            
            system_prompt = generate_system_prompt(conversation["category"], conversation["subcategory"])
            
            # Build messages array
            messages = [{"role": "system", "content": system_prompt}]
            for i, content in enumerate(all_user_messages):
                messages.append({"role": "user", "content": content})
                if i < len(all_assistant_messages) - 1:
                    messages.append({"role": "assistant", "content": all_assistant_messages[i]})
            
            # Calculate tokens
            input_text = " ".join([m["content"] for m in messages])
            input_tokens = estimate_tokens(input_text)
            output_tokens = estimate_tokens(turn["content"])
            
            # Tool calls
            tool_calls = []
            tool_results = []
            if "tool_calls" in turn and turn["tool_calls"]:
                tool_calls = convert_tool_calls(turn["tool_calls"])
                tool_results = [{"tool": tc["tool"], "output": tc["output"]} for tc in turn["tool_calls"]]
            
            # Composition
            composition = calculate_composition(
                system_prompt, tool_definitions,
                all_user_messages[:len(all_assistant_messages)],
                all_assistant_messages,
                tool_calls, tool_results
            )
            
            # Timings
            timings = generate_timings(output_tokens)
            
            # Create record
            record = {
                "type": "record",
                "trace_id": trace_id,
                "span_id": f"span_{sequence}_{trace_id}",
                "sequence": sequence,
                "started_at": started_at,
                "model": model,
                "input": {
                    "model": model,
                    "messages": messages,
                    "tools": tool_definitions if tool_definitions else None
                },
                "output": {
                    "choices": [{
                        "message": {
                            "role": "assistant",
                            "content": turn["content"],
                            "tool_calls": [{"id": tc["call_id"], "type": "function", "function": {"name": tc["name"], "arguments": json.dumps(tc["arguments"])}} for tc in tool_calls] if tool_calls else None
                        }
                    }]
                },
                "metrics": {
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": input_tokens + output_tokens,
                    "cumulative_tokens": cumulative_tokens + input_tokens + output_tokens
                },
                "timing": timings,
                "composition": composition
            }
            
            # Clean up null tool_calls
            if record["output"]["choices"][0]["message"].get("tool_calls") is None:
                del record["output"]["choices"][0]["message"]["tool_calls"]
            if record["input"].get("tools") is None:
                del record["input"]["tools"]
            
            entries.append(record)
            cumulative_tokens += input_tokens + output_tokens
            sequence += 1
    
    return session, entries


def convert_file(input_path: str, output_path: str) -> dict:
    """Convert a conversation file to LHAR."""
    sessions = []
    all_entries = []
    conversation_count = 0
    
    with open(input_path) as f:
        for line in f:
            conversation = json.loads(line)
            session, entries = convert_conversation(conversation)
            sessions.append(session)
            all_entries.extend(entries)
            conversation_count += 1
    
    # Write LHAR file (interleave sessions and entries)
    with open(output_path, 'w') as f:
        for session in sessions:
            f.write(json.dumps(session) + '\n')
        for entry in all_entries:
            f.write(json.dumps(entry) + '\n')
    
    return {
        "conversations": conversation_count,
        "records": len(all_entries)
    }


def main():
    """Convert all conversation files to LHAR."""
    files = [
        ("dataset/tool-use.jsonl", "dataset/lhar/tool-use.lhar.jsonl"),
        ("dataset/memory-context.jsonl", "dataset/lhar/memory-context.lhar.jsonl"),
        ("dataset/multi-step-reasoning.jsonl", "dataset/lhar/multi-step-reasoning.lhar.jsonl"),
        ("dataset/error-handling.jsonl", "dataset/lhar/error-handling.lhar.jsonl"),
        ("dataset/personality.jsonl", "dataset/lhar/personality.lhar.jsonl"),
        ("dataset/domain-specific.jsonl", "dataset/lhar/domain-specific.lhar.jsonl"),
    ]
    
    # Ensure lhar directory exists
    os.makedirs("dataset/lhar", exist_ok=True)
    
    stats = {}
    for input_path, output_path in files:
        if os.path.exists(input_path):
            print(f"Converting {input_path}...")
            result = convert_file(input_path, output_path)
            stats[output_path] = result
            print(f"  -> {result['conversations']} conversations, {result['records']} records")
        else:
            print(f"Warning: {input_path} not found")
    
    print("\nLHAR conversion complete!")
    total_conv = sum(s["conversations"] for s in stats.values())
    total_records = sum(s["records"] for s in stats.values())
    print(f"Total: {total_conv} conversations, {total_records} LHAR records")


if __name__ == "__main__":
    main()
