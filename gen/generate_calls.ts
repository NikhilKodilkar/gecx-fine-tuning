import { chatCompletion, extractAndUnwrapJson } from "./lib/llm.js";
import { loadConfig } from "./lib/loadConfig.js";
import {
  BANNED_PHRASES,
  difficultyInstructions,
  endingDirective,
  readPrompt,
} from "./lib/prompts.js";
import { SeededRng } from "./lib/rng.js";
import type { ScenarioRecord, Turn } from "./lib/types.js";

function personaPrompt(seed: number): string {
  const rng = new SeededRng(seed);
  const variant = rng.int(1, 3);
  return readPrompt(`generator_v${variant}.md`);
}

/** Fixed pools so no agent name dominates (>5%) and callers stay diverse. */
const AGENT_FIRST_NAMES = [
  "Aisha", "Blake", "Carmen", "Devon", "Elena", "Farah", "Gabe", "Harper",
  "Ivan", "Jade", "Kai", "Lena", "Marco", "Noor", "Owen", "Priya",
  "Quinn", "Ravi", "Sofia", "Talia", "Uma", "Viktor", "Willa", "Xander",
  "Yara", "Zane", "Amira", "Brett", "Celia", "Darius", "Eve", "Felix",
  "Gina", "Hector", "Ines", "Jonah", "Kira", "Luis", "Mira", "Nolan",
  "Opal", "Pavel", "Rosa", "Seth",
];

const CALLER_FIRST_NAMES = [
  "Aaron", "Abby", "Adam", "Adrian", "Aiden", "Alan", "Albert", "Alex",
  "Alice", "Alicia", "Amanda", "Amber", "Amy", "Andrea", "Andrew", "Angela",
  "Anna", "Anthony", "Ashley", "Austin", "Barbara", "Becky", "Ben", "Betty",
  "Bill", "Bobby", "Bonnie", "Brad", "Brenda", "Brian", "Brittany", "Bruce",
  "Bryan", "Caleb", "Carl", "Carol", "Carolyn", "Carrie", "Casey", "Catherine",
  "Charles", "Cheryl", "Chris", "Christina", "Christine", "Christopher", "Cindy", "Claire",
  "Clara", "Colin", "Connie", "Craig", "Crystal", "Curtis", "Cynthia", "Dale",
  "Daniel", "Danielle", "David", "Dawn", "Dean", "Deborah", "Debra", "Denise",
  "Dennis", "Derek", "Diana", "Diane", "Donald", "Donna", "Doris", "Douglas",
  "Dylan", "Earl", "Edith", "Edward", "Elaine", "Elizabeth", "Ellen", "Emily",
  "Emma", "Eric", "Erica", "Erik", "Erin", "Ethan", "Eugene", "Eva",
  "Evelyn", "Faith", "Frances", "Frank", "Fred", "Gabriel", "Gary", "George",
  "Gerald", "Gloria", "Grace", "Gregory", "Hannah", "Harold", "Heather", "Helen",
  "Henry", "Holly", "Howard", "Ian", "Irene", "Isaac", "Jack", "Jacob",
  "James", "Jamie", "Jane", "Janet", "Janice", "Jason", "Jean", "Jeffrey",
  "Jennifer", "Jeremy", "Jerry", "Jesse", "Jessica", "Joan", "Joanne", "Joe",
  "John", "Jonathan", "Jordan", "Jose", "Joseph", "Joshua", "Joyce", "Juan",
  "Judith", "Judy", "Julia", "Julie", "Justin", "Karen", "Katherine", "Kathleen",
  "Kathryn", "Kathy", "Katie", "Keith", "Kelly", "Kenneth", "Kevin", "Kim",
  "Kimberly", "Kristen", "Kristin", "Kyle", "Larry", "Laura", "Lauren", "Lawrence",
  "Lee", "Leslie", "Linda", "Lisa", "Logan", "Lori", "Louis", "Lucas",
  "Lynn", "Madison", "Margaret", "Maria", "Marie", "Marilyn", "Mark", "Martha",
  "Martin", "Mary", "Matthew", "Megan", "Melissa", "Michael", "Michelle", "Mike",
  "Nancy", "Natalie", "Nathan", "Nicholas", "Nicole", "Noah", "Norman", "Olivia",
  "Pamela", "Patricia", "Patrick", "Paul", "Paula", "Peter", "Philip", "Rachel",
  "Ralph", "Randy", "Raymond", "Rebecca", "Richard", "Rita", "Robert", "Robin",
  "Roger", "Ronald", "Rose", "Roy", "Russell", "Ruth", "Ryan", "Samantha",
  "Samuel", "Sandra", "Sara", "Sarah", "Scott", "Sean", "Sharon", "Sheila",
  "Sherry", "Shirley", "Stephanie", "Stephen", "Steve", "Steven", "Susan", "Tammy",
  "Teresa", "Terry", "Thomas", "Tiffany", "Timothy", "Todd", "Tony", "Tracy",
  "Travis", "Tyler", "Valerie", "Vanessa", "Victor", "Victoria", "Vincent", "Virginia",
  "Walter", "Warren", "Wayne", "Wendy", "William", "Willie", "Zachary", "Zoe",
];

