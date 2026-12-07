import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";

import {
	COMMAND_VALUES,
	DEFAULT_LANGUAGE,
	commandCompletions,
	hasFiveWhysSkill,
	isLanguage,
	languageSection,
	parseCommandArgs,
	readLanguage,
	settingsPath,
	writeLanguage,
} from "../src/language.js";

function scratch() {
	return mkdtempSync(join(tmpdir(), "five-whys-lang-"));
}

test("the default language is English", () => {
	assert.equal(DEFAULT_LANGUAGE, "en");
	assert.equal(isLanguage("en"), true);
	assert.equal(isLanguage("es"), true);
	assert.equal(isLanguage("fr"), false);
	assert.equal(isLanguage(undefined), false);
});

test("no argument and status ask for the current language", () => {
	assert.deepEqual(parseCommandArgs(""), { action: "status" });
	assert.deepEqual(parseCommandArgs(undefined), { action: "status" });
	assert.deepEqual(parseCommandArgs("status"), { action: "status" });
	assert.deepEqual(parseCommandArgs("  STATUS  "), { action: "status" });
});

test("en and es set the language, case and padding included", () => {
	assert.deepEqual(parseCommandArgs("en"), { action: "set", language: "en" });
	assert.deepEqual(parseCommandArgs("es"), { action: "set", language: "es" });
	assert.deepEqual(parseCommandArgs(" ES "), { action: "set", language: "es" });
});

test("an unsupported value is rejected with its trimmed original text", () => {
	assert.deepEqual(parseCommandArgs("fr"), { action: "invalid", value: "fr" });
	assert.deepEqual(parseCommandArgs(" espanol "), { action: "invalid", value: "espanol" });
	assert.deepEqual(parseCommandArgs("english"), { action: "invalid", value: "english" });
});

test("a missing settings file resolves to the default language", () => {
	assert.equal(readLanguage(scratch()), "en");
});

test("an unreadable settings file resolves to the default language", () => {
	const dir = scratch();
	const file = settingsPath(dir);
	mkdirSync(dirname(file), { recursive: true });
	writeFileSync(file, "{ not json", "utf8");
	assert.equal(readLanguage(dir), "en");
});

test("an unknown stored language resolves to the default language", () => {
	const dir = scratch();
	const file = settingsPath(dir);
	mkdirSync(dirname(file), { recursive: true });
	writeFileSync(file, JSON.stringify({ language: "fr" }), "utf8");
	assert.equal(readLanguage(dir), "en");
});

test("writing the language persists it and survives a reload", () => {
	const dir = scratch();
	const file = writeLanguage(dir, "es");
	assert.equal(file, settingsPath(dir));
	assert.equal(readLanguage(dir), "es");
	assert.deepEqual(JSON.parse(readFileSync(file, "utf8")), { language: "es" });
	writeLanguage(dir, "en");
	assert.equal(readLanguage(dir), "en");
});

test("writing an unsupported language throws and keeps the stored value", () => {
	const dir = scratch();
	writeLanguage(dir, "es");
	assert.throws(() => writeLanguage(dir, "fr"), TypeError);
	assert.equal(readLanguage(dir), "es");
});

test("the prompt section names the assets and the validator of the active language", () => {
	const english = languageSection("en");
	assert.match(english, /assets\/report-template\.md/);
	assert.match(english, /assets\/report-contract\.md/);
	assert.match(english, /--lang en/);
	assert.match(english, /\[PROVEN\]/);

	const spanish = languageSection("es");
	assert.match(spanish, /assets\/report-template\.md/);
	assert.match(spanish, /assets\/report-contract\.md/);
	assert.match(spanish, /Report language section/);
	assert.match(spanish, /--lang es/);
	assert.match(spanish, /\[DEMOSTRADO\]/);
});

test("an unknown language falls back to the English section", () => {
	assert.equal(languageSection("fr"), languageSection("en"));
	assert.equal(languageSection(undefined), languageSection("en"));
});

test("the command offers its possible values while typing", () => {
	assert.equal(COMMAND_VALUES.length, 3);
	assert.deepEqual(commandCompletions(""), [
		{ value: "en", label: "en" },
		{ value: "es", label: "es" },
		{ value: "status", label: "status" },
	]);
	assert.deepEqual(commandCompletions("e"), [
		{ value: "en", label: "en" },
		{ value: "es", label: "es" },
	]);
	assert.deepEqual(commandCompletions("es"), [{ value: "es", label: "es" }]);
	assert.deepEqual(commandCompletions("s"), [{ value: "status", label: "status" }]);
	assert.deepEqual(commandCompletions(" EN "), [{ value: "en", label: "en" }]);
	assert.equal(commandCompletions("fr"), null);
	assert.equal(commandCompletions(undefined).length, 3);
});

test("the loaded skill list is recognised whatever its shape", () => {
	assert.equal(hasFiveWhysSkill(["five-whys", "other"]), true);
	assert.equal(hasFiveWhysSkill([{ name: "five-whys", path: "/x/y" }]), true);
	assert.equal(hasFiveWhysSkill([{ path: "/skills/five-whys/SKILL.md" }]), true);
	assert.equal(hasFiveWhysSkill({ "five-whys": { description: "x" } }), true);
	assert.equal(hasFiveWhysSkill(["gentle-ai", "codegraph-workflow"]), false);
	assert.equal(hasFiveWhysSkill([]), false);
	assert.equal(hasFiveWhysSkill(undefined), false);
	assert.equal(hasFiveWhysSkill(null), false);
});
