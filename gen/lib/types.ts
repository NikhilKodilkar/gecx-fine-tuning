export type Outcome =
  | "resolved"
  | "callback_needed"
  | "escalated"
  | "transferred"
  | "patient_action_required";

export type Sentiment = "positive" | "neutral" | "negative";

export type Difficulty =
  | "straightforward"
  | "multi_issue"
  | "incomplete_resolution"
  | "frustrated_caller"
  | "asr_errors"
  | "ambiguous_next_step";

export type CallerRole = "patient" | "caregiver" | "family_member";

export type Split = "train" | "val" | "test_iid" | "test_novel" | "pending";

export type Turn = { speaker: "agent" | "patient"; text: string };

export type Scenario = {
  intent: string;
  sub_intent: string;
  secondary_intents: string[];
  difficulty: Difficulty;
  caller_role: CallerRole;
  caller_mood_start: Sentiment;
  caller_mood_end: Sentiment;
  outcome: Outcome;
  required_next_step: string;
  key_facts: string[];
  constraints: {
    target_turns: [number, number];
    clinic: string;
    payer?: string;
    medication?: string;
    provider?: string;
    amount?: string;
    date?: string;
  };
};

export type ExpectedOutput = {
  intent: string;
  secondary_intents: string[];
  summary: string;
  outcome: Outcome;
  next_step: string;
  sentiment: Sentiment;
  disposition_code: string;
};

export type ScenarioRecord = {
  id: string;
  scenario: Scenario;
  expected_output: Omit<ExpectedOutput, "summary"> & { summary?: string };
  meta: {
    template_id: string;
    seed: number;
    prompt_version: string;
  };
};

export type FullRecord = {
  id: string;
  split: Split;
  scenario: Scenario;
  transcript_clean: Turn[];
  transcript: Turn[];
  expected_output: ExpectedOutput;
  meta: {
    template_id: string;
    seed: number;
    generator_model: string;
    validator_model: string;
    prompt_version: string;
    noise_level: string;
    noise_log?: Array<Record<string, unknown>>;
    validation: {
      blind_match: boolean;
      fidelity_pass: boolean;
      attempts: number;
      rejection_reasons?: string[];
      blind_prediction?: Record<string, unknown>;
    };
  };
};

export type ValidCombo = {
  outcome: Outcome;
  next_steps: string[];
};

export type Taxonomy = {
  version: number;
  intents: Record<
    string,
    {
      prefix: string;
      held_out: string;
      sub_intents: string[];
    }
  >;
  outcomes: Outcome[];
  sentiments: Sentiment[];
  next_steps: string[];
  outcome_definitions: Record<string, string>;
  next_step_definitions: Record<string, string>;
  sentiment_definitions?: Record<string, string>;
  difficulties: Difficulty[];
  quotas: {
    per_category: number;
    held_out_per_category: number;
    seen_per_category: number;
    difficulty_per_category: Record<Difficulty, number>;
    difficulty_held_out: Record<Difficulty, number>;
    splits: Record<string, number>;
  };
  disposition_map: Record<string, string>;
  valid_combos: Record<string, ValidCombo[]>;
};

export type AppConfig = {
  seed: number;
  target_accepted: number;
  oversample: number;
  id_offset?: number;
  generator: { provider: string; model: string; temperature: number };
  validator: { provider: string; model: string; temperature: number };
  summarizer: { provider: string; model: string; temperature: number };
  concurrency: number;
  max_retries: number;
  local_option: { enabled: boolean; model: string };
  prompt_version: string;
  rejection_rate_stop: number;
};