const CALLER_LAST_NAMES = [
  "Anderson", "Baker", "Bennett", "Brooks", "Brown", "Bryant", "Butler", "Campbell",
  "Carter", "Clark", "Collins", "Cook", "Cooper", "Cox", "Cruz", "Davis",
  "Diaz", "Edwards", "Evans", "Fisher", "Flores", "Foster", "Garcia", "Gonzalez",
  "Gray", "Green", "Griffin", "Hall", "Harris", "Hayes", "Henderson", "Hernandez",
  "Hill", "Howard", "Hughes", "Jackson", "James", "Jenkins", "Johnson", "Jones",
  "Kelly", "Kennedy", "King", "Lee", "Lewis", "Long", "Lopez", "Martin",
  "Martinez", "Mason", "Miller", "Mitchell", "Moore", "Morgan", "Morris", "Murphy",
  "Myers", "Nelson", "Nguyen", "Ortiz", "Owen", "Parker", "Patel", "Perez",
  "Perry", "Peterson", "Phillips", "Powell", "Price", "Ramirez", "Reed", "Reyes",
  "Reynolds", "Richardson", "Rivera", "Roberts", "Robinson", "Rodriguez", "Rogers", "Ross",
  "Russell", "Sanchez", "Sanders", "Scott", "Shaw", "Simpson", "Smith", "Stewart",
  "Sullivan", "Taylor", "Thomas", "Thompson", "Torres", "Turner", "Walker", "Ward",
  "Washington", "Watson", "White", "Williams", "Wilson", "Wood", "Wright", "Young",
];

/** Sample distinct agent/caller names so the model does not collapse to one name. */
function nameLocks(seed: number): string[] {
  const rng = new SeededRng(seed);
  const agent = AGENT_FIRST_NAMES[rng.int(0, AGENT_FIRST_NAMES.length - 1)]!;
  let callerFirst = CALLER_FIRST_NAMES[rng.int(0, CALLER_FIRST_NAMES.length - 1)]!;
  let guard = 0;
  while (callerFirst.toLowerCase() === agent.toLowerCase() && guard < 20) {
    callerFirst = CALLER_FIRST_NAMES[rng.int(0, CALLER_FIRST_NAMES.length - 1)]!;
    guard += 1;
  }
  const callerLast = CALLER_LAST_NAMES[rng.int(0, CALLER_LAST_NAMES.length - 1)]!;
  return [
    `Agent first name for this call: ${agent}. Introduce yourself with that name.`,
    `Caller first/last name for this call: ${callerFirst} ${callerLast}. Do not reuse the agent name for the caller.`,
  ];
}

function containsBanned(turns: Turn[]): string | null {
  const blob = turns.map((t) => t.text.toLowerCase()).join(" ");
  for (const phrase of BANNED_PHRASES) {
    if (blob.includes(phrase.toLowerCase())) return phrase;
  }
  return null;
}

