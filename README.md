# Synthetic Agent Conversations

A dataset of 1,000 high-quality synthetic AI agent conversations for evaluating multi-turn interaction quality.

## What's in the box

- **1,000 conversations** across 6 categories (tool use, memory, reasoning, error handling, personality, domain expertise)
- **4,697 total turns** with realistic tool calls and responses
- **JSONL format** with eval criteria and expected behaviors
- **Quality-gated** - every conversation passed LLM judge evaluation

See [`dataset/README.md`](dataset/README.md) for full documentation.

## Quick start

```python
import json

# Load a category
with open('dataset/tool-use.jsonl') as f:
    conversations = [json.loads(line) for line in f]

# Access conversation data
conv = conversations[0]
print(f"{conv['id']}: {conv['description']}")
print(f"Turns: {len(conv['turns'])}")
```

## Generation

The dataset was generated using MiniMax 2.5 and Kimi K2.5 with diversity enforcement and quality validation:

- `generate_tool_use.py` - Tool calling scenarios
- `generate_memory_context.py` - Memory and context retrieval
- `generate_domain_specific.py` - Domain-specific tasks
- `validate.py` - Schema and quality validation

Each conversation was scored by an LLM judge on realism, tool use quality, behavioral alignment, diversity, and educational value. Failed conversations were regenerated.

## LHAR export

Convert to LHAR format (for Context Lens visualization):

```bash
# Python implementation
python convert_to_lhar.py dataset/tool-use.jsonl

# TypeScript implementation
npx tsx convert-to-lhar.ts dataset/tool-use.jsonl
```

Output goes to `dataset/lhar/`.

## Validation

```bash
python validate.py dataset/*.jsonl
```

## License

MIT
