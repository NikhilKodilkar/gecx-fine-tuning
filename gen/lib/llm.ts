import "dotenv/config";
import { loadConfig } from "./loadConfig.js";

export type ChatMessage = {
  role: "system" | "user" | "assistant";
  content: string;
};

export type LlmCallOptions = {
  model: string;
  temperature: number;
  messages: ChatMessage[];
  json?: boolean;
  max_tokens?: number;
};

function trimTrailingSlash(url: string): string {
  if (url.endsWith("/")) {
    return url.slice(0, -1);
  }
  return url;
}

function resolveBaseUrl(): { baseUrl: string; apiKey: string; label: string } {
  const config = loadConfig();
  if (config.local_option?.enabled) {
    const baseUrl = process.env.LOCAL_LLM_BASE_URL;
    if (!baseUrl) {
      throw new Error(
        "local_option.enabled is true but LOCAL_LLM_BASE_URL is not set in .env",
      );
    }
    return {
      baseUrl: trimTrailingSlash(baseUrl),
      apiKey: process.env.LOCAL_LLM_API_KEY ?? "local",
      label: "local",
    };
  }

  const baseUrl = process.env.FIREWORKS_BASE_URL;
  const apiKey = process.env.FIREWORKS_API_KEY;
  if (!baseUrl) {
    throw new Error("FIREWORKS_BASE_URL is not set in .env");
  }
  if (!apiKey) {
    throw new Error("FIREWORKS_API_KEY is not set in .env");
  }
  return {
    baseUrl: trimTrailingSlash(baseUrl),
    apiKey,
    label: "fireworks",
  };
}

function modelSlug(model: string): string {
  const parts = model.split("/");
  return parts[parts.length - 1] ?? model;
}

function wantsReasoningDisabled(model: string): boolean {
  const slug = modelSlug(model).toLowerCase();
  // DeepSeek V4.x Flash burns completion budget into reasoning_content unless disabled.
  if (slug.includes("deepseek") && slug.includes("flash")) return true;
  // Kimi K3 can run without chain-of-thought; keep validator calls short and deterministic.
  if (slug.includes("kimi")) return true;
  return false;
}

export async function chatCompletion(options: LlmCallOptions): Promise<string> {
  const { baseUrl, apiKey, label } = resolveBaseUrl();
  const config = loadConfig();
  const model =
    config.local_option?.enabled && config.local_option.model
      ? config.local_option.model
      : options.model;

  const body: Record<string, unknown> = {
    model,
    temperature: options.temperature,
    messages: options.messages,
    max_tokens: options.max_tokens ?? 4096,
  };
  if (options.json) {
    body.response_format = { type: "json_object" };
  }
  if (wantsReasoningDisabled(model)) {
    body.reasoning_effort = "none";
  }

  const response = await fetch(`${baseUrl}/chat/completions`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${apiKey}`,
    },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(
      `LLM ${label} error ${response.status}: ${text.slice(0, 500)}`,
    );
  }

  const data = (await response.json()) as {
    choices?: Array<{
      message?: { content?: string | null; reasoning_content?: string | null };
      finish_reason?: string;
    }>;
  };
  const message = data.choices?.[0]?.message;
  const content = (message?.content ?? "").trim();
  if (content) {
    return content;
  }

  const reasoning = (message?.reasoning_content ?? "").trim();
  if (reasoning) {
    throw new Error(
      `LLM returned empty content (finish=${data.choices?.[0]?.finish_reason ?? "unknown"}); reasoning-only output. Try higher max_tokens or reasoning_effort=none.`,
    );
  }
  throw new Error("LLM returned empty content");
}

/** Extract a JSON object/array from model text without regex. */
export function extractJson(text: string): unknown {
  const trimmed = text.trim();
  const objStart = trimmed.indexOf("{");
  const arrStart = trimmed.indexOf("[");
  let start = -1;
  let open = "";
  let close = "";

  if (objStart >= 0 && (arrStart < 0 || objStart < arrStart)) {
    start = objStart;
    open = "{";
    close = "}";
  } else if (arrStart >= 0) {
    start = arrStart;
    open = "[";
    close = "]";
  } else {
    throw new Error("No JSON found in model output");
  }

  let depth = 0;
  let inString = false;
  let escape = false;
  for (let i = start; i < trimmed.length; i += 1) {
    const ch = trimmed[i]!;
    if (inString) {
      if (escape) {
        escape = false;
      } else if (ch === "\\") {
        escape = true;
      } else if (ch === '"') {
        inString = false;
      }
      continue;
    }
    if (ch === '"') {
      inString = true;
      continue;
    }
    if (ch === open) depth += 1;
    if (ch === close) {
      depth -= 1;
      if (depth === 0) {
        return JSON.parse(trimmed.slice(start, i + 1));
      }
    }
  }
  throw new Error("Unbalanced JSON in model output");
}

/** Recursively unwrap gpt-oss / tool-style wrappers like {name, content}. */
export function unwrapJsonPayload(value: unknown, depth = 0): unknown {
  if (depth > 5) {
    return value;
  }

  if (typeof value === "string") {
    const trimmed = value.trim();
    if (trimmed.startsWith("{") || trimmed.startsWith("[")) {
      try {
        return unwrapJsonPayload(extractJson(trimmed), depth + 1);
      } catch {
        return value;
      }
    }
    return value;
  }

  if (!value || typeof value !== "object" || Array.isArray(value)) {
    return value;
  }

  const obj = value as Record<string, unknown>;

  if (
    typeof obj.intent === "string" ||
    Array.isArray(obj.turns) ||
    Array.isArray(obj.key_facts) ||
    typeof obj.summary === "string"
  ) {
    return obj;
  }

  const nestedKeys = ["content", "response", "result", "data", "output", "json", "arguments"];
  for (const key of nestedKeys) {
    if (key in obj && obj[key] !== undefined && obj[key] !== null) {
      return unwrapJsonPayload(obj[key], depth + 1);
    }
  }

  return obj;
}

export function extractAndUnwrapJson(text: string): unknown {
  return unwrapJsonPayload(extractJson(text));
}