# Moving to 1.2.0

**People who use the plugin have nothing to do.** They stay connected, keep the same permissions, and ask in the same
words. Nothing about the server, the sign-in or their account changes.

The names below matter only to somebody who typed a skill's name or wrote it in a document.

## Claude

| In 1.1.1 | In 1.2.0 |
|---|---|
| `find-group-ride` | The same name. Leaving a ride and first rides are new |
| `plan-ride` | The same name, for new routes. Comparing saved routes is in `find-cycling-routes`, weather in `check-cycling-conditions`, and group rides and invitations in `organise-group-rides` |
| `plan-bike-bus` | The same name. Riding to work from different homes is in `plan-shared-commute` |
| `city-cycling-scorecard` | The same name, for public scores. City officials have `city-cycling-briefing` |
| | New: `curate-route-collection`, `review-my-cycling`, `organisation-cycling-report` |

## ChatGPT

| In 1.1.0 | In 1.2.0 |
|---|---|
| `find-cycling-routes` | The same name, for routes. Group rides are in `find-group-ride`, collections and files in `curate-route-collection`, and weather in `check-cycling-conditions` |
| `organise-group-rides` | The same name, for a person's own rides. New routes are in `plan-ride`, bike buses in `plan-bike-bus`, shared commutes in `plan-shared-commute`, and joining and leaving in `find-group-ride` |
| `cycling-insights` | **Gone.** It is now `review-my-cycling`, `city-cycling-scorecard`, `city-cycling-briefing` and `organisation-cycling-report` |

Nothing a skill could do in the earlier versions was dropped. `skills/index.json` says what each one replaces.
