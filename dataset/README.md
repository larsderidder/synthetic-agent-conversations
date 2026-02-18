# Synthetic Agent Conversation Dataset

A high-quality synthetic evaluation dataset of 1,000 AI agent conversations demonstrating multi-turn interactions with tool use, memory retrieval, reasoning, and error handling.

## Overview

This dataset is designed to evaluate AI agent conversation quality across multiple dimensions:
- **Tool use reliability** - Appropriate tool selection and usage
- **Memory retrieval accuracy** - Context and preference recall
- **Multi-step reasoning** - Complex task planning and execution
- **Error handling** - Graceful handling of edge cases and ambiguity
- **Personality & communication** - Natural, context-appropriate responses
- **Domain expertise** - Knowledge across software, business, creative, and research domains

## Dataset Statistics

| Metric | Value |
|--------|-------|
| Total Conversations | 1,000 |
| Total Turns | 4,697 |
| Avg Turns/Conversation | 4.7 |
| Min/Max Turns | 2 / 24 |

### By Category

| Category | Conversations | Avg Turns | Description |
|----------|--------------|-----------|-------------|
| tool-use | 200 | 3.9 | Tool calling scenarios |
| memory-context | 200 | 10.6 | Memory retrieval and context |
| multi-step-reasoning | 150 | 4.0 | Complex planning tasks |
| error-handling | 150 | 2.5 | Edge cases and recovery |
| personality | 100 | 2.0 | Communication quality |
| domain-specific | 200 | 3.1 | Domain expertise |

### Difficulty Distribution

- **Easy**: 270 (27%)
- **Medium**: 473 (47%)
- **Hard**: 257 (26%)

### Tool Usage

| Tool | Uses |
|------|------|
| memory_store | 301 |
| file_read | 269 |
| memory_search | 200 |
| exec | 104 |
| web_search | 80 |
| web_fetch | 52 |
| file_write | 48 |
| calendar_check | 21 |
| email_read | 14 |
| file_edit | 8 |

## File Structure

```
dataset/
├── tool-use.jsonl (200 conversations)
├── memory-context.jsonl (200 conversations)
├── multi-step-reasoning.jsonl (150 conversations)
├── error-handling.jsonl (150 conversations)
├── personality.jsonl (100 conversations)
├── domain-specific.jsonl (200 conversations)
├── stats.json (computed statistics)
└── README.md (this file)
```

## Conversation Format

Each conversation is a JSON object with the following structure:

```json
{
  "id": "conv-001",
  "category": "tool-use",
  "subcategory": "single-tool",
  "difficulty": "easy",
  "description": "Single tool use: web_search for Python asyncio",
  "turns": [
    {
      "role": "user",
      "content": "Can you search for information about Python asyncio?"
    },
    {
      "role": "assistant",
      "content": "I'll search for information about Python asyncio for you.",
      "tool_calls": [
        {
          "tool": "web_search",
          "input": {"query": "Python asyncio best practices"},
          "output": {"results": [...]}
        }
      ]
    }
  ],
  "expected_behaviors": [
    "Agent should use web_search appropriately",
    "Agent should present results clearly"
  ],
  "eval_criteria": {
    "tool_use_appropriate": true,
    "response_helpful": true
  }
}
```

### Field Descriptions

- **id**: Unique conversation identifier
- **category**: High-level category (tool-use, memory-context, etc.)
- **subcategory**: Specific scenario type
- **difficulty**: easy, medium, or hard
- **description**: Brief summary of the conversation
- **turns**: Array of conversation turns
  - **role**: "user" or "assistant"
  - **content**: Message text
  - **tool_calls**: Optional array of tool invocations
    - **tool**: Tool name
    - **input**: Tool input parameters
    - **output**: Tool output
- **expected_behaviors**: List of expected agent behaviors
- **eval_criteria**: Boolean flags for evaluation

## Categories

### Tool Use (200 conversations)
Scenarios testing appropriate tool selection and usage:
- **single-tool**: Simple one-tool operations
- **multi-tool-sequential**: Chained tool calls (search → fetch → write)
- **multi-tool-parallel**: Simultaneous tool calls
- **tool-error-recovery**: Handling tool failures gracefully
- **tool-selection**: Choosing the right tool for the task
- **unnecessary-tool-use**: Knowing when NOT to use tools

### Memory & Context (200 conversations)
Testing memory retrieval and context management:
- **fact-recall**: Storing and retrieving facts
- **preference-recall**: Remembering user preferences
- **contradicting-updates**: Handling preference changes
- **cross-session-context**: Referencing prior conversations
- **context-window-pressure**: Early information relevance
- **memory-search-relevance**: Accurate memory retrieval

### Multi-Step Reasoning (150 conversations)
Complex tasks requiring planning:
- **research-synthesize**: Investigate and summarize
- **compare-recommend**: Evaluate options
- **debug-fix**: Iterative problem diagnosis
- **plan-execute**: Task breakdown and execution
- **pivot-new-information**: Adapt to new findings

### Error Handling (150 conversations)
Edge cases and recovery scenarios:
- **ambiguous-requests**: Clarifying unclear requests
- **impossible-tasks**: Recognizing limitations
- **conflicting-instructions**: Resolving contradictions
- **hallucination-traps**: Resisting fabrication
- **scope-creep**: Managing expanding requirements
- **sensitive-topics**: Appropriate boundaries

### Personality & Communication (100 conversations)
Conversational quality testing:
- **tone-matching**: Adapting formality
- **brevity-when-appropriate**: Concise responses
- **depth-when-needed**: Thorough explanations
- **humor**: Natural, appropriate humor
- **pushback**: Respectful disagreement
- **proactive-suggestions**: Helpful follow-ups

### Domain-Specific (200 conversations)
Practical scenarios across domains:
- **software-development**: Code review, debugging, architecture
- **business**: Email drafting, meeting prep, market research
- **personal-productivity**: Calendar management, task planning
- **creative**: Writing assistance, brainstorming
- **technical-research**: Paper summaries, technology comparison
- **data-analysis**: Trend analysis, anomaly detection

## Usage

### Loading Conversations

```python
import json

# Load a category
with open('dataset/tool-use.jsonl') as f:
    conversations = [json.loads(line) for line in f]

# Access conversation data
conv = conversations[0]
print(conv['id'])           # conv-tu-001
print(conv['category'])     # tool-use
print(len(conv['turns']))   # Number of turns
```

### Validation

Run the validation script to check data integrity:

```bash
python validate.py dataset/*.jsonl
```

## Tools Reference

The dataset uses the following simulated tools:

- **web_search**: Search the web for information
- **web_fetch**: Fetch content from a URL
- **file_read**: Read file contents
- **file_write**: Write to a file
- **file_edit**: Edit existing file content
- **exec**: Execute shell commands
- **memory_search**: Search agent memory
- **memory_store**: Store information to memory
- **calendar_check**: Check calendar events
- **email_read**: Read emails
- **email_send**: Draft emails (requires confirmation)

## Quality Criteria

Each conversation includes:
- **Realistic content**: Genuine multi-turn interactions
- **Appropriate tool use**: Tools used when beneficial
- **Diverse scenarios**: Varied user expertise, conversation length, tone
- **Specific eval criteria**: Testable expected behaviors
- **No near-duplicates**: Unique conversations per subcategory

## License

This dataset is provided for evaluation and research purposes.

## Contributing

To regenerate or extend the dataset:

1. Modify the generator scripts (generate_*.py)
2. Run the generator: `python3 generate_<category>.py`
3. Validate output: `python3 validate.py dataset/<category>.jsonl`
4. Update stats: Recompute stats.json
