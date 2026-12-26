---
name: plan-bike-bus
description: Plan a bike bus, a group that rides to school or work and picks people up at set stops on the way, with a time for each stop. Use when someone mentions a bike bus, a bike train, riding to school as a group, or a shared ride to work with pick-up points.
---

# Plan a bike bus

Uses the Party Onbici connector. Working out a timetable needs no account and saves nothing. Setting up the rides needs
the person to sign in.

## Steps

1. **Collect** the first stop, the pick-up stops, the school or workplace, and the time everybody must be there.
2. **Find each stop's position** with `find_places`, including the suburb. Suggest corners, parks or stations as stops
   rather than family homes.
3. **Put the stops in riding order,** furthest from the destination first, unless the person gave an order.
4. **Work out the times** with `plan_bike_bus`. It counts back from `arrive_by`. If left out, it assumes 12 km/h, which
   suits children in primary school, 2 minutes at each pick-up, and arriving 5 minutes early. Say which of these you
   used and offer to change them.
5. **Show the timetable** as stop and time, with the total distance and riding time.

If the first stop leaves too early, suggest fewer stops, a start closer in, or a second bike bus from another direction.

## For a ride to work

When people are riding from different homes to one workplace, `find_shared_commute` takes two to eight people and shows
who shares the most of the way and where they could meet. It uses only the addresses given.

## Setting it up

Only when the person asks:

1. Ask **who can see it**. A bike bus gives the places and times where children will be waiting, so explain that `public`
   shows this to everyone. `private` lets the organiser approve each person, and `organisation` limits it to members of
   the school's or workplace's group. Let the person decide.
2. Ask which weekdays it runs, the first day, and the last day if there is one, such as the end of term.
3. Create it with `create_recurring_party`, passing the stops and times that `plan_bike_bus` returned. It makes the rides
   for the next 30 days at once and adds later ones each day.
4. Give the link, where the organiser can change or end it.

It does not know about school holidays. Say so, and suggest that the organiser cancels those days or sets an end date for
each term.

## Take care

Never put a child's name, or a family's home address, in a ride's name, description or stops.
