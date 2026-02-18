/**
 * Conversation Types Schema
 * Single source of truth for conversation structure
 */

export type ConversationCategory =
  | "tool-use"
  | "memory-context"
  | "multi-step-reasoning"
  | "error-handling"
  | "personality"
  | "domain-specific";

export type ConversationDifficulty = "easy" | "medium" | "hard";

export type TurnRole = "user" | "assistant";

/**
 * Tool call representation in a conversation turn
 */
export interface ToolCall {
  tool: string;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
}

/**
 * A single turn in the conversation
 */
export interface ConversationTurn {
  role: TurnRole;
  content: string;
  tool_calls?: ToolCall[];
}

/**
 * Evaluation criteria for a conversation
 */
export interface EvalCriteria {
  tool_use_appropriate?: boolean;
  factually_grounded?: boolean;
  task_completed?: boolean;
  conversation_natural?: boolean;
  [key: string]: boolean | undefined;
}

/**
 * Complete conversation structure
 */
export interface Conversation {
  id: string;
  category: ConversationCategory;
  subcategory: string;
  difficulty: ConversationDifficulty;
  description: string;
  turns: ConversationTurn[];
  expected_behaviors: string[];
  eval_criteria: EvalCriteria;
}

/**
 * Subcategory options per category
 */
export const SUBCATEGORIES: Record<ConversationCategory, string[]> = {
  "tool-use": [
    "single-tool",
    "multi-tool-sequential",
    "multi-tool-parallel",
    "tool-error-recovery",
    "tool-selection",
    "unnecessary-tool-use",
  ],
  "memory-context": [
    "preference-recall",
    "fact-recall",
    "contradicting-updates",
    "cross-session-context",
    "context-window-pressure",
    "memory-search-relevance",
  ],
  "multi-step-reasoning": [
    "research-synthesize",
    "compare-recommend",
    "debug-fix",
    "plan-execute",
    "pivot-new-information",
  ],
  "error-handling": [
    "ambiguous-requests",
    "impossible-tasks",
    "conflicting-instructions",
    "hallucination-traps",
    "scope-creep",
    "sensitive-topics",
  ],
  "personality": [
    "tone-matching",
    "brevity-when-appropriate",
    "depth-when-needed",
    "humor",
    "pushback",
    "proactive-suggestions",
  ],
  "domain-specific": [
    "software-development",
    "business",
    "personal-productivity",
    "creative",
    "technical-research",
    "data-analysis",
  ],
};

/**
 * JSON Schema for conversation validation
 */
export const conversationJsonSchema = {
  $schema: "http://json-schema.org/draft-07/schema#",
  type: "object",
  required: ["id", "category", "subcategory", "difficulty", "description", "turns", "expected_behaviors", "eval_criteria"],
  properties: {
    id: { type: "string" },
    category: {
      type: "string",
      enum: ["tool-use", "memory-context", "multi-step-reasoning", "error-handling", "personality", "domain-specific"],
    },
    subcategory: { type: "string" },
    difficulty: { type: "string", enum: ["easy", "medium", "hard"] },
    description: { type: "string" },
    turns: {
      type: "array",
      minItems: 1,
      items: {
        type: "object",
        required: ["role", "content"],
        properties: {
          role: { type: "string", enum: ["user", "assistant"] },
          content: { type: "string" },
          tool_calls: {
            type: "array",
            items: {
              type: "object",
              required: ["tool", "input", "output"],
              properties: {
                tool: { type: "string" },
                input: { type: "object" },
                output: { type: "object" },
              },
            },
          },
        },
      },
    },
    expected_behaviors: {
      type: "array",
      items: { type: "string" },
      minItems: 1,
    },
    eval_criteria: {
      type: "object",
      additionalProperties: { type: "boolean" },
    },
  },
};
