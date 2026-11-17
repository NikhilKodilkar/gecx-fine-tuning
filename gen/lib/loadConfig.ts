import fs from "node:fs";
import YAML from "yaml";
import { rootJoin } from "./paths.js";
import type { AppConfig, Taxonomy } from "./types.js";

export function loadConfig(): AppConfig {
  const raw = fs.readFileSync(rootJoin("config.yaml"), "utf8");
  return YAML.parse(raw) as AppConfig;
}

export function loadTaxonomy(): Taxonomy {
  const raw = fs.readFileSync(rootJoin("taxonomy.yaml"), "utf8");
  return YAML.parse(raw) as Taxonomy;
}

export function loadAsrConfusions(): Record<string, unknown> {
  const raw = fs.readFileSync(rootJoin("data", "asr_confusions.yaml"), "utf8");
  return YAML.parse(raw) as Record<string, unknown>;
}
