---
name: find-group-ride
description: Find an existing group bike ride on Party Onbici, check that it suits the rider, then join or leave it. Use when someone asks for group rides, social rides, club or workplace rides, or people to cycle with near a place or on a date, wants a first group ride, or says to join, leave, sign up for, drop out of or be picked up by a ride. Read it before joining or leaving for them. Not for setting up a new ride.
---

# Find a group ride

Uses the Party Onbici tools. Searching and opening public rides needs no account. Joining, leaving and seeing the
person's own rides do.

## Good requests for this skill

- "Any easy group rides near Marrickville this weekend?"
- "I'd like some company on the bike on Saturday morning."
- "Is my work running a ride this month?"
- "Put me down for Thursday's bike bus, I'll be at the station."

If they want to set up a ride of their own, that is organising a ride. If they want a course to ride alone, that is
finding a route.

## What you need

- **Needed:** a place, or the name of the ride or organisation.
- **Helpful:** dates, earliest start, distance, how experienced they are, and how far they will travel to the start.

Ask for the place if it is missing. Assume the rest, and say what you assumed.

## Steps

1. **Turn words into dates.** "This weekend" becomes real dates. Say which.
2. **Find the position** with `find_places`.
3. **Search** with `search_rides`, giving `near_lat`, `near_lon`, `date_from`, `date_to` and, for "after work" or "not
   too early", `depart_after`. The radius is 25 km unless you set `radius_km`. It returns 20 at a time: if `total` is
   higher, look at the next `page` or say how many you checked.
4. **For a workplace, school or club,** the person must be signed in and belong to it. Use `list_my_organisations` to
   find it. `search_rides` then includes its rides, with its name in `organisation`. Keep those rides between you and the
   person. A name alone does not show that someone belongs.
5. **Open the best two or three** with `get_ride` before you recommend them. Check `cancelled`, `joining`, `min_age`,
   `max_age`, `only_for`, the start, the times, `distance_km` and `difficulty`. If the distance matters, compare it here,
   because search results do not give it.
6. **Look for clashes** with `list_my_rides`, which gives 50 at a time, if they are signed in and mean to join. Mention a ride of theirs at the same
   time.
7. **Add the weather** with `get_route_weather` when the ride starts within 48 hours.

{{shared/places}}

## A first group ride

Look for a `difficulty` of beginner, a short distance and a high `bike_path_percent`. The organiser sets the difficulty,
so it is their opinion. Explain in a sentence or two what will happen: where to meet, when the group leaves, how long it takes, and whether
the organiser approves riders first. Suggest arriving a little early and asking the organiser anything that is not on the
page, such as the pace. Do not promise that a ride suits a beginner or that a road is safe.

## Joining

`joining` tells you what is possible:

| Value | What to say |
|---|---|
| `open` | They can join now |
| `needs_approval` | They can ask, and are not on the ride until a leader says yes |
| `not_possible` | They cannot join as things are. Give the limit that rules them out, if the ride shows one |
| `joined` | They are already on it |

`not_possible` can also mean only that an account is needed: when they are not signed in, or when the ride has a `region`
because it is held in our other one. Then do not turn them away. Offer to sign in, or give the ride's page.

1. Join only the ride they asked to join. Say first that the organiser and the other riders will see that they joined.
2. Use `join_party`. When the ride has pick-up stops and they want to be met at one, use `join_bike_bus_stop` with the
   stop's name as the ride lists it, not the destination. Calling it again replaces the stop. Only the leaders see it.
3. Read `outcome`. If they are waiting for approval, say so, and say that a stop is not kept until then.

## Leaving

Find the ride with `list_my_rides`, name it with its date, and use `leave_party` once they confirm. To come back to a
ride that needs approval, they would have to ask again. An organiser cannot leave their own ride, only cancel it.

{{shared/regions}}

## Answer

For each ride: name, day and start time, starting place, distance, how to join, any limit, and its link. Put the best
match first and say in a few words why.

If nothing matches, name the area and dates you searched. Then:

- `instead` may hold the `nearest_ride`, with `km_away`, and public `routes` to ride any day. Offer them as what they are:
  not in the area asked for. Open the ride with `get_ride` before you recommend it.
- With neither, offer one change: a wider radius, more days, or no time limit. Do not guess why there is nothing.

## Limits

- "Anytime" rides, which have no date, are not in search.
- Riders must be 16 or older to have an account and join.
- There is no way to see where other riders are, or who is on a ride by name.

{{shared/changes}}

{{shared/always}}
