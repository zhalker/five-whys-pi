/**
 * five-whys language selector.
 *
 * The package exposes the `five-whys` skill; this extension only persists which
 * language its reports are written in and tells the model which assets and
 * which validator invocation that language means.
 */

import { getAgentDir, type ExtensionAPI } from "@earendil-works/pi-coding-agent";
import type { AutocompleteItem } from "@earendil-works/pi-tui";
import {
	COMMAND_VALUES,
	DEFAULT_LANGUAGE,
	commandCompletions,
	hasFiveWhysSkill,
	languageSection,
	parseCommandArgs,
	readLanguage,
	writeLanguage,
} from "../src/language.js";

const SECTION_KEY = "five-whys-language";
const COMMAND_NAME = "five-whys:lang";

export default function fiveWhysLanguage(pi: ExtensionAPI) {
	const agentDir = getAgentDir();

	pi.registerCommand(COMMAND_NAME, {
		description:
			"Choose the language of five-whys reports (en, es) or show the current one",
		getArgumentCompletions: (prefix: string): AutocompleteItem[] | null =>
			commandCompletions(prefix),
		handler: async (args: string, ctx) => {
			const parsed = parseCommandArgs(args);
			if (parsed.action === "status") {
				const current = readLanguage(agentDir);
				ctx.ui.notify(
					`five-whys report language: ${current} (default ${DEFAULT_LANGUAGE})`,
					"info",
				);
				return;
			}
			if (parsed.action === "invalid") {
				ctx.ui.notify(
					`Unsupported value "${parsed.value}". Use ${COMMAND_VALUES.join(", ")}.`,
					"warning",
				);
				return;
			}
			try {
				writeLanguage(agentDir, parsed.language);
				ctx.ui.notify(`five-whys report language set to ${parsed.language}`, "info");
			} catch (error) {
				const reason = error instanceof Error ? error.message : String(error);
				ctx.ui.notify(`Could not save the five-whys report language: ${reason}`, "error");
			}
		},
	});

	// Only while the skill is loaded: a session that never uses five-whys pays
	// nothing for this section.
	pi.on("before_agent_start", async (event) => {
		const options = event?.systemPromptOptions;
		if (!options || !hasFiveWhysSkill(options.skills)) return;
		options.sections = {
			...(options.sections ?? {}),
			[SECTION_KEY]: languageSection(readLanguage(agentDir)),
		};
	});
}
