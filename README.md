# five-whys-pi

Pi package that exposes the [`five-whys`](skills/five-whys/SKILL.md) skill and stores the language of the reports it generates.

Two things ship together:

- **The skill.** A branched 5-Whys root-cause method with one normative contract in English, a report template and a deterministic validator that accepts reports in English or in Spanish.
- **A small extension.** It persists the report language and tells the model which assets and which validator invocation that language means.

## Install

Install from npm:

```bash
pi install npm:@zhalker/five-whys-pi
```

Update installed Pi packages with:

```bash
pi update --extensions
```

Alternatively, install from Git with `pi install git:github.com/zhalker/five-whys-pi` or from a local checkout with `pi install ./five_whys_pi`. A local package loads directly from its path.

To switch an existing installation to npm, first run `pi list` to find its source and scope. For a local path source, use its absolute installed path when removing it. If `pi list` does not show that path because the checkout is missing, resolve the listed source relative to the settings directory (`.pi` for project settings). If you customized which resources load with `pi config`, record those selections first: removing the old source removes its filters. Remove a user-scoped source with `pi remove <source>`, or a project-scoped source with `pi remove <source> --local`. Then install the npm package, restore your resource selections with `pi config` if needed, and restart Pi or use `/reload`.

## Choose the report language

```text
/five-whys:lang            # show the current language (same as /five-whys:lang status)
/five-whys:lang en         # reports in English (default)
/five-whys:lang es         # reports in Spanish
```

- The preference is stored in `~/.pi/agent/five-whys/config.json` as `{"language": "en"}` and survives sessions.
- A missing, unreadable or invalid file resolves to `en` and never breaks a session.
- An unsupported value is rejected with a warning and leaves the stored preference untouched.
- While the skill is loaded, the extension adds one short prompt section naming the active language, its vocabulary and the `--lang` value to validate with. A session that never loads the skill gets nothing extra.

## The skill itself

```text
skills/five-whys/
├── SKILL.md
├── assets/
│   ├── report-contract.md     normative contract (R1-R15) + vocabulary of both languages
│   └── report-template.md     report skeleton
├── scripts/validate_report.py deterministic validator
└── tests/validator/           fixtures and tests for both report languages
```

Validate a report:

```bash
python -I skills/five-whys/scripts/validate_report.py <report.md>
python -I skills/five-whys/scripts/validate_report.py <report.md> --lang es
```

The language is detected from the first line (`# Five whys:` or `# Porqués:`) and can be forced with `--lang`. The rules are the same in both languages; findings are emitted in the language of the report, and a report that mixes vocabularies is an R1 error. Exit codes: `0` no ERROR, `1` some ERROR, `2` usage error.

## Tests

```bash
npm test
```

That runs the extension tests (`node --test`) and the validator suite (`python -I`), which covers both languages: valid fixtures, every rule group, cross-language rejection and the filled templates.

## Notes

- The extension never applies countermeasures and never writes reports: it only stores a preference and describes it in the prompt.
- If a loose copy of the skill is also installed under `~/.agents/skills/five-whys`, Pi keeps the first skill discovered and warns about the name collision. Keep one of them.

## License

MIT. See [LICENSE](LICENSE).