export function normalizeTurns(raw: unknown): Turn[] {
  if (!raw || typeof raw !== "object") {
    throw new Error("Generator output is not an object");
  }

  const root = raw as Record<string, unknown>;
  if (!Object.prototype.hasOwnProperty.call(root, "turns")) {
    throw new Error('Generator output missing required top-level key "turns"');
  }
  if (!Array.isArray(root.turns)) {
    throw new Error('Generator output "turns" must be an array');
  }

  // Reject unexpected top-level keys that indicate wrapper leakage
  const allowed = new Set(["turns"]);
  for (const key of Object.keys(root)) {
    if (!allowed.has(key)) {
      throw new Error(`Generator output has unexpected top-level key: ${key}`);
    }
  }

  const turns: Turn[] = [];
  for (const item of root.turns) {
    if (!item || typeof item !== "object" || Array.isArray(item)) {
      throw new Error("Generator turn is not an object");
    }
    const row = item as Record<string, unknown>;
    if (row.speaker !== "agent" && row.speaker !== "patient") {
      throw new Error(`Invalid speaker: ${String(row.speaker)}`);
    }
    if (typeof row.text !== "string" || !row.text.trim()) {
      throw new Error("Empty turn text");
    }
    for (const key of Object.keys(row)) {
      if (key !== "speaker" && key !== "text") {
        throw new Error(`Generator turn has unexpected key: ${key}`);
      }
    }
    turns.push({ speaker: row.speaker, text: row.text.trim() });
  }
  if (turns.length < 4) {
    throw new Error("Too few turns");
  }
  return turns;
}

export async function generateCall(
  record: ScenarioRecord,
): Promise<{ turns: Turn[]; generator_model: string; prompt_variant_seed: number }> {
  const config = loadConfig();
  const system = personaPrompt(record.meta.seed);
  const [lo, hi] = record.scenario.constraints.target_turns;
  const content = await chatCompletion({
    model: config.generator.model,
    temperature: config.generator.temperature,
    json: true,
    max_tokens: 4096,
    messages: [
      { role: "system", content: system },
      {
        role: "user",
        content: JSON.stringify({
          scenario: record.scenario,
          difficulty_instructions: difficultyInstructions(
            record.scenario.difficulty,
          ),
          banned_phrases: BANNED_PHRASES,
          output_schema: {
            type: "object",
            required: ["turns"],
            additionalProperties: false,
            properties: {
              turns: {
                type: "array",
                minItems: lo,
                maxItems: hi + 8,
                items: {
                  type: "object",
                  required: ["speaker", "text"],
                  additionalProperties: false,
                  properties: {
                    speaker: { enum: ["agent", "patient"] },
                    text: { type: "string", minLength: 1 },
                  },
                },
              },
            },
          },
          instructions: [
            "Return ONLY one JSON object matching output_schema.",
            'Top-level keys must be exactly: ["turns"].',
            `Aim for about ${lo}-${hi} turns (minimum ${lo}; longer is OK if natural).`,
            "First turn should usually be the agent greeting.",
            "Do not wrap the object in name/content fields.",
            ...nameLocks(record.meta.seed),
            ...endingDirective(record.scenario.outcome, record.scenario.required_next_step),
            ...(record.scenario.difficulty === "incomplete_resolution"
              ? [
                  "incomplete_resolution lock: the primary request must still be unfinished when the call ends.",
                  `If next_step is clarify_with_patient: the FINAL agent turn must ask the caller for one specific missing detail as a question or a request like "I need the member ID" — do not tell them to call back later instead of asking now.`,
                  `If next_step is patient_to_call_back_with_info: tell the caller to find the missing detail and call the clinic back.`,
                  `If next_step is clinic_to_call_back: promise a clinic callback without finishing the request.`,
                  `If outcome is patient_action_required: the patient must leave with a clear to-do (call back with info, bring ID, contact insurer, etc.).`,
                  `If outcome is escalated: explicit supervisor/provider handoff; do not soften into a generic callback.`,
                  `If outcome is callback_needed: promise a later clinic action without finishing the request now.`,
                  `caller_mood_end=${record.scenario.caller_mood_end}: keep that ending tone.`,
                ]
              : []),
          ],
        }),
      },
    ],
  });

  const parsed = extractAndUnwrapJson(content);
  const turns = normalizeTurns(parsed);
  const banned = containsBanned(turns);
  if (banned) {
    throw new Error(`Banned phrase present: ${banned}`);
  }

  // Only enforce a substantiality floor. Upper bound is a soft target for variety.
  if (turns.length < lo) {
    throw new Error(
      `Turn count ${turns.length} below minimum substantial length ${lo}`,
    );
  }
  if (turns.length > hi) {
    console.log(
      `[generate] ${record.id} turn_count=${turns.length} above soft target ${hi} (allowed)`,
    );
  }

  return {
    turns,
    generator_model: config.generator.model,
    prompt_variant_seed: record.meta.seed,
  };
}