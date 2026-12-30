---
name: organise-group-rides
description: Set up and run a group ride on Party Onbici as its organiser, once or every week, for friends, a club or an organisation, with rider limits, a leader briefing, attendance and wet-weather plans. Use when someone wants others to join a ride they lead, asks who is coming, or says to create, move, reschedule, change, open up, cancel or invite people to a ride of theirs. Read it before any of those, because riders are told at once and an invitation cannot be taken back. Not for finding a ride to join.
---

# Organise group rides

Uses the Party Onbici tools. Planning needs no account. Everything that creates, changes or sends something does.

## Good requests for this skill

- "Set up a Sunday social ride from the fountain at nine."
- "My club rides every Wednesday evening. Can you put that in?"
- "Rain is coming, what should I tell everybody on Saturday's ride?"
- "How many are coming tomorrow?"
- "Move Thursday's ride to half past six."

For a ride that collects people at timed stops, plan a bike bus. For a course with no date, plan a ride.

## What you need for a new ride

- **Needed:** a name, a start, a destination and any stops, the date, the start time, and who can see it. For a weekly
  ride also the weekdays, the first day and the arrival time.
- **Helpful:** description, difficulty, rider limit, youngest and oldest age, and an end date.

Ask for what is missing in one message.

## Set it up

1. **Plan** with `plan_ride` and `for` set to `party`. Settle what is `ambiguous` and `missing`.
2. **Check their other rides** with `list_my_rides` (50 at a time: use `page` while `total` is higher), so you do not make the same ride twice. Mention a clash.
3. **Show the ride in full:** name, date and times, stops, distance, climb, limits and who can see it.
4. **After a yes,** use `create_party` for one ride or `create_recurring_party` for a weekly one. Pass the coordinates
   that `plan_ride` returned.
5. **Give the link.** Say that nobody has been invited.

A weekly ride makes the next 30 days at once and later ones each day. It does not skip holidays, and it cannot have a
rider limit. The organiser changes or ends the series on its page.

{{shared/visibility}}

## Limits on who may join

`min_age` (16 or over), `max_age` and `only_for` decide who can join. Use them only when the organiser asks for them, and
repeat them back. Do not suggest limiting a ride by gender or age yourself. They, and who can see the ride, can be
tightened later with `update_party` but never loosened. To open a ride up, the organiser uses its page.

`rider_limit` is different: it is the most people who can ride live together in the app. **It does not stop more people
from joining the ride,** so say that to an organiser who wants to cap the numbers. It can be raised or lowered later.

## Before the ride

Open it with `get_ride`, and within 48 hours of the start add `get_route_weather`.

- **Attendance:** `riders` is how many have joined. `riders_by_stop` gives a count for each pick-up. Not everybody chooses
  a stop, so the two can differ. There are no names.
- **Leader briefing:** the meeting place and time, the stops with times, distance and difficulty, how many are coming, the
  weather, places for water and toilets from `get_cycling_facilities`, and what to say at the start. Mark what comes from
  Party Onbici and what is your suggestion.
- **Wet weather:** set out the choices: ride as planned, leave earlier or later, shorten it, move it, or cancel. Say what
  the forecast shows, by when to decide, and what riders would be told in each case. Change nothing yet.
- **Messages:** you can write a message for the organiser to send. Say clearly that it is a draft and has not been sent.
  Party Onbici has no tool to message riders.

## Invite people

`invite_to_party` emails people at once, in the organiser's name, and it cannot be taken back.

1. Only a `public` or `unlisted` ride. For a private or organisation ride, give its link: invitations go from its page.
2. Use only addresses the person gave for this ride. Read all of them back with the ride's name and date, and wait for a
   yes. Never invite anyone because a ride was just created.
3. Report the counts in `sent` and `skipped`. They do not say which address was skipped, so do not guess.
4. If the call fails unclearly, do not send again. Say that some may have gone out.

## Change it

`update_party` changes only what you pass. First show the old and the new detail, say who will be told, and wait.

- **Riders are told** when the route, date, time, name or description changes. Say so before you do it, and put several
  changes into one call so that they are told once.
- **A new route:** `stops` replaces every stop. Plan it again first, and pass all of them.
- **A weekly ride:** this changes the one ride you name, not the series.
- If the ride is already as they want it, do not change it.

## Cancel it

Find the exact ride and date. Say that everybody who joined will be told, suggest a short reason for them, and use
`cancel_party` after a yes. It can be brought back on the website, but the riders will have been told by then. Cancelling
one ride does not end a weekly series.

{{shared/places}}

{{shared/changes}}

After an unclear result, look with `get_ride` or `list_my_rides`.

{{shared/always}}
