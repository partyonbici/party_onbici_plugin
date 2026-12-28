---
name: city-cycling-scorecard
description: Explain or compare how good cities are for cycling with the City Cycling Index from Party Onbici, a score out of 100 worked out from open map data. Use when someone asks how bike-friendly a city is, wants cities compared or ranked for cycling, or asks what would improve cycling in a city.
---

# City cycling scorecards

Uses the Party Onbici connector. No account is needed.

## Steps

1. For one city, use `get_city_scorecard`. For two to five, use `compare_cities`. If a name matches several cities, ask
   which one.
2. Lead with the score out of 100, its band in words, and its rank if it has one.
3. Explain the score with the two or three measures that matter most: the highest, the lowest, and any that answer the
   question. Each has `measured`, what was found, and `what_raises_it`.
4. For a comparison, use a short table with one row per measure, then say in a sentence where the cities differ most.
5. Give the link to each scorecard, the date in `measured_on`, and the `credit` line.

## Read the figures correctly

- The index scores **what has been built**, not how many people ride. Never use it as a count of cyclists.
- Only some measures make up the score. `counts_towards_score` says which. If a scorecard does not have that field, they
  are **Coverage, Connectivity and Access**. The others, such as Amenities and Heat resilience, are shown beside the
  score and carry no weight. When someone asks what would raise the score, answer from the measures that count. You can
  still mention the others as separate findings, and say that they do not change the score.
- The measures that count do not count equally, and the scorecard does not give their weights. Say which have the most
  room to improve, not which one would raise the score most.
- A null score means it was not measured or not published. Give the reason in `no_score_because`. It is never zero, and
  you should not estimate one.
- `ranked_with` says whether the city is ranked among cities or among council areas. Those are separate lists.
- `compare_cities` returns `notes` when scorecards cannot be compared, for example because their `methodology_version`
  differs. Repeat the note, and do not call one city better than the other.
- `confidence` says how complete the open data is. Mention it when it is low.

If a city has no scorecard, say so. Do not fill the gap with a figure from somewhere else.

## For city officials

Someone who represents a city can ask for its portal with `get_city_report`: recommended actions, suggested places for
new bike paths, and what residents asked for. It needs them to sign in and to have been given access to that city. If it
is refused, say that access is granted by Party Onbici, and that they can ask for it on the website's contact page.
