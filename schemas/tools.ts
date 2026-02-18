/**
 * Tool Catalog Schema
 * Defines all 11 tools available to the agent
 */

export interface ToolDefinition {
  name: string;
  description: string;
  input_schema: Record<string, unknown>;
  output_schema: Record<string, unknown>;
}

/**
 * Web search tool - searches the web for information
 */
export const web_search: ToolDefinition = {
  name: "web_search",
  description: "Search the web for information using a search engine",
  input_schema: {
    type: "object",
    properties: {
      query: { type: "string", description: "The search query" },
    },
    required: ["query"],
  },
  output_schema: {
    type: "object",
    properties: {
      results: {
        type: "array",
        items: {
          type: "object",
          properties: {
            title: { type: "string" },
            url: { type: "string" },
            snippet: { type: "string" },
          },
          required: ["title", "url", "snippet"],
        },
      },
    },
    required: ["results"],
  },
};

/**
 * Web fetch tool - fetches content from a URL
 */
export const web_fetch: ToolDefinition = {
  name: "web_fetch",
  description: "Fetch the content of a URL (HTML, text, or other content)",
  input_schema: {
    type: "object",
    properties: {
      url: { type: "string", description: "The URL to fetch" },
    },
    required: ["url"],
  },
  output_schema: {
    type: "object",
    properties: {
      content: { type: "string", description: "The fetched content" },
      status: { type: "number", description: "HTTP status code" },
    },
    required: ["content", "status"],
  },
};

/**
 * File read tool - reads a file from the filesystem
 */
export const file_read: ToolDefinition = {
  name: "file_read",
  description: "Read the contents of a file",
  input_schema: {
    type: "object",
    properties: {
      path: { type: "string", description: "Path to the file to read" },
    },
    required: ["path"],
  },
  output_schema: {
    type: "object",
    properties: {
      content: { type: "string", description: "File contents" },
    },
    required: ["content"],
  },
};

/**
 * File write tool - writes content to a file
 */
export const file_write: ToolDefinition = {
  name: "file_write",
  description: "Write content to a file (creates or overwrites)",
  input_schema: {
    type: "object",
    properties: {
      path: { type: "string", description: "Path to write to" },
      content: { type: "string", description: "Content to write" },
    },
    required: ["path", "content"],
  },
  output_schema: {
    type: "object",
    properties: {
      success: { type: "boolean", description: "Whether the write succeeded" },
    },
    required: ["success"],
  },
};

/**
 * File edit tool - makes surgical edits to a file
 */
export const file_edit: ToolDefinition = {
  name: "file_edit",
  description: "Edit a file by replacing specific text with new text",
  input_schema: {
    type: "object",
    properties: {
      path: { type: "string", description: "Path to the file" },
      old_text: { type: "string", description: "Exact text to find and replace" },
      new_text: { type: "string", description: "Text to replace it with" },
    },
    required: ["path", "old_text", "new_text"],
  },
  output_schema: {
    type: "object",
    properties: {
      success: { type: "boolean", description: "Whether the edit succeeded" },
    },
    required: ["success"],
  },
};

/**
 * Exec tool - runs shell commands
 */
export const exec: ToolDefinition = {
  name: "exec",
  description: "Execute a shell command",
  input_schema: {
    type: "object",
    properties: {
      command: { type: "string", description: "The shell command to execute" },
    },
    required: ["command"],
  },
  output_schema: {
    type: "object",
    properties: {
      stdout: { type: "string", description: "Standard output" },
      stderr: { type: "string", description: "Standard error" },
      exit_code: { type: "number", description: "Exit code" },
    },
    required: ["stdout", "stderr", "exit_code"],
  },
};

/**
 * Memory search tool - searches agent memory
 */
