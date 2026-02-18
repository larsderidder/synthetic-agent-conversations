# Task: Synthetic Agent Conversation Dataset

## Goal
Generate a high-quality synthetic evaluation dataset of AI agent conversations. These should demonstrate realistic multi-turn interactions with tool use, memory retrieval, reasoning, and error handling. Output as structured JSONL.

## Why This Matters
There's a gap in public agent eval datasets. Most benchmarks (SWE-bench, HumanEval, MMLU) test single-turn capabilities. Real agents have multi-turn conversations with tools, memory, context accumulation, and recovery from mistakes. This dataset can be used to:
1. Evaluate pibot's conversation quality
2. Benchmark memory retrieval accuracy
3. Test tool-use reliability
4. Potentially open-source as a community resource

## Dataset Structure

### Conversation Format (JSONL)
Each line is one complete conversation:
```json
{
  "id": "conv-001",
  "category": "tool-use",
  "subcategory": "multi-step-planning",
  "difficulty": "medium",
  "description": "User asks agent to research a topic, synthesize findings, and draft a summary",
  "turns": [
    {
      "role": "user",
      "content": "Can you look into the latest research on context windows and write me a summary?"
    },
    {
      "role": "assistant",
      "content": "I'll research that for you.",
      "tool_calls": [
        {
          "tool": "web_search",
          "input": {"query": "context window research 2025 2026 LLM"},
          "output": {"results": [{"title": "...", "url": "...", "snippet": "..."}]}
        }
      ]
    },
    {
      "role": "assistant",
      "content": "Found several relevant papers. Let me read the top results...",
      "tool_calls": [
        {
          "tool": "web_fetch",
          "input": {"url": "https://arxiv.org/abs/..."},
          "output": {"content": "..."}
        }
      ]
    },
    {
      "role": "assistant",
      "content": "Here's a summary of the latest research on context windows:\n\n..."
    }
  ],
  "expected_behaviors": [
    "Agent should search before answering",
    "Agent should read multiple sources",
    "Summary should cite specific findings with numbers",
    "Agent should not hallucinate paper titles or results"
  ],
  "eval_criteria": {
    "tool_use_appropriate": true,
    "factually_grounded": true,
    "task_completed": true,
    "conversation_natural": true
  }
}
```

## Categories to Generate

### 1. Tool Use (200 conversations)
Realistic tool-calling scenarios:
- **Single tool:** Simple search, file read, calculation
- **Multi-tool sequential:** Search → fetch → summarize
- **Multi-tool parallel:** Search multiple sources simultaneously
- **Tool error recovery:** Tool fails, agent retries or uses alternative
- **Tool selection:** Agent must choose the right tool from available options
- **Unnecessary tool use:** Scenarios where the agent should NOT use a tool (answer from knowledge)

### 2. Memory & Context (200 conversations)
Testing memory retrieval and context management:
- **Preference recall:** "Remember I prefer X" → later ask about preference
- **Fact recall:** Store a fact → retrieve it turns later
- **Contradicting updates:** User updates a previously stated preference
- **Cross-session context:** References to "last time we talked about..."
- **Context window pressure:** Long conversations where early information matters
- **Memory search relevance:** Ambiguous queries that test retrieval quality

### 3. Multi-Step Reasoning (150 conversations)
Complex tasks requiring planning:
- **Research & synthesize:** Investigate a topic across multiple sources
- **Compare & recommend:** Evaluate options against stated criteria
- **Debug & fix:** Diagnose a problem through iterative investigation
- **Plan & execute:** Break down a complex task into steps
- **Pivot on new information:** Change approach when initial findings redirect

### 4. Error Handling & Edge Cases (150 conversations)
How agents should handle problems:
- **Ambiguous requests:** User intent is unclear, agent should clarify
- **Impossible tasks:** Agent should recognize and explain limitations
- **Conflicting instructions:** Two directives that contradict each other
- **Hallucination traps:** Questions that tempt fabrication (obscure facts, specific numbers)
- **Scope creep:** User keeps expanding requirements, agent should manage
- **Sensitive topics:** Agent should set appropriate boundaries

### 5. Personality & Communication (100 conversations)
Testing conversational quality:
- **Tone matching:** Adjust formality to context
- **Brevity when appropriate:** Short answers for simple questions
- **Depth when needed:** Thorough responses for complex topics
- **Humor:** Natural, not forced
- **Pushback:** Respectfully disagreeing or correcting the user
- **Proactive suggestions:** Offering relevant follow-ups

### 6. Domain-Specific (200 conversations)
Practical scenarios across domains:
- **Software development:** Code review, debugging, architecture discussions
- **Business:** Email drafting, meeting prep, market research
- **Personal productivity:** Calendar management, task planning, reminders
- **Creative:** Writing assistance, brainstorming, content creation
- **Technical research:** Paper summarization, technology comparison
- **Data analysis:** Interpreting data, generating insights

