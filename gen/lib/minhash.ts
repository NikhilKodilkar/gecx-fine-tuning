import { SeededRng } from "./rng.js";

function tokenize(text: string): string[] {
  const lower = text.toLowerCase();
  const parts: string[] = [];
  let buf = "";
  for (const ch of lower) {
    const isAlphaNum =
      (ch >= "a" && ch <= "z") || (ch >= "0" && ch <= "9");
    if (isAlphaNum) {
      buf += ch;
    } else if (buf) {
      parts.push(buf);
      buf = "";
    }
  }
  if (buf) parts.push(buf);
  return parts;
}

function shingles(tokens: string[], size = 3): Set<string> {
  const out = new Set<string>();
  if (tokens.length < size) {
    out.add(tokens.join(" "));
    return out;
  }
  for (let i = 0; i <= tokens.length - size; i += 1) {
    out.add(tokens.slice(i, i + size).join(" "));
  }
  return out;
}

function hashStr(s: string, seed: number): number {
  let h = seed >>> 0;
  for (let i = 0; i < s.length; i += 1) {
    h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  }
  return h >>> 0;
}

export function minhashSignature(text: string, numHashes = 64): number[] {
  const set = shingles(tokenize(text));
  const sig: number[] = [];
  for (let i = 0; i < numHashes; i += 1) {
    let min = 0xffffffff;
    for (const sh of set) {
      const hv = hashStr(sh, 10007 + i * 997);
      if (hv < min) min = hv;
    }
    sig.push(min);
  }
  return sig;
}

export function jaccardFromSignatures(a: number[], b: number[]): number {
  let match = 0;
  const n = Math.min(a.length, b.length);
  for (let i = 0; i < n; i += 1) {
    if (a[i] === b[i]) match += 1;
  }
  return n === 0 ? 0 : match / n;
}

export function transcriptText(
  turns: Array<{ speaker: string; text: string }>,
): string {
  return turns.map((t) => `${t.speaker}:${t.text}`).join(" ");
}

export function dedupeByMinhash<T extends { id: string; transcript: Array<{ speaker: string; text: string }> }>(
  rows: T[],
  threshold = 0.8,
): { kept: T[]; dropped: string[] } {
  const kept: T[] = [];
  const sigs: number[][] = [];
  const dropped: string[] = [];

  for (const row of rows) {
    const sig = minhashSignature(transcriptText(row.transcript));
    let dup = false;
    for (let i = 0; i < sigs.length; i += 1) {
      if (jaccardFromSignatures(sig, sigs[i]!) > threshold) {
        dup = true;
        break;
      }
    }
    if (dup) {
      dropped.push(row.id);
    } else {
      kept.push(row);
      sigs.push(sig);
    }
  }
  return { kept, dropped };
}

export function seededShuffle<T>(items: T[], seed: number): T[] {
  const rng = new SeededRng(seed);
  return rng.shuffle(items);
}