export const memory_search: ToolDefinition = {
  name: "memory_search",
  description: "Search the agent's long-term memory for relevant information",
  input_schema: {
    type: "object",
    properties: {
      query: { type: "string", description: "Search query for memory" },
    },
    required: ["query"],
  },
  output_schema: {
    type: "object",
    properties: {
      results: {
        type: "array",
        items: {
          type: "object",
          properties: {
            content: { type: "string" },
            relevance: { type: "number" },
            timestamp: { type: "string" },
          },
          required: ["content", "relevance", "timestamp"],
        },
      },
    },
    required: ["results"],
  },
};

/**
 * Memory store tool - stores information to agent memory
 */
export const memory_store: ToolDefinition = {
  name: "memory_store",
  description: "Store information to the agent's long-term memory",
  input_schema: {
    type: "object",
    properties: {
      content: { type: "string", description: "Content to store" },
      tags: {
        type: "array",
        items: { type: "string" },
        description: "Optional tags for organization",
      },
    },
    required: ["content"],
  },
  output_schema: {
    type: "object",
    properties: {
      id: { type: "string", description: "Memory ID" },
      success: { type: "boolean", description: "Whether storage succeeded" },
    },
    required: ["id", "success"],
  },
};

/**
 * Calendar check tool - checks calendar events
 */
export const calendar_check: ToolDefinition = {
  name: "calendar_check",
  description: "Check calendar for events on a specific date or range",
  input_schema: {
    type: "object",
    properties: {
      date: { type: "string", description: "Specific date (YYYY-MM-DD)" },
      range: { type: "string", description: "Date range (e.g., '2024-01-01 to 2024-01-07')" },
    },
  },
  output_schema: {
    type: "object",
    properties: {
      events: {
        type: "array",
        items: {
          type: "object",
          properties: {
            title: { type: "string" },
            start: { type: "string" },
            end: { type: "string" },
            location: { type: "string" },
          },
          required: ["title", "start", "end"],
        },
      },
    },
    required: ["events"],
  },
};

/**
 * Email read tool - reads emails
 */
export const email_read: ToolDefinition = {
  name: "email_read",
  description: "Read emails from the inbox",
  input_schema: {
    type: "object",
    properties: {
      filter: { type: "string", description: "Filter criteria (e.g., 'from:sender@example.com')" },
      count: { type: "number", description: "Number of emails to fetch (default: 10)" },
    },
  },
  output_schema: {
    type: "object",
    properties: {
      emails: {
        type: "array",
        items: {
          type: "object",
          properties: {
            from: { type: "string" },
            subject: { type: "string" },
            body: { type: "string" },
            date: { type: "string" },
          },
          required: ["from", "subject", "body", "date"],
        },
      },
    },
    required: ["emails"],
  },
};

/**
 * Email send tool - sends emails (requires confirmation)
 */
export const email_send: ToolDefinition = {
  name: "email_send",
  description: "Send an email (requires user confirmation before sending)",
  input_schema: {
    type: "object",
    properties: {
      to: { type: "string", description: "Recipient email address" },
      subject: { type: "string", description: "Email subject" },
      body: { type: "string", description: "Email body" },
    },
    required: ["to", "subject", "body"],
  },
  output_schema: {
    type: "object",
    properties: {
      requires_confirmation: { type: "boolean" },
      draft_id: { type: "string", description: "ID for the draft" },
    },
    required: ["requires_confirmation", "draft_id"],
  },
};

/**
 * All tools as an array
 */
export const ALL_TOOLS: ToolDefinition[] = [
  web_search,
  web_fetch,
  file_read,
  file_write,
  file_edit,
  exec,
  memory_search,
  memory_store,
  calendar_check,
  email_read,
  email_send,
];

/**
 * Map of tool name to tool definition
 */
export const TOOLS_BY_NAME: Record<string, ToolDefinition> = ALL_TOOLS.reduce(
  (acc, tool) => {
    acc[tool.name] = tool;
    return acc;
  },
  {} as Record<string, ToolDefinition>
);

/**
 * Valid tool names for validation
 */
export const VALID_TOOL_NAMES = ALL_TOOLS.map((t) => t.name);
