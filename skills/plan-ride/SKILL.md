---
name: plan-ride
description: Plan a new cycling route through places the rider names, from A to B, with stops, or as a loop, check its distance, climb and bike paths, compare it with other ways, and save it as a route with no date. Use when someone wants to work out how to cycle somewhere, map a ride with a stop on the way, make a loop, choose between two ways, or save a course. Read it before saving a route, because the person has to choose who can see it. Not for a dated ride other people join.
---

# Plan a ride

Uses the Party Onbici tools. Planning and comparing need no account and save nothing. Saving, and using a saved place such
as "home", need one.

## Good requests for this skill

- "Plan a ride from the office to the beach with a coffee stop."
- "Make me a 30 km loop from Parramatta along the river."
- "Is it better to go over the bridge or round the bay?"
- "How would I get from my place to the pool by bike?"

If they want others to join on a day, that is organising a group ride. If they want a route somebody already made, that is
finding one.

## What you need

- **Needed:** a start and a destination, in words. For a loop, the start and at least one place to go through.
- **Needed to save:** a name, and who can see it.
- **Helpful:** stops in the order they want them, and what matters most: short, flat, quiet or on bike paths.

## Steps

1. **Plan** with `plan_ride` and `for` set to `route`. Give the start, the stops in riding order and the destination. Add
   the city or suburb to each place, or pass `near_lat` and `near_lon`. At most 10 stops can be given by name.
2. **Settle what is open.** `ambiguous` lists places that could be several things: show the options and let the person
   choose. `missing` lists details still needed. Ask for them together, in one message. If they only want to see a plan, a
   missing name or privacy does not matter.
3. **Check every place that came back,** even when only one was found.
4. **Show the plan:** the stops, distance, riding time, climb and share on bike paths. The riding time has no breaks in
   it.
5. **Compare other ways** with `compare_routes` when they are choosing. Plan each way first, then pass two to four sets of
   stops with a `name` for each. An empty winner can mean a tie or a missing value, so look at the figures before you say
   which.
6. **Save only when asked,** with `create_route` and the coordinates that `plan_ride` returned.

A loop starts and ends at the same place and needs a stop between. A length such as "30 km" cannot be asked for: plan it,
read the distance, and move a stop if it is too long or short.

{{shared/places}}

## Who can see it

Ask before you save, and explain the choices: `public` is everyone, `unlisted` is anyone with its link, and `private` is
only the person. There is no default, so never pick one.

## After saving

Give the link. A saved route has no date and nobody can join it. It cannot be changed here afterwards: to change its stops
or who can see it, the person opens its page. For the forecast along a saved route, the weather needs a date and time
within the next 48 hours.

## Limits

- Never say that a route is safe. The figures describe the map, not traffic, lighting, surface or roadworks.
- A route follows the stops given. If it takes a road they want to avoid, add a stop that leads it another way.
- Turn-by-turn directions are in the Party Onbici app, not here.

{{shared/changes}}

If saving is unclear, look in `list_my_routes` before trying again.

{{shared/always}}
