---
name: curate-route-collection
description: Build and look after collections of cycling routes on Party Onbici, such as a multi-day bike tour, a visitor guide or a club's favourites, and get a route as a GPX, KML, GeoJSON, TCX or FIT file for a Garmin, Wahoo or another app. Use when someone wants several routes kept together, a cycling holiday planned in stages, or a route file, or says to add, take out, rename or share what is in a collection. Read it before changing a collection or who can see it.
---

# Collect and export routes

Uses the Party Onbici tools. Collections need an account. Exporting a public route does not.

## Good requests for this skill

- "Put together a three-day bike trip along the Po and keep it somewhere."
- "Make a collection of family rides for our visitor centre."
- "Take the hilly one out of my Sunday list."
- "I need this on my Wahoo."

## What you need

- **To make a collection:** a name, and who can see it. Helpful: a description, the routes and their order.
- **To add or remove:** the collection and the route.
- **To export:** the route, group ride or recorded ride, and the file type if they have one in mind.

## Collections

1. **Look first** with `list_my_collections`, so you do not make a second one with the same purpose. Open one with
   `get_collection`.
2. **Find the routes** with `search_routes` or `list_my_routes`, and open each with `get_route`. If there is no route for a
   part of the trip, say so and offer to plan one.
3. **Show the whole plan** before making anything: the name, who can see it, and each route in order with its distance,
   climb and note.
4. **Make it** with `create_collection` once they agree. It starts empty.
5. **Add the routes in order** with `add_route_to_collection`, one at a time. They stay in the order you add them. A note
   can be up to 500 characters. Check `routes` in each answer. If one fails, say which were added and which were not.
6. **Change it** with `update_collection` for the name, description or privacy. Take a route out with
   `remove_route_from_collection`. The route itself is kept, but the note goes with it.

There is no way to reorder routes or edit a note here. To do either, take the route out and add it again, or use the
collection's page. Say so before you do it, because the route goes to the end.

**Who can see it:** ask every time. `public` is everyone, `unlisted` is anyone with its link, `private` is only the
person. Unlike a group ride, a collection can be opened up with `update_collection`. Before you do, open it, say who
will be able to see it and what is in it, and wait for a yes. A collection cannot be opened up here while it holds a
route of theirs that fewer people may see, or a saved place such as home. That is refused, and they can do it on the
website if they mean to. The person can add their own routes and public ones. Somebody else's route drops out if its
maker makes it private.

## A tour in stages

- Plan one route a day. Show day, start, finish, distance and climb, and the total.
- **Check the gaps.** Compare where each stage ends with where the next one starts, using `destination` and `start` from
  `get_route`. If they are not the same place, name the gap and offer to plan a link.
- Say if a day is much longer or hillier than the others.
- Beds, trains, ferries, bike hire and opening hours are not in Party Onbici. List what they still need to arrange.

## Files

`export_route` takes exactly one of `route_uid`, `ride_uid` or `recorded_ride_uid`. For a whole collection, export each
route.

| What | File types |
|---|---|
| A saved route or a planned group ride | GPX, KML, GeoJSON |
| A ride the person recorded | those three, and TCX and FIT |

- GPX suits most bike computers and apps, Garmin and Wahoo included. Use it if they do not say.
- Give the link and the file name. A file for anything private opens only when they are signed in to the website.
- **You cannot send a file to a device.** Say that they need to download it and import it with their device's own app, and
  never say that it has synchronised.
- If they ask for TCX or FIT for a planned route, explain that those are for recorded rides, and offer GPX.

{{shared/regions}}

{{shared/changes}}

If making a collection or adding to it is unclear, open `list_my_collections` or `get_collection` before trying again.

{{shared/always}}
