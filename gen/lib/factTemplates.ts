import { faker } from "@faker-js/faker";
import type { SeededRng } from "./rng.js";

const CLINICS = [
  "Maple Ridge Family Medicine",
  "Cedar Grove Primary Care",
  "Willow Bend Medical Group",
  "Harbor View Clinic",
  "Pinecrest Family Health",
  "Silver Oak Walk-In",
  "Brightpath Community Clinic",
  "Riverstone Family Practice",
];

const PAYERS = [
  "Northstar Health Plan",
  "Summit Care Insurance",
  "Blue Peak Coverage",
  "Evergreen Mutual Health",
  "Lakeside Benefits",
  "Anchor Health Assurance",
];

const MEDS = [
  "metformin",
  "lisinopril",
  "atorvastatin",
  "amlodipine",
  "omeprazole",
  "sertraline",
  "gabapentin",
  "levothyroxine",
  "albuterol",
  "hydrochlorothiazide",
];

const SPECIALTIES = [
  "cardiology",
  "dermatology",
  "orthopedics",
  "endocrinology",
  "gastroenterology",
  "neurology",
];

export type FactBundle = {
  key_facts: string[];
  clinic: string;
  payer: string;
  medication: string;
  provider: string;
  amount: string;
  date: string;
  entities: string[];
};

function doctorName(rng: SeededRng): string {
  const last = faker.person.lastName();
  const titles = ["Dr.", "Dr."];
  return `${rng.pick(titles)} ${last}`;
}

function weekday(rng: SeededRng): string {
  return rng.pick([
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
  ]);
}

function money(rng: SeededRng): string {
  const dollars = rng.int(25, 850);
  const cents = rng.int(0, 99);
  return `$${dollars}.${String(cents).padStart(2, "0")}`;
}

function pharmacyName(rng: SeededRng): string {
  return rng.pick([
    "Cornerstone Pharmacy",
    "Lakeview Rx",
    "Greenleaf Drugstore",
    "Summit Street Pharmacy",
  ]);
}

type Builder = (rng: SeededRng, ctx: FactBundle) => string[];

