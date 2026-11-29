"""Generate Phase 7 role-play call cards (scenario types only; invented names/DOBs)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pub" / "roleplay" / "cards"

# (id, intent, difficulty, situation, facts[list], how_ends)
CARDS: list[tuple[str, str, str, str, list[str], str]] = [
    # --- appointment_scheduling (10) ---
    (
        "RP-001",
        "appointment_scheduling",
        "easy",
        "Caller wants to book a routine annual physical with their PCP.",
        [
            "Caller: Maya Chen; DOB 03/14/1988",
            "PCP on file: Dr. Helen Park at Riverside Family Clinic",
            "Preferred days: Tuesday or Thursday mornings",
            "Has commercial insurance already on file",
        ],
        "Agent books a Thursday 9:30 AM slot in two weeks and says a confirmation will be sent.",
    ),
    (
        "RP-002",
        "appointment_scheduling",
        "easy",
        "Caller needs to reschedule an existing follow-up that conflicts with work.",
        [
            "Caller: Jordan Ellis; DOB 11/02/1975",
            "Existing appointment: next Monday 2:00 PM with Dr. Samir Patel",
            "Reason: unexpected work travel",
            "Okay with any afternoon the following week",
        ],
        "Agent cancels Monday and rebooks for the following Wednesday at 3:15 PM; confirmation to be sent.",
    ),
    (
        "RP-003",
        "appointment_scheduling",
        "easy",
        "New patient calls to schedule a first visit for a general checkup.",
        [
            "Caller: Priya Nair; DOB 07/22/1994",
            "No prior visits at this clinic",
            "Wants a weekday after 4 PM",
            "Self-pay for first visit until employer insurance activates next month",
        ],
        "Agent schedules a new-patient slot Friday 4:30 PM and explains intake forms to complete before the visit.",
    ),
    (
        "RP-004",
        "appointment_scheduling",
        "medium",
        "Caller wants same-week sick visit for a persistent cough; limited open slots.",
        [
            "Caller: Luis Ortega; DOB 01/09/1969",
            "Symptoms mentioned: dry cough for 8 days, no fever today",
            "Only open slot this week is Friday 11:00 AM with a nurse practitioner",
            "Caller prefers their usual MD but will take NP if sooner",
        ],
        "Agent books Friday NP visit and notes caller may request MD follow-up if needed.",
    ),
    (
        "RP-005",
        "appointment_scheduling",
        "medium",
        "Parent scheduling a pediatric well-child visit and asking about vaccine records.",
        [
            "Caller (parent): Dana Brooks speaking for child Avery Brooks; DOB 05/18/2019",
            "Clinic: Lakeside Pediatrics",
            "Needs 5-year well visit before school forms are due",
            "Unsure whether last MMR dose is documented",
        ],
        "Agent books the well visit; agent will have chart reviewed for vaccines and call back if records are incomplete.",
    ),
    (
        "RP-006",
        "appointment_scheduling",
        "medium",
        "Caller wants to cancel a procedure consult and get on a waitlist for an earlier slot later.",
        [
            "Caller: Noah Kim; DOB 12/30/1981",
            "Current booking: colonoscopy consult in 6 weeks with Dr. Anita Rao",
            "Wants earlier if any cancellation opens",
            "Must arrange ride support so mornings only",
        ],
        "Agent cancels the far-out slot, places caller on morning cancellation list, and confirms clinic will call when a slot opens.",
    ),
    (
        "RP-007",
        "appointment_scheduling",
        "hard",
        "Caller is upset after being double-booked last visit and demands a specific provider and time.",
        [
            "Caller: Regina Walsh; DOB 04/05/1957",
            "Insists on Dr. Marcus Lee only",
            "Dr. Lee has no openings for 5 weeks; other MDs available sooner",
            "Caller threatens to leave the practice if not accommodated",
        ],
        "Agent cannot invent a slot; offers soonest Dr. Lee opening plus interim NP slot; call ends with callback when a cancellation appears, or caller will decide later.",
    ),
    (
        "RP-008",
        "appointment_scheduling",
        "hard",
        "Caller needs an urgent post-op wound check but chart shows discharge instructions say ER if certain symptoms.",
        [
            "Caller: Ethan Brooks; DOB 09/16/1990",
            "Surgery 4 days ago at affiliated hospital",
            "Reports increasing redness around incision",
            "Clinic same-day slots full; triage protocol may require nurse escalation",
        ],
        "Agent routes to nurse triage; if nurse unavailable, schedules callback and advises ER per discharge criteria if worsening — call should end escalated or with nurse handoff.",
    ),
    (
        "RP-009",
        "appointment_scheduling",
        "hard",
        "Two family members need appointments; only one shared ride and overlapping preferred times.",
        [
            "Caller: Fatima Hassan booking for herself (DOB 02/11/1978) and spouse Omar Hassan (DOB 08/03/1976)",
            "Both need annuals with different PCPs in same building",
            "Only free day is next Wednesday afternoon",
            "Must finish both within a 2-hour window",
        ],
        "Agent finds back-to-back slots Wednesday or explains if impossible and offers closest alternative pair; confirmation pending caller acceptance.",
    ),
    (
        "RP-010",
        "appointment_scheduling",
        "easy",
        "Caller confirms an existing telehealth appointment and asks how to join.",
        [
            "Caller: Claire Nguyen; DOB 06/27/1985",
            "Telehealth with Dr. Park tomorrow 10:00 AM",
            "Needs link/instructions",
            "Will use phone video",
        ],
        "Agent confirms the appointment time and explains how the join link/SMS will be sent; call resolved.",
    ),
    # --- prescription_refill (10) ---
    (
        "RP-011",
        "prescription_refill",
        "easy",
        "Routine refill request for a chronic blood pressure medication.",
        [
            "Caller: Harold Singh; DOB 10/12/1955",
            "Medication: lisinopril 10 mg daily",
            "Pharmacy: Greenleaf Pharmacy on Oak Street",
            "Last refill about 30 days ago; no side-effect complaints",
        ],
        "Agent sends refill request to pharmacy / queues for provider sign-off as per protocol; caller told to expect pharmacy ready notice.",
    ),
    (
        "RP-012",
        "prescription_refill",
        "easy",
        "Caller needs inhaler refill before a weekend trip.",
        [
            "Caller: Sofia Alvarez; DOB 03/03/1998",
            "Medication: albuterol inhaler",
            "Traveling Saturday morning",
            "Preferred pharmacy: Mail-order already set, but wants local pickup today if possible",
        ],
        "Agent processes rush local-pharmacy refill if allowed, or explains timeline and alternative pharmacy option.",
    ),
    (
        "RP-013",
        "prescription_refill",
        "easy",
        "Caller asks whether a 90-day supply can replace 30-day fills.",
        [
            "Caller: Ben Carter; DOB 05/21/1972",
            "Medication: atorvastatin 20 mg",
            "Insurance often covers 90-day mail order",
            "No recent dose changes",
        ],
        "Agent notes request for 90-day conversion and will send to provider/pharmacy workflow; confirmation callback or pharmacy notice expected.",
    ),
    (
        "RP-014",
        "prescription_refill",
        "medium",
        "Refill due but caller reports a new rash since last increase in dose.",
        [
            "Caller: Amara Okonkwo; DOB 12/01/1983",
            "Medication: sertraline; dose increased 2 weeks ago",
            "New itchy rash on arms",
            "Wants refill anyway for tomorrow",
        ],
        "Agent should not rubber-stamp; route to nurse/provider review before refill; callback expected.",
    ),
    (
        "RP-015",
        "prescription_refill",
        "medium",
        "Controlled substance refill request outside early-fill window.",
        [
            "Caller: Derek Holt; DOB 07/19/1964",
            "Medication: hydrocodone/acetaminophen as prescribed after dental surgery last month — still has pain",
            "Early refill by 8 days",
            "Clinic policy requires provider review for early controlled fills",
        ],
        "Agent explains policy, queues provider review, and sets expectation for callback — not an automatic send.",
    ),
    (
        "RP-016",
        "prescription_refill",
        "medium",
        "Caller changed pharmacies and needs all chronic meds transferred/refilled.",
        [
            "Caller: Naomi Feldman; DOB 01/28/1950",
            "Meds: metformin 500 mg BID and amlodipine 5 mg daily",
            "New pharmacy: Harbor Drugs downtown",
            "Old pharmacy was closing this week",
        ],
        "Agent updates pharmacy on file and submits refill/transfer requests for listed meds.",
    ),
    (
        "RP-017",
        "prescription_refill",
        "hard",
        "Caller insists the pharmacy says the clinic never received the refill request; frustrated tone.",
        [
            "Caller: Victor Lang; DOB 09/09/1979",
            "Medication: levothyroxine 75 mcg",
            "Pharmacy claims request missing for 5 days",
            "Caller has 2 days of tablets left",
        ],
        "Agent verifies chart/e-Rx status, resends if needed, and gives a clear timeline; may escalate if system issue.",
    ),
    (
        "RP-018",
        "prescription_refill",
        "hard",
        "Caller wants a medication not previously prescribed at this clinic after watching an online ad.",
        [
            "Caller: Paige Monroe; DOB 04/17/1991",
            "Requesting a brand-name weight-loss injectable by name from an ad",
            "No prior prescription on file here",
            "BMI/clinical details not discussed yet",
        ],
        "Agent explains new Rx needs provider visit/review; offer scheduling rather than sending an unauthorized Rx.",
    ),
    (
        "RP-019",
        "prescription_refill",
        "hard",
        "Pediatric liquid antibiotic refill; dosing confusion between caregiver and bottle label.",
        [
            "Caller (caregiver): Chris Patel for child Mia Patel; DOB 02/14/2021",
            "Antibiotic liquid prescribed 3 days ago for ear infection",
            "Bottle almost empty sooner than expected; possible dosing mix-up",
            "Child still has fever tonight",
        ],
        "Agent routes to nurse/provider urgently; may advise after-hours/ER guidance per protocol; refill not automatic.",
    ),
    (
        "RP-020",
        "prescription_refill",
        "easy",
        "Caller confirms a mail-order refill already in process and only needs status.",
        [
            "Caller: Ellen Zhao; DOB 11/23/1960",
            "Medication: omeprazole 20 mg",
            "Mail-order shipment marked processing yesterday in patient portal",
            "Just wants verbal confirmation",
        ],
        "Agent confirms request is in process / pharmacy side; no new action unless something is stuck.",
    ),
    # --- billing (10) ---
    (
        "RP-021",
        "billing",
        "easy",
        "Caller wants an itemized statement for a recent office visit.",
        [
            "Caller: Marcus Webb; DOB 08/08/1970",
            "Visit date: last Tuesday with Dr. Park",
            "Statement should go to email on file",
            "No dispute yet — needs for FSA",
        ],
        "Agent queues itemized statement to be sent; call resolved with send_itemized_statement.",
    ),
    (
        "RP-022",
        "billing",
        "easy",
        "Caller ready to pay a small outstanding balance by card over the phone.",
        [
            "Caller: Hannah Brooks; DOB 05/05/1993",
            "Balance quoted on portal: $47.50 for lab draw copay",
            "Wants to pay today",
            "Needs receipt emailed",
        ],
        "Agent collects payment per clinic process (or transfers to billing desk) and confirms receipt will be emailed; resolved.",
    ),
    (
        "RP-023",
        "billing",
        "easy",
        "Caller asks whether a payment plan is available for a larger balance.",
        [
            "Caller: Omar Haddad; DOB 02/02/1966",
            "Balance about $620 after insurance for imaging",
            "Can pay roughly $100/month",
            "No prior payment plan",
        ],
        "Agent explains plan options and starts setup or routes to billing specialist; payment plan next step.",
    ),
    (
        "RP-024",
        "billing",
        "medium",
        "Caller believes they were charged an office visit that should have been preventive.",
        [
            "Caller: Lisa Tran; DOB 09/30/1982",
            "Date of service: annual physical last month",
            "EOB shows patient responsibility $140 for 'established visit'",
            "Caller says only preventive topics were discussed",
        ],
        "Agent opens a billing review/dispute workflow and explains timeline for claim recheck.",
    ),
    (
        "RP-025",
        "billing",
        "medium",
        "Duplicate charge suspected for the same lab on two statements.",
        [
            "Caller: Greg Fontana; DOB 12/12/1958",
            "Lab: basic metabolic panel on 10/03",
            "Two line items same amount two weeks apart",
            "Insurance paid one; patient billed for second",
        ],
        "Agent documents dispute and will investigate duplicate billing; callback when findings ready.",
    ),
    (
        "RP-026",
        "billing",
        "medium",
        "Caller received a collections notice but thought a payment plan was active.",
        [
            "Caller: Keisha Robinson; DOB 06/16/1977",
            "Original balance related to ER follow-up at clinic",
            "Says they set up a plan in August",
            "Collections letter dated this week for full amount",
        ],
        "Agent escalates to billing supervisor / verifies plan status; may need callback with written confirmation.",
    ),
    (
        "RP-027",
        "billing",
        "hard",
        "Caller is angry about a surprise facility fee and demands immediate zeroing of the bill.",
        [
            "Caller: Anthony Ruiz; DOB 01/15/1987",
            "Fee described as 'facility charge' $285 alongside specialist visit",
            "Caller says front desk never mentioned it",
            "Threatens social media / board complaint",
        ],
        "Agent stays calm, does not invent a waiver, opens review/dispute, and may escalate; no false promise that bill is wiped today.",
    ),
    (
        "RP-028",
        "billing",
        "hard",
        "Divorce situation: caller says ex-spouse should be billed; account still in caller's name.",
        [
            "Caller: Morgan Blake; DOB 03/29/1974",
            "Charges for child's visit last month",
            "Custody/financial agreement allegedly puts medical costs on other parent",
            "Clinic can only discuss account with authorized party",
        ],
        "Agent explains account policy, what documentation is needed, and next steps without giving PHI about other parties improperly.",
    ),
    (
        "RP-029",
        "billing",
        "hard",
        "Caller claims paid in cash at desk but balance still shows unpaid.",
        [
            "Caller: Yasmin Farouk; DOB 10/04/1995",
            "Paid $95 cash two days ago for urgent care visit",
            "No receipt in hand; desk staff name not remembered",
            "Portal still shows due",
        ],
        "Agent investigates payment posting; may need callback after ledger check; do not invent a receipt number.",
    ),
    (
        "RP-030",
        "billing",
        "easy",
        "Caller only needs the billing department phone hours and mailing address for a check payment.",
        [
            "Caller: Peter Cohn; DOB 07/07/1949",
            "Wants to mail a check for $112",
            "Needs remittance address and what to write on memo line (account/MRN)",
            "No dispute",
        ],
        "Agent provides billing mail instructions from policy and confirms what identifiers to include; resolved.",
    ),
    # --- referral (10) ---
    (
        "RP-031",
        "referral",
        "easy",
        "Caller follows up on a dermatology referral status.",
        [
            "Caller: Nina Volkov; DOB 04/22/1980",
            "PCP: Dr. Helen Park ordered derm referral last week for a new mole",
            "Preferred specialist network: in-network only",
            "No appointment booked yet",
        ],
        "Agent checks referral status and either confirms it was sent or queues send; may offer specialist office follow-up next step.",
    ),
    (
        "RP-032",
        "referral",
        "easy",
        "Caller needs a copy of an already-approved referral for physical therapy.",
        [
            "Caller: Sam Okada; DOB 11/11/1968",
            "PT referral approved for shoulder strain",
            "PT clinic asks for faxed authorization",
            "Fax number will be provided by caller",
        ],
        "Agent arranges fax/resend of referral docs once fax number confirmed.",
    ),
    (
        "RP-033",
        "referral",
        "easy",
        "Caller asks how long a cardiology referral usually takes to process.",
        [
            "Caller: Ruth Alvarez; DOB 02/18/1952",
            "Referral ordered yesterday after abnormal EKG mention",
            "Anxious but stable; no chest pain on the call",
            "Wants timeline expectations",
        ],
        "Agent explains typical processing time and what caller will receive; may schedule callback when authorization posts.",
    ),
    (
        "RP-034",
        "referral",
        "medium",
        "Referral denied as out-of-network; caller wants alternatives.",
        [
            "Caller: Ian Foster; DOB 08/25/1973",
            "Ortho referral to a specific surgeon denied by payer",
            "Surgeon was caller's preference from a friend",
            "Willing to see in-network ortho if referred",
        ],
        "Agent coordinates updated referral to in-network options and/or documents need for records to new office.",
    ),
    (
        "RP-035",
        "referral",
        "medium",
        "Caller says specialist never received the referral and visit is tomorrow.",
        [
            "Caller: Camille Ng; DOB 06/06/1989",
            "GI consult tomorrow 9 AM",
            "Specialist front desk says no referral on file",
            "PCP ordered it 10 days ago per caller",
        ],
        "Agent verifies and urgently resends referral; follow up with specialist office same day.",
    ),
    (
        "RP-036",
        "referral",
        "medium",
        "Caller needs referral plus recent imaging records sent together.",
        [
            "Caller: Theo Martins; DOB 01/01/1961",
            "Neurosurgery referral for chronic back pain",
            "MRI done at outside imaging center last month",
            "Specialist requires MRI before scheduling",
        ],
        "Agent requests medical records from imaging center and confirms referral packet contents; patient may need to sign release.",
    ),
    (
        "RP-037",
        "referral",
        "hard",
        "Urgent oncology second-opinion referral; incomplete pathology details on call.",
        [
            "Caller: Helen Cho; DOB 05/13/1959",
            "Recent biopsy mentioned; caller unsure of exact diagnosis wording",
            "Wants second opinion at academic center",
            "First oncology visit already scheduled elsewhere next week",
        ],
        "Agent escalates to care coordinator/nurse; gathers what is known; does not invent diagnosis; next step may be records + specialist follow-up.",
    ),
    (
        "RP-038",
        "referral",
        "hard",
        "Caller demands same-day specialist appointment the clinic cannot schedule directly.",
        [
            "Caller: Brendan Shaw; DOB 09/27/1984",
            "Wants ENT same day for severe ear pain",
            "Clinic only issues referrals; specialist books their own schedule",
            "Pain high; caller may need urgent care guidance",
        ],
        "Agent clarifies referral vs scheduling roles; may escalate clinically and advise urgent care/ER if red flags; no fake same-day specialist slot.",
    ),
    (
        "RP-039",
        "referral",
        "hard",
        "Cross-state move: caller needs referral continuity to a new region.",
        [
            "Caller: Aisha Rahman; DOB 12/20/1992",
            "Moving in 3 weeks; needs rheumatology continuity",
            "Current biologic therapy managed here",
            "New address will be in another state",
        ],
        "Agent explains what can be transferred (records, referral letter) and what patient must arrange with new clinicians/insurer.",
    ),
    (
        "RP-040",
        "referral",
        "easy",
        "Caller confirms a behavioral health referral was sent and only needs the specialist phone number on file.",
        [
            "Caller: Jules Romero; DOB 03/08/1997",
            "Referral to counseling already marked sent in portal",
            "Needs the clinic phone listed on the referral",
            "No clinical questions",
        ],
        "Agent provides the contact on the referral record if available; resolved.",
    ),
    # --- insurance (10) ---
    (
        "RP-041",
        "insurance",
        "easy",
        "Caller updated to a new employer plan and wants the card on file updated.",
        [
            "Caller: Tara Singh; DOB 07/15/1986",
            "New payer name: Northbridge Health PPO (fictional)",
            "Member ID: NB-4421987 (fake)",
            "Effective date: first of this month",
        ],
        "Agent updates insurance on file and confirms effective date captured.",
    ),
    (
        "RP-042",
        "insurance",
        "easy",
        "Caller asks whether a planned procedure is likely covered; wants verification initiated.",
        [
            "Caller: Owen Blake; DOB 10/10/1971",
            "Procedure discussed: outpatient knee injection",
            "Payer on file: Summit Care HMO (fictional)",
            "No prior auth number yet",
        ],
        "Agent starts coverage verification with payer; callback with findings.",
    ),
    (
        "RP-043",
        "insurance",
        "easy",
        "Caller needs the clinic's NPI/tax ID for their insurer claim form.",
        [
            "Caller: Mei Lin; DOB 04/04/1963",
            "Submitting a claim herself for an out-of-area visit",
            "Needs billing identifiers the clinic publishes for claims",
            "No PHI beyond identity verification",
        ],
        "Agent provides published billing identifiers per policy; resolved.",
    ),
    (
        "RP-044",
        "insurance",
        "medium",
        "Prior authorization for a specialty medication is pending; caller wants status.",
        [
            "Caller: Carla Mendes; DOB 02/28/1979",
            "Medication requiring PA: a specialty injectable (name said on call)",
            "Submitted ~2 weeks ago",
            "Pharmacy says waiting on clinic/payer",
        ],
        "Intent treated as insurance (preauth). Agent checks PA status and either updates caller or escalates follow-up with payer.",
    ),
    (
        "RP-045",
        "insurance",
        "medium",
        "Claim denied for 'timely filing'; caller asks clinic to resubmit.",
        [
            "Caller: Robert Hale; DOB 11/05/1954",
            "Date of service ~4 months ago",
            "Denial reason on EOB: timely filing",
            "Caller has the denial letter reference number (fake) CLM-88921",
        ],
        "Agent opens resubmit/appeal workflow with billing/insurance team; callback with outcome.",
    ),
    (
        "RP-046",
        "insurance",
        "medium",
        "Coordination of benefits: caller has two plans and wrong one was billed first.",
        [
            "Caller: Denise Park; DOB 06/21/1967",
            "Primary should be spouse's plan (fictional: Oakvale PPO)",
            "Clinic billed caller's plan first",
            "Secondary never received claim",
        ],
        "Agent updates COB order on file and initiates corrected billing/verification with payers.",
    ),
    (
        "RP-047",
        "insurance",
        "hard",
        "Caller says insurer told them the clinic is out of network, but marketing said otherwise.",
        [
            "Caller: Felipe Costa; DOB 09/01/1988",
            "Payer: Horizon Link EPO (fictional)",
            "Caller scheduled based on website 'in-network' badge",
            "Wants clinic to fix network status or write off balance",
        ],
        "Agent verifies network status with payer, documents discrepancy, does not invent network status; may escalate.",
    ),
    (
        "RP-048",
        "insurance",
        "hard",
        "Medicaid managed-care plan changed mid-month; services may need new auth.",
        [
            "Caller: Angela Whitfield; DOB 12/08/1990",
            "Plan change effective mid-cycle",
            "Upcoming specialist visit in 5 days",
            "Caller unsure which member ID is active",
        ],
        "Agent updates insurance info if provided, verifies coverage/auth needs, and may require patient to call insurer for active ID details.",
    ),
    (
        "RP-049",
        "insurance",
        "hard",
        "International visitor with travel insurance asking if clinic can bill a foreign insurer directly.",
        [
            "Caller: Henrik Larsen; DOB 03/19/1982",
            "Visiting from abroad for 2 weeks",
            "Has travel policy PDF; payer not in clinic clearinghouse list",
            "Needs possible self-pay and reimbursement letter",
        ],
        "Agent explains billing limitations, self-pay options, and what documentation clinic can provide; patient may need to contact insurer.",
    ),
    (
        "RP-050",
        "insurance",
        "easy",
        "Caller confirms dependent was added to plan and asks clinic to note the dependent for future visits.",
        [
            "Caller: Parent Jordan Lee for child Riley Lee; DOB 08/14/2016",
            "Dependent added to parent's fictional plan Silverline Plus",
            "Member ID shared on call",
            "Next visit is a vaccine appointment next month",
        ],
        "Agent updates insurance on the child's file; resolved.",
    ),
    # Extra 10 to reach 60 with balanced intents (10 each already = 50). Need 10 more: 2 per intent.
    (
        "RP-051",
        "appointment_scheduling",
        "medium",
        "Caller wants a Saturday clinic appointment if available; otherwise earliest Monday.",
        [
            "Caller: Gabrielle Stone; DOB 05/30/1976",
            "Reason: medication review visit",
            "Saturday clinic offered twice monthly",
            "Works weekdays 8–6",
        ],
        "Agent books Saturday if open, else earliest Monday evening; confirmation to be sent.",
    ),
    (
        "RP-052",
        "appointment_scheduling",
        "hard",
        "Interpreter needed for appointment booking; limited Spanish-speaking slots.",
        [
            "Caller: Rosa Delgado; DOB 01/24/1951",
            "Prefers Spanish interpreter in-person",
            "Needs diabetes follow-up with Dr. Patel",
            "Only free mornings next week",
        ],
        "Agent finds slot that includes interpreter availability or schedules callback when interpreter calendar confirms.",
    ),
    (
        "RP-053",
        "prescription_refill",
        "medium",
        "Eye drop refill; bottle name unclear and caller reads partial label.",
        [
            "Caller: Walter Price; DOB 07/02/1947",
            "Partial name heard: something ending with '-prost' for glaucoma",
            "Pharmacy: County Rx",
            "Last bottle finished yesterday",
        ],
        "Agent clarifies medication from chart (not inventing), then processes refill or asks one missing detail if chart ambiguous.",
    ),
    (
        "RP-054",
        "prescription_refill",
        "hard",
        "Caller reports lost opioids after travel and requests replacement early.",
        [
            "Caller: Michelle Orth; DOB 10/29/1969",
            "Medication: oxycodone as prescribed for post-surgical pain",
            "Bottle lost at airport per caller",
            "Police report not filed",
        ],
        "Agent follows controlled-substance policy: no automatic replace; provider review / possible report requirements; callback.",
    ),
    (
        "RP-055",
        "billing",
        "medium",
        "Caller wants charity-care application guidance for a large balance.",
        [
            "Caller: Andre Wilkins; DOB 03/11/1980",
            "Balance roughly $1,400 after insurance",
            "Recently reduced hours at work",
            "Asks what documents are needed",
        ],
        "Agent explains financial-assistance process and what to submit; may set billing callback.",
    ),
    (
        "RP-056",
        "billing",
        "hard",
        "Employer disputed a work-comp related visit billed to personal insurance.",
        [
            "Caller: Natalie Crowe; DOB 09/12/1994",
            "Visit after workplace ankle injury",
            "Employer says it should be workers' comp",
            "Personal insurer denied as work-related",
        ],
        "Agent documents issue and routes to billing/work-comp specialist; patient may need to contact employer/carrier with claim number.",
    ),
    (
        "RP-057",
        "referral",
        "medium",
        "Caller needs a referral extension because specialist booking is months out.",
        [
            "Caller: Quentin Blake; DOB 02/05/1970",
            "Existing endocrinology referral expires in 2 weeks",
            "Earliest specialist slot is in 3 months",
            "Needs extension letter",
        ],
        "Agent queues referral extension/update with PCP and confirms when sent.",
    ),
    (
        "RP-058",
        "referral",
        "easy",
        "Caller only needs to change preferred specialist on a pending referral.",
        [
            "Caller: Irene Soto; DOB 06/03/1985",
            "Pending derm referral currently to Clinic A",
            "Wants Clinic B closer to home (in-network)",
            "No appointment yet",
        ],
        "Agent updates referral destination and resends; follow up with new specialist office as needed.",
    ),
    (
        "RP-059",
        "insurance",
        "medium",
        "Caller starting Medicare Advantage next month wants clinic to verify participation.",
        [
            "Caller: Dorothy Quinn; DOB 04/18/1948",
            "New plan: Lakeshore Medicare Advantage (fictional)",
            "Effective first of next month",
            "Wants confirmation clinic accepts it before switching PCP",
        ],
        "Agent verifies plan participation / initiates payer check; callback with confirmation.",
    ),
    (
        "RP-060",
        "insurance",
        "hard",
        "Prior auth denied; caller wants peer-to-peer and is highly frustrated.",
        [
            "Caller: Steven Craig; DOB 08/22/1962",
            "Denied PA for MRI of lumbar spine",
            "Has had physical therapy 6 weeks per caller",
            "Demands doctor call insurer today",
        ],
        "Agent documents denial, escalates for provider peer-to-peer if available, sets realistic timing; no fake approval.",
    ),
]


def render(card: tuple[str, str, str, str, list[str], str]) -> str:
    cid, intent, difficulty, situation, facts, how_ends = card
    fact_lines = "\n".join(f"{i}. {f}" for i, f in enumerate(facts, start=1))
    return (
        f"# Role-play card {cid}\n\n"
        f"- **Intent:** `{intent}`\n"
        f"- **Difficulty:** {difficulty}\n"
        f"- **Situation:** {situation}\n\n"
        f"## Facts (use on the call; do not invent extras)\n\n"
        f"{fact_lines}\n\n"
        f"## How the call should end\n\n"
        f"{how_ends}\n\n"
        f"## Notes for actors\n\n"
        f"- Improvised wording only — do not read a scripted transcript.\n"
        f"- All names and DOBs are fictional.\n"
        f"- Keep PHI-like details consistent with the facts above.\n"
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    intents = {}
    diffs = {}
    for card in CARDS:
        cid = card[0]
        path = OUT / f"{cid}.md"
        path.write_text(render(card), encoding="utf-8")
        intents[card[1]] = intents.get(card[1], 0) + 1
        diffs[card[2]] = diffs.get(card[2], 0) + 1
    index_lines = [
        "# Role-play cards index (60)\n",
        "",
        "Scenario types only. Invented names and DOBs. No dataset transcripts.\n",
        "",
        "| ID | Intent | Difficulty | File |",
        "|---|---|---|---|",
    ]
    for card in CARDS:
        cid, intent, difficulty = card[0], card[1], card[2]
        index_lines.append(f"| {cid} | `{intent}` | {difficulty} | [{cid}.md](./{cid}.md) |")
    index_lines.append("")
    index_lines.append("## Counts\n")
    for k in sorted(intents):
        index_lines.append(f"- `{k}`: {intents[k]}")
    index_lines.append("")
    for k in sorted(diffs):
        index_lines.append(f"- difficulty `{k}`: {diffs[k]}")
    index_lines.append("")
    (OUT / "INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(CARDS)} cards to {OUT}")
    print("Per intent:", intents)
    print("Per difficulty:", diffs)


if __name__ == "__main__":
    main()
