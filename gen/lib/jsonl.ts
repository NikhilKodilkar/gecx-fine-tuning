import fs from "node:fs";
import path from "node:path";

export function ensureDirFor(filePath: string): void {
  const dir = path.dirname(filePath);
  fs.mkdirSync(dir, { recursive: true });
}

export function writeJsonl<T>(filePath: string, rows: readonly T[]): void {
  ensureDirFor(filePath);
  const body = rows.map((row) => JSON.stringify(row)).join("\n") + (rows.length ? "\n" : "");
  // Write via a sibling temp file then rename so a locked/partial target cannot leave a corrupt file.
  const tmpPath = `${filePath}.${process.pid}.tmp`;
  fs.writeFileSync(tmpPath, body, "utf8");
  fs.renameSync(tmpPath, filePath);
}

export function appendJsonl<T>(filePath: string, row: T): void {
  ensureDirFor(filePath);
  fs.appendFileSync(filePath, JSON.stringify(row) + "\n", "utf8");
}

export function readJsonl<T>(filePath: string): T[] {
  if (!fs.existsSync(filePath)) {
    return [];
  }
  const text = fs.readFileSync(filePath, "utf8");
  const lines = text.split("\n");
  const out: T[] = [];
  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    out.push(JSON.parse(trimmed) as T);
  }
  return out;
}

export function existingIdsFromJsonl(filePath: string): Set<string> {
  const rows = readJsonl<{ id?: string }>(filePath);
  const ids = new Set<string>();
  for (const row of rows) {
    if (row.id) ids.add(row.id);
  }
  return ids;
}
