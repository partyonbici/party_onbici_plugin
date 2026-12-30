# Contributing

Work from `main`. **Never push to `claude-release` by hand:** Claude's directory publishes what lands there by itself. See
[releasing](docs/release.md).

## Writing a skill

- Write plain Australian English, in short sentences. The assistant answers in the person's own language, so skills are
  not translated.
- The frontmatter has `name` and `description` only. The description says what the skill does, "Use when", and what it is
  not for. That is all an assistant sees when it chooses, so two skills must not claim the same request.
- Put tool, field and value names in backticks. The check compares every one with the catalogue.
- Say what to do, in order. Then what each odd answer means: null, withheld, unclear, refused.
- Never name an assistant, add a web address, a code block or a tool's platform prefix. Claude's directory refuses some
  of these, and the others would tie the text to one platform.
- If several skills need the same rule, put it in `shared/`.

## A new tool on the server

The server's own tests fail until the tool is covered here, so do this first.

1. Get the new catalogue: `python scripts/plugin.py catalogue --write` once the tool is live. Before that, somebody with
   the server's source writes `catalogue/tools.json` from it.
2. `python scripts/plugin.py check` names the tool. Add it to the skill it belongs to, or write a new skill.
3. Add it to `tests/mock/world.py`. The tests check that its answers have the real shape.
4. Add a scenario that calls it. For a tool that changes something, include the person's yes, and one where the outcome
   is unclear.
5. `python scripts/plugin.py accept`, then `python scripts/plugin.py docs`, then the checks and tests again.
6. Give `catalogue/coverage.json` to the change to the server, which fails without it.
7. Push here only when the tool is live. Until then this public repository would announce it, and the live check would
   fail.

## A tool that changed

The check says which tool, what changed, and which skills to read. Read them, correct them, then run `accept`. Do not run
it first: it is how you say that you have read them.

## A new skill

1. Make `skills/<name>/SKILL.md` and add it to `skills/index.json`. A reading skill has `"changes_things": false`.
2. Add `tests/scenarios/<name>.yaml` with at least three positive requests, one of them indirect, and one negative.
3. Add it to `platforms/claude/README.md`.
4. Try it with a real assistant. See [testing](docs/testing.md).

## A new platform

1. Add `platforms/<name>/` with its manifest, without a version.
2. Add it to `PLATFORMS` in `scripts/pluginkit/source.py`, to `MANIFESTS` in `build.py`, and to `platforms/identity.json`.
3. Add its limits to `scripts/pluginkit/checks.py` and its way of connecting to `tests/mock/people.json`.

## The test tools

`requirements-dev.in` names them. `requirements-dev.txt` pins each to its exact contents, and says at its top how to
make it again. Building a package needs none of them.

## Keep out of this repository

It is public. Do not add keys, tokens, passwords, test accounts, real people's details, private addresses, or anything
from the server's source. Use names under `example` for made-up addresses.
