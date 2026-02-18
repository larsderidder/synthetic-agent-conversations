/**
 * LHAR Converter
 * Converts conversation JSONL to LHAR JSONL format for Context Lens
 */

import * as fs from "fs";
import * as path from "path";
import type {
  LharSessionLine,
  LharRecord,
  ToolCallEntry,
  ToolDefinitionEntry,
  CompositionEntry,
} from "./schemas/lhar-types";

// Re-export types for external use
export type {
  LharSessionLine,
  LharRecord,
  ToolCallEntry,
  ToolDefinitionEntry,
  CompositionEntry,
};

const LHAR_VERSION = "1.0.0";
const DEFAULT_MODEL = "gpt-4o";
const DEFAULT_TOOL = "synthetic-eval";
const CHARS_PER_TOKEN = 4;
const DEFAULT_WINDOW_SIZE = 200000;
const TOKENS_PER_SECOND_MIN = 80;
const TOKENS_PER_SECOND_MAX = 120;

/**
 * Generate a unique ID
 */
function generateId(): string {
  return `lhar_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

/**
 * Generate a span ID
 */
function generateSpanId(): string {
  return Math.random().toString(16).substring(2, 18);
}

/**
 * Estimate token count from text
 */
function estimateTokens(text: string | undefined): number {
  if (!text) return 0;
  return Math.ceil(text.length / CHARS_PER_TOKEN);
}

/**
 * Generate random timing within reasonable bounds
 */
function generateTimings(outputTokens: number): {
  send_ms: number;
  wait_ms: number;
  receive_ms: number;
  total_ms: number;
  tokens_per_second: number;
} {
  const tokensPerSecond = TOKENS_PER_SECOND_MIN + Math.random() * (TOKENS_PER_SECOND_MAX - TOKENS_PER_SECOND_MIN);
  const receiveMs = Math.round((outputTokens / tokensPerSecond) * 1000);
  const sendMs = 50 + Math.random() * 100;
  const waitMs = 100 + Math.random() * 500;

  return {
    send_ms: Math.round(sendMs),
    wait_ms: Math.round(waitMs),
    receive_ms: receiveMs,
    total_ms: sendMs + waitMs + receiveMs,
    tokens_per_second: Math.round(tokensPerSecond * 10) / 10,
  };
}

/**
 * Convert tool name to ToolDefinitionEntry
 */
function getToolDefinition(toolName: string): ToolDefinitionEntry {
  const toolDefs: Record<string, { name: string; description: string }> = {
    web_search: { name: "web_search", description: "Search the web for information" },
    web_fetch: { name: "web_fetch", description: "Fetch URL content" },
    file_read: { name: "file_read", description: "Read a file" },
    file_write: { name: "file_write", description: "Write a file" },
    file_edit: { name: "file_edit", description: "Edit a file" },
    exec: { name: "exec", description: "Execute shell command" },
    memory_search: { name: "memory_search", description: "Search agent memory" },
    memory_store: { name: "memory_store", description: "Store to agent memory" },
    calendar_check: { name: "calendar_check", description: "Check calendar" },
    email_read: { name: "email_read", description: "Read emails" },
    email_send: { name: "email_send", description: "Send email" },
  };

  return toolDefs[toolName] || { name: toolName, description: "" };
}

/**
 * Convert a conversation turn's tool calls to LHAR format
 */
function convertToolCalls(toolCalls: Array<{ tool: string; input: Record<string, unknown>; output: Record<string, unknown> }>): ToolCallEntry[] {
  return toolCalls.map((tc, idx) => ({
    name: tc.tool,
    call_id: `call_${idx}_${tc.tool}`,
    arguments: tc.input,
  }));
}

/**
 * Calculate composition breakdown for a turn
 */
function calculateComposition(
  systemPrompt: string,
  toolDefinitions: ToolDefinitionEntry[],
  userMessages: string[],
  assistantMessages: string[],
  toolCalls: ToolCallEntry[],
  toolResults: Array<{ tool: string; output: Record<string, unknown> }>
): CompositionEntry[] {
  const composition: CompositionEntry[] = [];

  // System prompt
  const systemTokens = estimateTokens(systemPrompt);
  if (systemTokens > 0) {
    composition.push({ category: "system_prompt", tokens: systemTokens, pct: 0, count: 1 });
  }

  // Tool definitions
  const toolsJson = JSON.stringify(toolDefinitions);
  const toolDefTokens = estimateTokens(toolsJson);
  if (toolDefTokens > 0) {
    composition.push({ category: "tool_definitions", tokens: toolDefTokens, pct: 0, count: 1 });
  }

  // User text
  const userText = userMessages.join(" ");
  const userTokens = estimateTokens(userText);
  if (userTokens > 0) {
    composition.push({ category: "user_text", tokens: userTokens, pct: 0, count: userMessages.length });
  }

  // Assistant text
  const assistantText = assistantMessages.join(" ");
  const assistantTokens = estimateTokens(assistantText);
  if (assistantTokens > 0) {
    composition.push({ category: "assistant_text", tokens: assistantTokens, pct: 0, count: assistantMessages.length });
  }

  // Tool calls (the JSON representation)
  if (toolCalls.length > 0) {
    const toolCallsJson = JSON.stringify(toolCalls.map(tc => ({ name: tc.name, arguments: tc.arguments })));
    const toolCallsTokens = estimateTokens(toolCallsJson);
    composition.push({ category: "tool_calls", tokens: toolCallsTokens, pct: 0, count: toolCalls.length });
  }

  // Tool results
  if (toolResults.length > 0) {
    const resultsJson = JSON.stringify(toolResults.map(r => r.output));
    const resultsTokens = estimateTokens(resultsJson);
    composition.push({ category: "tool_results", tokens: resultsTokens, pct: 0, count: toolResults.length });
  }

  // Calculate percentages
  const totalTokens = composition.reduce((sum, c) => sum + c.tokens, 0);
  if (totalTokens > 0) {
    for (const entry of composition) {
      entry.pct = Math.round((entry.tokens / totalTokens) * 1000) / 10;
    }
  }

  return composition;
}

/**
 * Generate system prompt for the assistant
 */
function generateSystemPrompt(category: string, subcategory: string): string {
  return `You are a helpful AI assistant that can use tools to help users with various tasks. 
You have access to web search, file operations, memory management, calendar, and email tools.
Category: ${category} - ${subcategory}`;
}

/**
 * Convert a single conversation to LHAR records
 */
function convertConversation(
  conversation: {
    id: string;
    category: string;
    subcategory: string;
    description: string;
    turns: Array<{
      role: string;
      content: string;
      tool_calls?: Array<{ tool: string; input: Record<string, unknown>; output: Record<string, unknown> }>;
    }>;
  },
  model: string = DEFAULT_MODEL
): { session: LharSessionLine; entries: LharRecord[] } {
  const traceId = conversation.id;
  const startedAt = new Date().toISOString();

  // Create session line
  const session: LharSessionLine = {
    type: "session",
    trace_id: traceId,
    started_at: startedAt,
    tool: DEFAULT_TOOL,
    model,
  };

  const entries: LharRecord[] = [];
  let cumulativeTokens = 0;

  // Get unique tools used in this conversation
  const toolsUsed = new Set<string>();
  for (const turn of conversation.turns) {
    if (turn.tool_calls) {
      for (const tc of turn.tool_calls) {
        toolsUsed.add(tc.tool);
      }
    }
  }

  // Build tool definitions for this conversation
  const toolDefinitions = Array.from(toolsUsed).map(getToolDefinition);

  // Process turns - each assistant turn is an API call
  let sequence = 0;
  const allUserMessages: string[] = [];
  const allAssistantMessages: string[] = [];

  for (let turnIndex = 0; turnIndex < conversation.turns.length; turnIndex++) {
    const turn = conversation.turns[turnIndex];

    if (turn.role === "user") {
      allUserMessages.push(turn.content);
    } else if (turn.role === "assistant") {
      allAssistantMessages.push(turn.content);

      // Calculate context for this turn
      const systemPrompt = generateSystemPrompt(conversation.category, conversation.subcategory);
      const userTextUpToNow = allUserMessages.join("\n");
      const assistantTextUpToNow = allAssistantMessages.join("\n");

      // Input tokens
      const inputTokens =
        estimateTokens(systemPrompt) +
        estimateTokens(JSON.stringify(toolDefinitions)) +
        estimateTokens(userTextUpToNow);

      // Output tokens (this response)
      const outputTokens = estimateTokens(turn.content);

      // Tool calls and results in this turn
      const toolCalls = turn.tool_calls ? convertToolCalls(turn.tool_calls) : [];
      const toolResults = turn.tool_calls
        ? turn.tool_calls.map(tc => ({ tool: tc.tool, output: tc.output }))
        : [];

      // Calculate composition
      const composition = calculateComposition(
        systemPrompt,
        toolDefinitions,
        allUserMessages,
        allAssistantMessages.slice(0, -1), // Exclude current message
        toolCalls,
        toolResults
      );

      // Calculate cumulative and this turn's tokens
      const tokensAddedThisTurn = inputTokens + outputTokens + toolCalls.length * 50; // Rough estimate
      cumulativeTokens += tokensAddedThisTurn;

      // Utilization
      const utilization = Math.round((cumulativeTokens / DEFAULT_WINDOW_SIZE) * 1000) / 10;

      // Timing
      const timings = generateTimings(outputTokens);

      // Create the entry
      const entry: LharRecord = {
        type: "entry",
        id: generateId(),
        trace_id: traceId,
        span_id: generateSpanId(),
        parent_span_id: null,
        timestamp: new Date().toISOString(),
        sequence: sequence++,
        source: {
          tool: DEFAULT_TOOL,
          tool_version: LHAR_VERSION,
          agent_role: "assistant",
          collector: "synthetic-eval",
          collector_version: "1.0.0",
        },
        gen_ai: {
          system: systemPrompt,
          request: {
            model,
            max_tokens: null,
            temperature: 0.7,
            top_p: 1.0,
            stop_sequences: [],
          },
          response: {
            model,
            finish_reasons: ["stop"],
          },
          usage: {
            input_tokens: inputTokens,
            output_tokens: outputTokens,
            total_tokens: inputTokens + outputTokens,
          },
        },
        usage_ext: {
          cache_read_tokens: 0,
          cache_write_tokens: 0,
          cost_usd: null,
        },
        http: {
          method: "POST",
          url: "https://api.openai.com/v1/chat/completions",
          status_code: 200,
          api_format: "openai",
          stream: false,
          request_headers: {},
          response_headers: {},
        },
        timings,
        transfer: {
          request_bytes: Math.round(inputTokens * CHARS_PER_TOKEN * 1.5),
          response_bytes: Math.round(outputTokens * CHARS_PER_TOKEN * 1.5),
          compressed: false,
        },
        context_lens: {
          window_size: DEFAULT_WINDOW_SIZE,
          utilization,
          system_tokens: estimateTokens(systemPrompt),
          tools_tokens: estimateTokens(JSON.stringify(toolDefinitions)),
          messages_tokens: inputTokens - estimateTokens(systemPrompt) - estimateTokens(JSON.stringify(toolDefinitions)),
          composition,
          growth: {
            tokens_added_this_turn: tokensAddedThisTurn,
            cumulative_tokens: cumulativeTokens,
            compaction_detected: false,
          },
          tool_definitions: toolDefinitions.length > 0 ? toolDefinitions : undefined,
          tool_calls: toolCalls.length > 0 ? toolCalls : undefined,
          security: {
            alerts: [],
            summary: { high: 0, medium: 0, info: 0 },
          },
        },
        raw: {
          request_body: {
            model,
            messages: [
              { role: "system", content: systemPrompt },
              ...allUserMessages.map((m, i) => ({ role: "user", content: m })),
              ...allAssistantMessages.slice(0, -1).map((m, i) => ({ role: "assistant", content: m })),
            ],
            tools: toolDefinitions.length > 0 ? toolDefinitions : undefined,
          },
          response_body: {
            id: `chatcmpl-${generateId()}`,
            object: "chat.completion",
            created: Date.now(),
            model,
            choices: [
              {
                index: 0,
                message: {
                  role: "assistant",
                  content: turn.content,
                  tool_calls: toolCalls.map(tc => ({
                    id: tc.call_id,
                    type: "function",
                    function: { name: tc.name, arguments: JSON.stringify(tc.arguments) },
                  })),
                },
                finish_reason: toolCalls.length > 0 ? "tool_calls" : "stop",
              },
            ],
            usage: {
              prompt_tokens: inputTokens,
              completion_tokens: outputTokens,
              total_tokens: inputTokens + outputTokens,
            },
          },
        },
      };

      entries.push(entry);
    }
  }

  return { session, entries };
}

/**
 * Convert all conversations in a JSONL file to LHAR format
 */
export function convertFile(
  inputPath: string,
  outputPath: string,
  model: string = DEFAULT_MODEL
): { sessions: LharSessionLine[]; entries: LharRecord[]; conversations: number } {
  const content = fs.readFileSync(inputPath, "utf-8");
  const lines = content.split("\n").filter((line) => line.trim());

  const allSessions: LharSessionLine[] = [];
  const allEntries: LharRecord[] = [];

  for (const line of lines) {
    try {
      const conversation = JSON.parse(line);
      const { session, entries } = convertConversation(conversation, model);
      allSessions.push(session);
      allEntries.push(...entries);
    } catch (e) {
      console.error(`Error parsing line: ${e}`);
    }
  }

  // Ensure output directory exists
  const outputDir = path.dirname(outputPath);
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true });
  }

  // Write LHAR file
  const lharWrapper = {
    lhar: {
      version: LHAR_VERSION,
      creator: {
        name: "synthetic-eval",
        version: "1.0.0",
      },
      sessions: allSessions,
      entries: allEntries,
    },
  };

  fs.writeFileSync(outputPath, JSON.stringify(lharWrapper, null, 2));

  return { sessions: allSessions, entries: allEntries, conversations: lines.length };
}

/**
 * Convert all dataset files to LHAR format
 */
export function convertAll(datasetDir: string, outputDir: string): void {
  const categories = [
    "tool-use",
    "memory-context",
    "multi-step-reasoning",
    "error-handling",
    "personality",
    "domain-specific",
  ];

  const lharOutputDir = path.join(outputDir, "lhar");
  if (!fs.existsSync(lharOutputDir)) {
    fs.mkdirSync(lharOutputDir, { recursive: true });
  }

  console.log("Converting all dataset files to LHAR format...\n");

  for (const category of categories) {
    const inputPath = path.join(datasetDir, `${category}.jsonl`);
    const outputPath = path.join(lharOutputDir, `${category}.lhar.jsonl`);

    if (fs.existsSync(inputPath)) {
      console.log(`Converting ${category}...`);
      const result = convertFile(inputPath, outputPath);
      console.log(
        `  → ${result.conversations} conversations → ${result.entries} entries → ${outputPath}`
      );
    } else {
      console.log(`Skipping ${category} (file not found)`);
    }
  }

  console.log("\nDone!");
}

// CLI entry point
if (require.main === module) {
  const args = process.argv.slice(2);

  if (args.length === 0) {
    // Convert all files
    const datasetDir = path.join(__dirname, "dataset");
    const outputDir = path.join(__dirname, "dataset");
    convertAll(datasetDir, outputDir);
  } else if (args.length === 2) {
    // Convert single file
    const [inputPath, outputPath] = args;
    const result = convertFile(inputPath, outputPath);
    console.log(
      `Converted ${result.conversations} conversations → ${result.entries} entries → ${outputPath}`
    );
  } else {
    console.log("Usage:");
    console.log("  npx ts-node convert-to-lhar.ts              # Convert all dataset files");
    console.log("  npx ts-node convert-to-lhar.ts input.jsonl output.lhar.jsonl");
    process.exit(1);
  }
}
