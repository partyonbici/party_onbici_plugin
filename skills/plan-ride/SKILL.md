---
name: plan-ride
description: Plan a cycling route through places the rider names, check its distance, climb, bike paths and weather, then save it as a route or a group ride on Party Onbici. Use when someone wants to plan a bike ride, compare cycling routes, save a cycling route, or organise a group ride for others to join.
---

# Plan a ride

Uses the Party Onbici connector. Planning needs no account and saves nothing. Saving needs the person to sign in.

## Steps

1. **Plan first** with `plan_ride`. Pass the start, the stops in riding order and the destination. Use `for: "route"`
   for a route to keep, or `for: "party"` for a group ride. Include a city or suburb with each place, or pass
   `near_lat` and `near_lon`.
2. **Settle what is open.** `ambiguous` lists places that could be several things: show the options and let the person
   choose. `missing` lists details still needed. Ask for them together, in one message. If they only want to see a plan,
   a missing name or privacy does not matter.
3. **Show the plan:** distance, riding time, climb, and share on bike paths. The riding time has no breaks in it.
4. **Compare if it helps.** When they are choosing between ways to go, use `compare_routes` with two to four routes. It
   names the shortest, the flattest, the one with the most bike paths and the quietest. An empty answer means they are
   about the same.
5. **Save only when asked,** using the coordinates that `plan_ride` returned:
   - `create_route` keeps a route with no date
   - `create_party` makes a group ride with a date and a start time
   - `create_recurring_party` makes one that repeats every week. It also needs `arrival_time`
6. **Give the link** to what was saved.

## Who can see it

Always ask, and explain the choices. Never pick one for the person.

| Choice | Who sees it |
|---|---|
| `public` | Everyone |
| `unlisted` | Anyone with the link |
| `private` | For a group ride, people the organiser approves. For a route, only its maker |
| `organisation` | Members of one organisation. Group rides only. Get its uid from `list_my_organisations` |

If a stop looks like somebody's home and they choose `public`, point it out and offer a nearby corner or station instead.

A ride can be made more closed later with `update_party`, but opened up only on its own page.

## Weather

`get_route_weather` works on a saved route or a group ride, not on a plan, and from 48 hours before the start. For a
saved route, also give the date and `departure_time`. If the ride is further away, say when to ask again.

## On the way

`get_cycling_facilities` finds bike parking, repair stands, drinking water and toilets near a position, up to 5 km away.

## Inviting people

`invite_to_party` sends emails straight away, in the person's name, and they cannot be recalled. Read the addresses back
and wait for a yes before you use it.
