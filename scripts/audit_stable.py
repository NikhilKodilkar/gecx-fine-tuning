#!/usr/bin/env python3
"""Quality audit for GECX accepted records (no regex — string/function checks only).

Usage: python scripts/audit_stable.py <records.jsonl> [--out reports/issues.json]
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

try:
    from num2words import num2words
except ImportError:
    num2words = None

MON = [
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
]
ORD = [
    "", "first", "second", "third", "fourth", "fifth", "sixth", "seventh",
    "eighth", "ninth", "tenth", "eleventh", "twelfth", "thirteenth",
    "fourteenth", "fifteenth", "sixteenth", "seventeenth", "eighteenth",
    "nineteenth", "twentieth", "twenty-first", "twenty-second", "twenty-third",
    "twenty-fourth", "twenty-fifth", "twenty-sixth", "twenty-seventh",
    "twenty-eighth", "twenty-ninth", "thirtieth", "thirty-first",
]

CLINIC_WILL_CALL = [
    "we'll call", "we'll give you a call", "call you back", "call you once",
    "call you when", "call you with", "call you by", "call you within",
    "call you today", "call you tomorrow", "reach out to you", "contact you",
    "get back to you", "you'll get a call", "you'll get a callback",
    "you'll receive a call", "you'll hear back", "you'll hear from",
    "be in touch", "follow up with you", "callback list", "cancellation list",
    "will call", "will reach out", "will contact",
]
PATIENT_CALLS_BACK = [
    "call us back", "call back with", "call back once", "call back when",
    "call back after", "give us a call back", "call us once you",
    "call us when you", "once you have that", "once you have the",
    "once you have it", "when you have that", "bring the card",
    "bring your card", "bring the insurance", "bring your insurance",
]
GRUDGING = [
    "thanks, i guess", "thanks i guess", "whatever", "thanks for nothing",
    "ridiculous", "unbelievable", "just make sure", "this time",
    "not happy", "still frustrat",
]
WARM = [
    "thanks so much", "thank you so much", "really appreciate",
    "i appreciate", "perfect", "wonderful", "awesome", "great",
]


def contains_any(hay: str, needles: list[str]) -> bool:
    h = hay.lower()
    return any(n in h for n in needles)


def norm_words(h: str) -> str:
    h = h.replace("-", " ").replace(",", "")
    parts = []
    for w in h.split():
        if w in ("and", "a"):
            continue
        parts.append(w)
    out = " ".join(parts)
    return out.replace("one hundred", "hundred")


def has_iso_date(text: str) -> str | None:
    """Return first yyyy-mm-dd found by scanning, else None."""
    i = 0
    while i + 10 <= len(text):
        chunk = text[i : i + 10]
        if (
            len(chunk) == 10
            and chunk[4] == "-"
            and chunk[7] == "-"
            and chunk[0:4].isdigit()
            and chunk[5:7].isdigit()
            and chunk[8:10].isdigit()
        ):
            return chunk
        i += 1
    return None


def said(hay: str, v: object) -> bool:
    """True if value v is said in text hay, allowing spoken forms."""
    v_s = str(v)
    h = hay.lower()
    if v_s.lower() in h:
        return True

    # Money $123.45
    if v_s.startswith("$") and "." in v_s:
        dollars = v_s[1:].split(".", 1)[0]
        if dollars.isdigit() and dollars in h.replace(",", ""):
            return True
        if num2words and dollars.isdigit():
            spoken = " " + norm_words(num2words(int(dollars)).lower()) + " "
            return spoken in (" " + norm_words(h) + " ")
        return False

    # ISO date
    if len(v_s) == 10 and v_s[4] == "-" and v_s[7] == "-":
        y, mo_s, d_s = v_s.split("-")
        mo, d = int(mo_s), int(d_s)
        # numeric forms
        for sep in ("/", "-"):
            variants = [
                f"{mo}{sep}{d}{sep}{y}",
                f"{mo}{sep}{d}{sep}{y[2:]}",
            ]
            if mo < 10:
                variants.append(f"0{mo}{sep}{d}{sep}{y}")
            if any(v in h for v in variants):
                return True
        if MON[mo - 1] in h and (str(d) in h or ORD[d] in h):
            return True
        return False

    if v_s.lower().startswith("dr. "):
        return v_s[4:].lower() in h

    words = v_s.lower().split()
    if len(words) >= 3 and " ".join(words[:2]) in h:
        return True
    return False


def join_turns(turns: list[dict], who: str | None = None) -> str:
    parts = []
    for t in turns:
        if who is None or t.get("speaker") == who:
            parts.append(t.get("text", ""))
    return " ".join(parts).lower()


def last_n(turns: list[dict], n: int, who: str | None = None) -> list[str]:
    filtered = [t["text"] for t in turns if who is None or t.get("speaker") == who]
    return filtered[-n:]


def find_phones(text: str) -> list[tuple[str, str, str]]:
    """Scan for ###-###-#### style numbers without regex."""
    out = []
    i = 0
    digits = "0123456789"
    while i < len(text):
        if text[i] in digits:
            # try NNN-NNN-NNNN or NNN.NNN.NNNN or NNN NNN NNNN
            chunk = text[i : i + 12]
            if len(chunk) >= 12:
                a, b, c = chunk[0:3], chunk[4:7], chunk[8:12]
                sep1, sep2 = chunk[3], chunk[7]
                if (
                    a.isdigit()
                    and b.isdigit()
                    and c.isdigit()
                    and sep1 in "-. "
                    and sep2 in "-. "
                ):
                    out.append((a, b, c))
                    i += 12
                    continue
        i += 1
    return out


