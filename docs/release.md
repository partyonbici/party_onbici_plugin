# Releasing

Every platform is built from the same commit and has the version in `VERSION`: a new skill or tool raises the second
number, a correction the third.

## Before every release

- [ ] `python scripts/plugin.py catalogue` finds no difference from the live server
- [ ] `python scripts/plugin.py check` `ruff check scripts tests` and `python -m pytest tests -q --cov` pass
- [ ] Claude's validator passes: `claude plugin validate --profile directory --strict dist/claude` (2.1.305 or later)
- [ ] Real assistants were asked the scenarios with both packages, and each failure was read
- [ ] [The list for trying it by hand](manual-acceptance.md) was done in each app
- [ ] `CHANGELOG.md` has the date, and `platforms/chatgpt/plugin.json` has the release notes
- [ ] No icon was changed, added or removed. Claude's directory refuses an update that does
- [ ] Somebody who may release said yes

## GitHub

Every version people could get has a tag, such as `v1.1.1`, and a [release](https://github.com/partyonbici/party_onbici_plugin/releases)
with what `CHANGELOG.md` says about it. A version a directory refused has neither.

1. When the ZIP for OpenAI is uploaded, start the workflow **Release** from `main` with **published** off. It runs every
   check, tags that commit and makes a pre-release, so the tag is what the reviewers have.
2. When people can get the version, put its date in `CHANGELOG.md`, and turn the pre-release into the latest release:
   `gh release edit v1.2.0 --prerelease=false --latest`.

It refuses a version that has a tag already. A correction needs a new number. It publishes nothing to Claude or ChatGPT.

## Claude

Claude's directory follows the branch `claude-release` and publishes a push there by itself once its checks pass. So a push to `claude-release` **is** the
release.

1. `python scripts/plugin.py build`
2. In a checkout of `claude-release`, replace everything except `.git` and `.gitignore` with what is in `dist/claude`.
3. Commit it as `release: 1.2.0`, on top of what is there. Never rewrite the history of `claude-release`: the directory's icon
   address points at an old commit.
4. `python scripts/plugin.py release-check --ref claude-release` says whether the branch is the package, file for file.
5. Push, and look at the plugin's page in the directory afterwards.

## ChatGPT

1. `python scripts/plugin.py build --review <file>` writes `dist/party-onbici-chatgpt-<version>.zip`. The file holds OpenAI's
   review cases. It is not in this repository: ask whoever runs the server.
2. Upload it in OpenAI's dashboard as a new version of the **existing** plugin. Do not make a second one.
3. Only one version can be in review. While an earlier one is, wait for the answer, or cancel it and lose its place.
4. After it is approved, publish it there. It does not publish itself.

OpenAI has no way to follow a repository, and documents none to upload from a workflow, so steps 2 and 4 are done by hand.
A change to the server's tools needs no upload: OpenAI scans the published server every day.

## Going back

The skills are text, and the server does not depend on them. Going back loses no data, and nobody has to connect again.

- **Claude:** on `claude-release`, `git revert` the release commit, raise the third number in `.claude-plugin/plugin.json`, and push.
  The directory and people's apps take a higher version, not a lower one. Then do the same on `main`.
- **ChatGPT:** publish the earlier approved version in the dashboard. If 1.2.0 is still in review, cancel it.
- **A skill that does harm:** the connection can be switched off on the server for everyone at once, which stops every
  tool. Ask whoever runs the server.
