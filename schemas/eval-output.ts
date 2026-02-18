/**
 * Eval Output Schema
 * Defines the judge output format for conversation evaluation
 */

export type ScoreDimension = "realism" | "tool_use" | "behavioral" | "diversity" | "educational";

export type ScoreValue = 0 | 1 | 2 | 3;

/**
 * Scores for each evaluation dimension
 */
export interface EvalScores {
  realism: ScoreValue;
  tool_use: ScoreValue | null; // null when no tool calls in conversation
  behavioral: ScoreValue;
  diversity: ScoreValue;
  educational: ScoreValue;
}

/**
 * Judge output for a single conversation
 */
export interface EvalOutput {
  conversation_id: string;
  scores: EvalScores;
  total: number;
  max_total: 15 | 12; // 15 if tool_use scored, 12 if N/A
  pass: boolean;
  issues: string[];
  suggestion: string;
}

/**
 * Pass/Fail criteria thresholds
 */
export const EVAL_THRESHOLDS = {
  PASS_MIN_TOTAL: 11,
  PASS_MIN_TOTAL_NO_TOOL: 9,
  MAX_TOTAL: 15,
  MAX_TOTAL_NO_TOOL: 12,
} as const;

/**
 * Check if eval output represents a passing score
 */
export function isPassing(output: Pick<EvalOutput, "scores" | "total" | "max_total">): boolean {
  const hasZeroScore = Object.values(output.scores).some(
    (score) => score !== null && score === 0
  );

  if (hasZeroScore) {
    return false;
  }

  const threshold = output.max_total === 15
    ? EVAL_THRESHOLDS.PASS_MIN_TOTAL
    : EVAL_THRESHOLDS.PASS_MIN_TOTAL_NO_TOOL;

  return output.total >= threshold;
}

/**
 * Calculate total score from scores object
 */
export function calculateTotal(scores: EvalScores): { total: number; max_total: 15 | 12 } {
  const toolUseScore = scores.tool_use;
  const maxTotal: 15 | 12 = toolUseScore === null ? 12 : 15;

  let total = scores.realism + scores.behavioral + scores.diversity + scores.educational;
  if (toolUseScore !== null) {
    total += toolUseScore;
  }

  return { total, max_total: maxTotal };
}

/**
 * JSON Schema for eval output validation
 */
export const evalOutputJsonSchema = {
  $schema: "http://json-schema.org/draft-07/schema#",
  type: "object",
  required: ["conversation_id", "scores", "total", "max_total", "pass", "issues", "suggestion"],
  properties: {
    conversation_id: { type: "string" },
    scores: {
      type: "object",
      required: ["realism", "tool_use", "behavioral", "diversity", "educational"],
      properties: {
        realism: { type: "integer", minimum: 0, maximum: 3 },
        tool_use: { type: ["integer", "null"], minimum: 0, maximum: 3 },
        behavioral: { type: "integer", minimum: 0, maximum: 3 },
        diversity: { type: "integer", minimum: 0, maximum: 3 },
        educational: { type: "integer", minimum: 0, maximum: 3 },
      },
    },
    total: { type: "integer", minimum: 0, maximum: 15 },
    max_total: { type: "integer", enum: [12, 15] },
    pass: { type: "boolean" },
    issues: {
      type: "array",
      items: { type: "string" },
    },
    suggestion: { type: "string" },
  },
};

/**
 * Stats output format for final evaluation
 */
export interface EvalStats {
  total_judged: number;
  passed_first_try: number;
  passed_after_regen: number;
  failed_permanently: number;
  avg_score: number;
  score_distribution: Record<string, number>;
}