def find_ssn_like(text: str) -> bool:
    i = 0
    while i + 11 <= len(text):
        chunk = text[i : i + 11]
        if (
            chunk[0:3].isdigit()
            and chunk[3] == "-"
            and chunk[4:6].isdigit()
            and chunk[6] == "-"
            and chunk[7:11].isdigit()
        ):
            return True
        i += 1
    return False


def agent_name_from_first(turns: list[dict]) -> str | None:
    if not turns:
        return None
    first = turns[0].get("text", "")
    marker = "this is "
    low = first.lower()
    idx = low.find(marker)
    if idx < 0:
        return None
    rest = first[idx + len(marker) :].strip()
    if not rest:
        return None
    # first token
    name = []
    for ch in rest:
        if ch.isalpha():
            name.append(ch)
        else:
            break
    return "".join(name) or None


def audit(records: list[dict]) -> dict:
    out: dict[str, list] = defaultdict(list)
    for r in records:
        rid = r["id"]
        sc = r["scenario"]
        eo = r["expected_output"]
        T = r["transcript_clean"]
        agent_turns = [t["text"] for t in T if t.get("speaker") == "agent"]
        caller_turns = [t["text"] for t in T if t.get("speaker") != "agent"]
        agent_all = join_turns(T, "agent")
        agent_end = " ".join(last_n(T, 3, "agent")).lower()
        caller_end2 = " ".join(last_n(T, 2, "patient" if any(t.get("speaker") == "patient" for t in T) else None))
        # caller speaker may be patient only in this dataset
        caller_end2 = " ".join(caller_turns[-2:]).lower() if caller_turns else ""
        full = join_turns(T)
        summ = eo.get("summary", "")

        # C1 — warning only (statement-form clarify is allowed). Allowlist HC-2780.
        C1_ALLOWLIST = {"HC-2780"}
        if eo.get("next_step") == "clarify_with_patient":
            last_two_agent = agent_turns[-2:] if agent_turns else []
            if not any("?" in a for a in last_two_agent):
                if rid in C1_ALLOWLIST:
                    out["C1_clarify_no_question_allowlisted"].append(rid)
                else:
                    out["C1_clarify_no_question_warning"].append(rid)
                caller_tail = " ".join(caller_turns[-2:]).lower() if caller_turns else ""
                if (
                    contains_any(agent_end, PATIENT_CALLS_BACK)
                    or contains_any(caller_tail, PATIENT_CALLS_BACK)
                    or "i'll check" in caller_tail
                    or "ill check" in caller_tail
                    or "call back" in caller_tail
                ):
                    out["C1a_patient_calls_back_with_info"].append(rid)
                elif contains_any(agent_end, CLINIC_WILL_CALL):
                    out["C1b_clinic_will_call"].append(rid)
                else:
                    out["C1c_unclear"].append(rid)

        # Scenario vs expected_output sync
        if sc.get("required_next_step") != eo.get("next_step"):
            out["scenario_next_step_mismatch"].append(rid)
        if sc.get("caller_mood_end") != eo.get("sentiment"):
            out["scenario_sentiment_mismatch"].append(rid)
        if sc.get("outcome") != eo.get("outcome"):
            out["scenario_outcome_mismatch"].append(rid)

        # disposition_code must be PREFIX[intent] + "_" + outcome.upper()
        PREFIX = {
            "appointment_scheduling": "APPT",
            "prescription_refill": "RX",
            "billing": "BILL",
            "referral": "REF",
            "insurance": "INS",
        }
        intent = eo.get("intent")
        outcome = eo.get("outcome")
        if intent in PREFIX and isinstance(outcome, str):
            want = PREFIX[intent] + "_" + outcome.upper()
            if eo.get("disposition_code") != want:
                out["disposition_code_mismatch"].append(rid)

        # next_step_clear required
        if "next_step_clear" not in eo or not isinstance(eo.get("next_step_clear"), bool):
            out["missing_next_step_clear"].append(rid)
        elif eo.get("next_step_clear") is False:
            out["next_step_clear_false"].append(rid)

        # Quarantine must not appear in a "stable" audit input
        if (r.get("meta") or {}).get("quarantine") is True:
            out["quarantined_in_stable_file"].append(rid)

        # C2
        bad = []
        for k, v in (sc.get("constraints") or {}).items():
            if k == "target_turns" or v is None:
                continue
            vs = str(v)
            if vs.lower() in summ.lower() and not said(full, v):
                bad.append(f"{k}={vs}")
        if bad:
            out["C2_summary_value_not_in_call"].append(rid)
            out["_C2_detail"].append([rid, bad])

        # C3
        if eo.get("sentiment") != "negative" and contains_any(caller_end2, GRUDGING):
            out["C3a_grudging_end_not_negative"].append(rid)
        if (
            eo.get("sentiment") == "neutral"
            and contains_any(caller_end2, WARM)
            and not contains_any(caller_end2, GRUDGING)
        ):
            out["C3b_warm_end_labelled_neutral"].append(rid)
        if (
            eo.get("sentiment") == "negative"
            and contains_any(caller_end2, WARM)
            and not contains_any(caller_end2, GRUDGING)
        ):
            out["C3c_warm_end_labelled_negative"].append(rid)

        # C4
        if eo.get("outcome") == "callback_needed":
            patient_all = join_turns(T, "patient")
            if (
                not contains_any(agent_all, CLINIC_WILL_CALL)
                and "wait for the call" not in patient_all
                and "wait for a call" not in patient_all
                and "hear from you" not in patient_all
                and "hear from someone" not in patient_all
            ):
                out["C4a_callback_needed_no_callback_promised"].append(rid)
        if eo.get("next_step") == "none" and contains_any(agent_end, CLINIC_WILL_CALL):
            out["C4b_next_none_but_callback_promised"].append(rid)

        # C5
        for kf in sc.get("key_facts") or []:
            iso = has_iso_date(kf)
            if iso and not said(full, iso):
                out["C5_dob_fact_not_in_call"].append(rid)

        # C6
        for a, b, c in find_phones(full):
            if b != "555" and a != "555":
                out["C6_possible_real_phone"].append(rid)
        if find_ssn_like(full):
            out["C6_possible_ssn"].append(rid)

        out["_agent_name"].append([rid, agent_name_from_first(T)])

    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("jsonl")
    ap.add_argument("--out", default="reports/issues.json")
    args = ap.parse_args()

    path = Path(args.jsonl)
    recs = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    res = audit(recs)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(res, indent=1), encoding="utf-8")

    print(f"records: {len(recs)}")
    for k, v in sorted(res.items()):
        if not str(k).startswith("_"):
            print(f"{k:45s} {len(v)}")
    names = Counter(n for _, n in res["_agent_name"])
    print("agent names:", names.most_common(5))


if __name__ == "__main__":
    main()