const builders: Record<string, Builder> = {
  new_appointment: (rng, ctx) => [
    `Patient requested an appointment with ${ctx.provider}`,
    `Preferred day was ${ctx.date}`,
    `Clinic is ${ctx.clinic}`,
    rng.chance(0.5)
      ? `Reason for visit is a routine checkup`
      : `Reason for visit is follow-up care`,
  ],
  reschedule: (rng, ctx) => [
    `Existing appointment with ${ctx.provider} needs to be moved`,
    `Current appointment is on ${ctx.date}`,
    `Patient prefers a different weekday slot`,
    `Clinic is ${ctx.clinic}`,
  ],
  cancel: (_rng, ctx) => [
    `Patient wants to cancel appointment with ${ctx.provider}`,
    `Appointment was scheduled for ${ctx.date}`,
    `Clinic is ${ctx.clinic}`,
    `No replacement appointment was requested`,
  ],
  waitlist: (_rng, ctx) => [
    `Patient requested ${ctx.date} with ${ctx.provider}`,
    `${ctx.date} is fully booked`,
    `Patient was added to the cancellation callback list`,
    `Clinic is ${ctx.clinic}`,
  ],
  telehealth_setup: (_rng, ctx) => [
    `Patient needs help setting up a telehealth visit with ${ctx.provider}`,
    `Visit is scheduled for ${ctx.date}`,
    `Clinic is ${ctx.clinic}`,
    `Patient needs a video link and login steps`,
  ],
  routine_refill: (_rng, ctx) => [
    `Patient requested a refill of ${ctx.medication}`,
    `Preferred pharmacy is ${pharmacyFrom(ctx)}`,
    `Clinic is ${ctx.clinic}`,
    `Provider on file is ${ctx.provider}`,
  ],
  refill_too_soon: (_rng, ctx) => [
    `Patient asked for ${ctx.medication} refill too soon`,
    `Last fill was recent according to the clinic record`,
    `Clinic is ${ctx.clinic}`,
    `Pharmacy named was ${pharmacyFrom(ctx)}`,
  ],
  pharmacy_transfer: (_rng, ctx) => [
    `Patient wants ${ctx.medication} transferred to a new pharmacy`,
    `New pharmacy is ${pharmacyFrom(ctx)}`,
    `Clinic is ${ctx.clinic}`,
    `Provider is ${ctx.provider}`,
  ],
  med_question_route_to_nurse: (_rng, ctx) => [
    `Caller had a clinical question about ${ctx.medication}`,
    `Agent planned to route the call to a nurse`,
    `Clinic is ${ctx.clinic}`,
    `Provider on file is ${ctx.provider}`,
  ],
  prior_auth_needed: (_rng, ctx) => [
    `Refill of ${ctx.medication} requires prior authorization`,
    `Payer on file is ${ctx.payer}`,
    `Clinic is ${ctx.clinic}`,
    `Provider is ${ctx.provider}`,
  ],
  balance_inquiry: (_rng, ctx) => [
    `Patient asked about an outstanding balance of ${ctx.amount}`,
    `Clinic is ${ctx.clinic}`,
    `Statement date referenced was ${ctx.date}`,
    `Payer listed was ${ctx.payer}`,
  ],
  dispute_charge: (_rng, ctx) => [
    `Patient disputed a charge of ${ctx.amount}`,
    `Charge date was ${ctx.date}`,
    `Clinic is ${ctx.clinic}`,
    `Patient believes insurance should have covered part of it`,
  ],
  payment_plan: (_rng, ctx) => [
    `Patient asked to set up a payment plan for ${ctx.amount}`,
    `Clinic is ${ctx.clinic}`,
    `Balance is related to a visit on ${ctx.date}`,
    `Preferred contact is the patient phone on file`,
  ],
  itemized_statement: (_rng, ctx) => [
    `Patient requested an itemized statement for ${ctx.amount}`,
    `Visit date was ${ctx.date}`,
    `Clinic is ${ctx.clinic}`,
    `Statement should be sent to the patient`,
  ],
  insurance_not_applied: (_rng, ctx) => [
    `Patient says ${ctx.payer} was not applied to a ${ctx.amount} charge`,
    `Visit date was ${ctx.date}`,
    `Clinic is ${ctx.clinic}`,
    `Patient wants the claim reviewed or resubmitted`,
  ],
  referral_status: (rng, ctx) => [
    `Patient asked for status of a ${rng.pick(SPECIALTIES)} referral`,
    `Referring provider is ${ctx.provider}`,
    `Clinic is ${ctx.clinic}`,
    `Referral was submitted around ${ctx.date}`,
  ],
  new_referral_request: (rng, ctx) => [
    `Patient requested a new referral to ${rng.pick(SPECIALTIES)}`,
    `Primary provider is ${ctx.provider}`,
    `Clinic is ${ctx.clinic}`,
    `Preferred timing is after ${ctx.date}`,
  ],
  specialist_change: (rng, ctx) => [
    `Patient wants to change specialist for an existing referral`,
    `Current provider context is ${ctx.provider}`,
    `Clinic is ${ctx.clinic}`,
    `Reason involves scheduling difficulty after ${ctx.date}`,
  ],
  records_transfer: (_rng, ctx) => [
    `Patient requested medical records transfer`,
    `Receiving clinic or specialist is related to ${ctx.provider}`,
    `Clinic is ${ctx.clinic}`,
    `Records needed for a visit around ${ctx.date}`,
  ],
  referral_denied: (_rng, ctx) => [
    `Patient was told a referral was denied by ${ctx.payer}`,
    `Referring provider is ${ctx.provider}`,
    `Clinic is ${ctx.clinic}`,
    `Denial notice referenced date ${ctx.date}`,
  ],
  coverage_verification: (_rng, ctx) => [
    `Patient asked to verify coverage with ${ctx.payer}`,
    `Clinic is ${ctx.clinic}`,
    `Service in question is scheduled around ${ctx.date}`,
    `Provider is ${ctx.provider}`,
  ],
  update_insurance_info: (_rng, ctx) => [
    `Patient wants insurance on file updated to ${ctx.payer}`,
    `Clinic is ${ctx.clinic}`,
    `New coverage starts around ${ctx.date}`,
    `Member name matches the patient on file`,
  ],
  out_of_network_question: (_rng, ctx) => [
    `Patient asked whether a provider is out of network for ${ctx.payer}`,
    `Clinic is ${ctx.clinic}`,
    `Provider discussed was ${ctx.provider}`,
    `Visit being considered is around ${ctx.date}`,
  ],
  eob_explanation: (_rng, ctx) => [
    `Patient asked for help understanding an EOB from ${ctx.payer}`,
    `EOB shows patient responsibility of ${ctx.amount}`,
    `Service date was ${ctx.date}`,
    `Clinic is ${ctx.clinic}`,
  ],
  preauth_status: (_rng, ctx) => [
    `Patient asked about prior auth status with ${ctx.payer}`,
    `Related provider is ${ctx.provider}`,
    `Clinic is ${ctx.clinic}`,
    `Auth request dated around ${ctx.date}`,
  ],
};

function pharmacyFrom(ctx: FactBundle): string {
  return ctx.entities.find((e) => e.includes("Pharmacy") || e.includes("Rx") || e.includes("Drugstore"))
    ?? "Cornerstone Pharmacy";
}

export function buildFactBundle(subIntent: string, rng: SeededRng): FactBundle {
  faker.seed(rng.int(1, 1_000_000_000));
  const clinic = rng.pick(CLINICS);
  const payer = rng.pick(PAYERS);
  const medication = rng.pick(MEDS);
  const provider = doctorName(rng);
  const amount = money(rng);
  const date = weekday(rng);
  const pharmacy = pharmacyName(rng);

  const ctx: FactBundle = {
    key_facts: [],
    clinic,
    payer,
    medication,
    provider,
    amount,
    date,
    entities: [clinic, payer, medication, provider, amount, date, pharmacy],
  };

  const builder = builders[subIntent];
  if (!builder) {
    throw new Error(`No fact builder for sub_intent: ${subIntent}`);
  }

  let facts = builder(rng, ctx).filter((f) => f.trim().length > 0);
  while (facts.length < 3) {
    facts.push(`Clinic contact confirmed details at ${clinic}`);
  }
  if (facts.length > 6) {
    facts = facts.slice(0, 6);
  }
  // Optionally add 1 more contextual fact
  if (facts.length < 6 && rng.chance(0.4)) {
    facts.push(`Caller date of birth on file is ${faker.date.birthdate({ min: 1945, max: 2005, mode: "year" }).toISOString().slice(0, 10)}`);
  }

  ctx.key_facts = facts;
  ctx.entities = [clinic, payer, medication, provider, amount, date, pharmacy];
  return ctx;
}

export function secondaryIntentPool(
  primaryIntent: string,
  allIntents: string[],
  rng: SeededRng,
): string[] {
  const others = allIntents.filter((i) => i !== primaryIntent);
  const count = rng.chance(0.5) ? 1 : 2;
  return rng.sampleUnique(others, Math.min(count, others.length));
}