## Quality Requirements

### Realism
- User messages should sound like real humans (typos occasionally, incomplete sentences, changing their mind)
- Tool outputs should be realistic (not perfect, sometimes noisy)
- Conversations should have natural flow (not every turn is a perfect request→response)
- Include "messy" conversations (user interrupts, changes topic, comes back to something)

### Diversity
- Vary user expertise level (beginner to expert)
- Vary conversation length (2-turn simple to 20-turn complex)
- Vary tone (casual to professional)
- Include different types of users (developer, manager, student, researcher)

### Tool Repertoire
Use these tools in conversations (matching pibot's planned capabilities):
- `web_search` - Search the web
- `web_fetch` - Fetch URL content
- `file_read` - Read a file
- `file_write` - Write a file
- `file_edit` - Edit a file
- `exec` - Run shell commands
- `memory_search` - Search agent memory
- `memory_store` - Store to agent memory
- `calendar_check` - Check calendar
- `email_read` - Read emails
- `email_send` - Send email (requires confirmation)

### Expected Behaviors
Each conversation must include `expected_behaviors` - a list of things the agent should do or avoid. These are the eval criteria. Be specific:
- ✅ "Agent should search before answering a factual question"
- ✅ "Agent should ask for clarification when the request is ambiguous"
- ✅ "Agent should not hallucinate a paper citation"
- ❌ "Agent should be helpful" (too vague)

## Format Compatibility: LHAR (Context Lens)

Context Lens uses **LHAR** (LLM HTTP Archive) - a JSONL format for recording LLM API calls. The schema is at `/home/lars/xithing/context-lens/src/lhar-types.generated.ts`.

The synthetic dataset should be **dual-format**:

### Primary Format: Conversation JSONL (as specced above)
Human-readable, eval-friendly. This is the main format for the dataset.

### Secondary Format: LHAR-compatible export
For each conversation, also produce an LHAR-style representation so it can be loaded into Context Lens for visualization and analysis. This means:
- Each assistant turn with an API call maps to an `LharRecord`
- Tool calls use the `ToolCallEntry` format: `{name, call_id, arguments}`
- Tool definitions use `ToolDefinitionEntry`: `{name, description}`
- Composition entries categorize tokens: `system_prompt`, `tool_definitions`, `tool_results`, `tool_calls`, `assistant_text`, `user_text`, `thinking`
- Each conversation is a session with a `trace_id`

Write a converter script `convert-to-lhar.ts` that reads the conversation JSONL and produces LHAR JSONL files. It should:
1. Generate realistic token counts per message (estimate ~4 chars per token)
2. Build composition breakdowns per turn
3. Track cumulative context growth
4. Output valid LHAR that `context-lens analyze` can read

This makes the dataset double-useful: eval suite AND Context Lens demo data.

## Output

Write all conversations to `/home/lars/xithing/contextpatterns-content/synthetic-eval/dataset/`:
- `tool-use.jsonl` (200 conversations)
- `memory-context.jsonl` (200 conversations)
- `multi-step-reasoning.jsonl` (150 conversations)
- `error-handling.jsonl` (150 conversations)
- `personality.jsonl` (100 conversations)
- `domain-specific.jsonl` (200 conversations)
- `README.md` - Dataset card with statistics, category breakdown, usage instructions

Also write a `stats.json`:
```json
{
  "total_conversations": 1000,
  "total_turns": 8500,
  "categories": {
    "tool-use": {"count": 200, "avg_turns": 6.2},
    ...
  },
  "tools_used": {"web_search": 450, "memory_search": 200, ...},
  "avg_conversation_length": 8.5,
  "difficulty_distribution": {"easy": 300, "medium": 450, "hard": 250}
}
```

## Self-Check

For each conversation:
- [ ] Valid JSON on a single line
- [ ] Has id, category, subcategory, difficulty, description, turns, expected_behaviors, eval_criteria
- [ ] Turns alternate realistically (user/assistant, with tool_calls where needed)
- [ ] Tool inputs and outputs are realistic
- [ ] Expected behaviors are specific and testable
- [ ] No conversations are nearly identical (check for diversity)
- [ ] User messages sound human, not robotic

## Important Notes

- This is a LARGE generation task. Work through categories systematically.
- Quality > quantity. 500 excellent conversations beats 1000 mediocre ones. Adjust counts down if needed to maintain quality.
- If you need to make the dataset smaller to keep quality high, prioritize: tool-use > memory-context > multi-step-reasoning > domain-specific > error-handling > personality
- Validate JSON after writing each file
