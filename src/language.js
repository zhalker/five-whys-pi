// Language preference for five-whys reports.
//
// Plain ESM with no dependencies: the extension imports it directly and the
// tests run it with `node --test`, so the package needs no build step.

import { mkdirSync, readFileSync, renameSync, unlinkSync, writeFileSync } from "node:fs";
import { randomUUID } from "node:crypto";
import { dirname, join } from "node:path";

export const LANGUAGES = ["en", "es"];
export const DEFAULT_LANGUAGE = "en";
export const SETTINGS_DIR = "five-whys";
export const SETTINGS_FILE = "config.json";

const SECTION_TEXT = {
	en: [
		"five-whys report language: English.",
		"When the five-whys skill is used, write the report from `assets/report-template.md`",
		"following `assets/report-contract.md`, with the certainty labels `[PROVEN]`,",
		"`[INFERRED/DEDUCED]` and `[HYPOTHESIS]`, and validate it with",
		"`python -I <skill-dir>/scripts/validate_report.py <report> --lang en`.",
	].join(" "),
	es: [
		"five-whys report language: Spanish.",
		"When the five-whys skill is used, write the report in Spanish from `assets/report-template.md`",
		"following `assets/report-contract.md` and the Spanish vocabulary of its Report language section,",
		"with the certainty labels `[DEMOSTRADO]`,",
		"`[INFERIDO/DEDUCIDO]` and `[HIPÓTESIS]`, and validate it with",
		"`python -I <skill-dir>/scripts/validate_report.py <report> --lang es`.",
	].join(" "),
};

export function isLanguage(value) {
	return value === "en" || value === "es";
}

export function settingsPath(agentDir) {
	return join(agentDir, SETTINGS_DIR, SETTINGS_FILE);
}

/**
 * Read the persisted report language. A missing, unreadable or invalid file
 * resolves to the default and never throws: a broken settings file must not
 * break a session.
 */
export function readLanguage(agentDir) {
	try {
		const parsed = JSON.parse(readFileSync(settingsPath(agentDir), "utf8"));
		return isLanguage(parsed?.language) ? parsed.language : DEFAULT_LANGUAGE;
	} catch {
		return DEFAULT_LANGUAGE;
	}
}

/** Persist the report language, creating the settings directory when needed. */
export function writeLanguage(agentDir, language) {
	if (!isLanguage(language)) {
		throw new TypeError(`Unsupported report language: ${String(language)}`);
	}
	const file = settingsPath(agentDir);
	mkdirSync(dirname(file), { recursive: true });
	const temporary = `${file}.${randomUUID()}.tmp`;
	writeFileSync(temporary, `${JSON.stringify({ language }, null, 2)}\n`, "utf8");
	try {
		renameSync(temporary, file);
	} catch (error) {
		try {
			unlinkSync(temporary);
		} catch {
			// the temporary file is already gone: nothing to clean up
		}
		throw error;
	}
	return file;
}

/**
 * Parse the command argument.
 *
 * "" and "status" ask for the current language, "en"/"es" set it, and anything
 * else is rejected without touching the stored preference.
 */
export function parseCommandArgs(args) {
	const value = String(args ?? "").trim().toLowerCase();
	if (value === "" || value === "status") return { action: "status" };
	if (isLanguage(value)) return { action: "set", language: value };
	return { action: "invalid", value: String(args ?? "").trim() };
}

export const COMMAND_VALUES = [...LANGUAGES, "status"];

/**
 * Argument completions for the language command: one entry per accepted value,
 * filtered by what has been typed. Returns null when nothing matches, which is
 * the host's "no suggestions" signal.
 */
export function commandCompletions(prefix) {
	const text = String(prefix ?? "").trim().toLowerCase();
	const items = COMMAND_VALUES.filter((value) => value.startsWith(text)).map((value) => ({
		value,
		label: value,
	}));
	return items.length > 0 ? items : null;
}

/** The prompt section injected while the five-whys skill is loaded. */
export function languageSection(language) {
	const resolved = isLanguage(language) ? language : DEFAULT_LANGUAGE;
	return SECTION_TEXT[resolved];
}

/**
 * Whether the loaded skills include five-whys. The shape of the skill list is
 * host-owned, so strings, objects with a name/path and plain maps are accepted.
 */
export function hasFiveWhysSkill(skills) {
	const wanted = "five-whys";
	if (!skills) return false;
	const matches = (entry) => {
		if (typeof entry === "string") return entry.includes(wanted);
		if (entry && typeof entry === "object") {
			return [entry.name, entry.id, entry.path, entry.location].some(
				(value) => typeof value === "string" && value.includes(wanted),
			);
		}
		return false;
	};
	if (Array.isArray(skills)) return skills.some(matches);
	if (typeof skills === "object") return Object.keys(skills).some((key) => key.includes(wanted));
	return false;
}
