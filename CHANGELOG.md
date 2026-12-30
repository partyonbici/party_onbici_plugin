# Changes

Every platform has the same version from 1.2.0.

## 1.2.0 (not released)

### Added

- Eight skills for Claude and nine for ChatGPT. Both now have the same twelve, built from one source.
- Ways to use every tool of the server. New to both: changes since a date and daily briefings for cities and
  organisations, infrastructure trends and pilot progress. New to ChatGPT: conditions at a place.
- Rules every skill carries on private information, on asking before a change, and on not repeating a change when it is
  unclear whether it was made.

### Changed

- `cycling-insights` in ChatGPT is now four skills. `find-cycling-routes` and `organise-group-rides` do less each. See
  [moving to 1.2.0](docs/migration-1.2.0.md).
- An empty winner in a comparison is no longer always called a tie. It can mean that a figure is not known.
- `main` is the source. `claude-release` is built from it, and Claude's directory follows that branch.

### Not changed

- The plugin's name, connection, sign-in, permissions and icons on both platforms.

## 1.1.1 (Claude, 28 December 2026)

- Took a web address out of the scorecard skill.

## 1.1.0

- ChatGPT: first package, with three skills.
- Claude: conditions at a place, and city officials.
