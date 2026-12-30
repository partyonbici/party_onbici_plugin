# Party Onbici plugin: source

Ride bikes together. This branch, `main`, is where the [Party Onbici](https://www.partyonbici.com/) plugin for
AI assistants is written. One set of skills is built into a package for each platform.

**To use the plugin,** you do not need this branch. See [how to connect an assistant](https://www.partyonbici.com/mcp/).

| Branch | What it holds |
|---|---|
| `main` | The source: skills, platform files, checks, tests and documents |
| `claude-release` | The built Claude package, and nothing else. Claude's directory reads it, and publishes what is pushed there |

## Platforms

| Platform | Package |
|---|---|
| Claude | `dist/claude`, which becomes `claude-release` |
| ChatGPT | `dist/party-onbici-chatgpt-<version>.zip` |

Where people can get each of them is on [our page about assistants](https://www.partyonbici.com/mcp/).

Other assistants can connect to the same server without a plugin. The skills name no assistant, so another platform needs
only a folder in `platforms/` and a line in `scripts/pluginkit`.

## The parts

| Path | What it is |
|---|---|
| `skills/<name>/SKILL.md` | The twelve skills. The only place their text is written |
| `skills/index.json` | What each skill is for, whether it may change anything, and what it replaces |
| `shared/*.md` | Rules several skills carry, such as asking before a change. `{{shared/name}}` puts one in |
| `platforms/<name>/` | What only that platform needs: its manifest, connection, icons and README |
| `platforms/identity.json` | Names, addresses, sign-in and icons that have to stay the same |
| `catalogue/tools.json` | The server's tools, as it lists them to anybody |
| `catalogue/contract.lock.json` | The same without the wording, as it was when the skills were last read against it |
| `tests/scenarios/*.yaml` | Requests, what should happen, and what must not |
| `tests/mock/` | A made-up Party Onbici. No test reaches the real one |
| `VERSION` | The version of every package |

## Build and check

Python 3.12 or later. Building needs nothing else. Checking needs `requirements-dev.txt`.

```bash
python -m pip install -r requirements-dev.txt
python scripts/plugin.py check
ruff check scripts tests
python -m pytest tests -q --cov
python scripts/plugin.py build
```

`check` stops on a skill that names a tool or field that does not exist, a tool that no skill or scenario covers, a
change in what a tool takes or does, a reading skill that could change something, a manifest or icon that differs from
what the directories know, anything private, and documents that are out of date.

`python scripts/plugin.py catalogue` compares the tools with the live server. It asks for the public list, without an
account.

## Read more

- [Contributing](CONTRIBUTING.md): adding a tool, a skill or a platform
- [Tool coverage](docs/coverage.md): every tool, its permission, its skills and its scenarios
- [Examples](docs/examples.md): conversations for riders, schools, workplaces and cities
- [Testing](docs/testing.md): what each kind of test shows, and what it does not
- [Trying it by hand](docs/manual-acceptance.md)
- [Moving to 1.2.0](docs/migration-1.2.0.md)
- [Releasing and going back](docs/release.md)
- [Changes](CHANGELOG.md)

## Licence

The files here are under the [MIT licence](LICENSE). It gives no right to use the Party Onbici name or logo for another
product. To report a security problem, [contact us](https://www.partyonbici.com/contact/) and do not open an issue.
