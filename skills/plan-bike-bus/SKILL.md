---
name: plan-bike-bus
description: Plan a bike bus or bike train, a group that rides to school, work or campus and picks people up at set stops on the way, with a time for each stop worked back from when they must arrive, then set it up once or every week. Use when someone mentions a bike bus, children riding to school together, or a shared ride with pick-up points and an arrival time. Read it before creating one, because it shows where people, often children, will be waiting.
---

# Plan a bike bus

Uses the Party Onbici tools. Working out a timetable needs no account and saves nothing. Setting up the rides needs one.

## Good requests for this skill

- "Plan a bike bus to school from these five corners, arriving at 8:45."
- "We want to ride in together on Tuesdays and collect people on the way."
- "What time would the bike train have to leave to be there by nine?"
- "Set up our school bike bus for term one."

If the question is only who could ride with whom, and there are no stops or times yet, that is a shared commute.

## What you need

- **For a timetable:** the first stop, the pick-up stops, the school or workplace, and the time everybody must be there.
- **To set it up as well:** a name, who can see it, and the date, or the weekdays with a first and a last day.
- **Helpful:** the youngest riders' age, how long to wait at each stop, and how early to arrive.

## Work out the timetable

1. **Find every stop** with `find_places`, or all at once with `plan_ride`. Check each one is in the right suburb.
2. **Put the stops in riding order,** furthest from the destination first, unless the person gave an order.
3. **Use `plan_bike_bus`** with `stops` and `arrive_by`. If they are left out, it assumes 12 km/h, which suits children in
   primary school, 2 minutes at each pick-up, and arriving 5 minutes early. Adults ride at about 15 to 18 km/h.
4. **Say which of these you used** and offer to change them: `speed_kmh`, `wait_minutes` for a stop, `minutes_early`.
5. **Show it** as stop and time, with the total distance and riding time. Riding time leaves out the waits. Say that it is
   a plan and nothing has been created.

If the first stop leaves too early, suggest fewer stops, a start closer in, or a second bike bus from another side. When a
stop changes, work the whole timetable out again.

{{shared/places}}

## Protecting children

- **Never put a child's name, age or class, or a family's home, in a name, description, stop or note.** Use corners, parks
  and stations as stops. If the person gives names, leave them out and say so.
- A bike bus shows where children will be waiting, and when. Say this before they choose who can see it. `public` shows
  it to everyone and to search engines.
- Accounts are for people of 16 and over, so adults organise and join on behalf of younger children.
- Do not say that a route is safe for children. Suggest that adults ride it first at the same time of day.

{{shared/visibility}}

For a school or workplace with its own group on Party Onbici, `organisation` keeps the ride to its members.

## Set it up

Only when the person asks. Show the timetable, days, dates and who can see it, and get a yes.

- **Once:** `create_party`, with the date.
- **Every week:** `create_recurring_party`, with `weekdays`, `start_date` and, whenever there is one, `end_date`.

Pass the stops and times that `plan_bike_bus` returned: each stop with its `arrival` and `wait_minutes`, and both
`departure_time` and `arrival_time`. A weekly series needs the arrival time.

A weekly series makes the rides of the next 30 days at once and adds later ones every day. So:

- **School terms:** set `end_date` to the last day of term and make a new series for the next one. Ask for the term dates.
  They differ by state, country and school, so never fill them in from memory.
- **Holidays:** the series does not know about them. List the days they mention and say that the organiser has to cancel
  those rides one by one.
- **No end date:** say that it goes on until somebody stops it.
- **Rider limit:** a series cannot have one. A single ride can.

Give the link to the series and say when the first ride is. The organiser changes or ends the series on that page. Nobody
is invited by this step.

## Who is waiting where

Riders choose a stop when they join. The leaders see how many are at each in `riders_by_stop`, from `get_ride`. Give those
as counts.

{{shared/changes}}

If setting up a series is unclear, look in `list_my_rides` with `role` set to `organised` before trying again. A second
series would double every ride.

{{shared/always}}
