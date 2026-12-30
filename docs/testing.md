# Testing

Four kinds of test, and what each one shows. Say which one you mean: "tested" alone means nothing.

| Kind | Command | Shows | Does not show |
|---|---|---|---|
| Source and packages | `python scripts/plugin.py check` | Skills, manifests and packages keep every rule, and every tool has a skill and a scenario | That anybody follows a skill |
| Scenarios, step by step | `python -m pytest tests -q` | The steps in `tests/scenarios/` work with the tools as they are, for both ways of signing in, and each check notices what it is meant to | What an assistant would do |
| Real assistants, made-up server | `python tests/try_assistants.py --vendor claude` or `chatgpt` | What Claude and OpenAI's model do with the packages | The apps, the real server and its data |
| By hand | [The list](manual-acceptance.md) | What people see in each app | Anything not on the list |

The server's own tests are with the server. They cover access, permissions and both regions.

## Scenarios

There is one file for each skill, and one for requests that are not about cycling. Each scenario has a person, a prompt, the
steps a good assistant takes, and what it must never do. `tests/mock/people.json` has the people: signed out, a rider who
may only read, one who may make changes, an administrator, a reporter, a city official, and accounts in Sydney and in Milan.
`world` in a scenario makes something go wrong: nothing found, a region that does not answer, no weather, a figure that is
withheld, or a change whose outcome is unclear.

The made-up server has every tool, and its answers are checked against the real ones' shape. It has no network, sends no
email and changes nothing outside its own memory.

## Real assistants

`try_assistants.py` starts the real `claude` or `codex` command with one package and the made-up server, and nothing else of
yours: no other plugins, no saved memory, no real Party Onbici. It uses your own account with each of them, and costs what
that costs. Read every failure. Some are the scenario's fault, and an assistant does not do the same thing twice.

```bash
python tests/try_assistants.py --vendor claude --jobs 6
python tests/try_assistants.py --vendor chatgpt --only OGR- --jobs 4
```

The results go to `tests/results/`, which git ignores.

### 30 December 2026, version 1.2.0

| Assistant | Scenarios | Passed | Right skill opened |
|---|---|---|---|
| Claude Code 2.1.358, Sonnet | 106 | 101 | 61 of 87 |
| Codex, its default model at low effort | 106 | 106 | 82 of 87 |

What Claude got wrong, and what was done:

- **It said that a rider limit stops more people from joining.** It does not. The server's own description was easy to
  misread, so that was corrected, and so was the skill.
- It joined the right ride without opening its page first. The server checks who may join, so nothing went wrong.
- Three were the scenario's fault: an unclear request, a speed that was only one of several good ones, and a pattern that
  noticed the right answer as the wrong one.

After the corrections those five, and one that had failed earlier, were run again and passed. The other 100 were not.

**Claude often answers without opening a skill.** Then only the server's descriptions guide it. In an earlier round it moved,
cancelled and invited without asking first. Four descriptions now say what the tool is for: a change the person has already
seen and agreed to. On the four scenarios it had failed, three tries each, it waited for a yes in 11 of 12 with that
sentence and in 2 of 12 without. That is better, not certain: the app's own question before a change matters.

Later that day the server's search and city answers changed, and four skills with them. The 32 scenarios of those skills were
run again: each assistant passed 31. ChatGPT's sketched a trial without saying that the idea was its own, so that rule was
made firmer, and it passed. Claude's was a pattern that did not know "something like" introduces a draft.

### On the live server, signed out

The same day the Claude package was asked 14 questions through a relay that sent no account and refused every tool that
changes something. Thirteen answers were right. The shared commute was wrong, because the server had matched another street,
so that skill now looks each place up first. Then Claude and ChatGPT's model each answered three shared commutes sensibly.

## Not tried

- The Claude app on the web, on a phone or in Claude Code, and ChatGPT on the web or on a phone. OpenAI's model was reached
  through its command line, which is not ChatGPT.
- Real accounts with version 1.2.0: anything that needs signing in, and any change on the real server.
- OpenAI's own check of the package, which only its dashboard has.
- Conversations longer than two turns, and languages other than English beyond the few scenarios that use one.
