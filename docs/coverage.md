# Tool coverage

Made by `python scripts/plugin.py docs`. Do not edit it.

The server has **44 tools**: 31 read and 13 change something. 14 answer without an account.
The 12 skills cover **44 of 44**, and both packages have the same skills.

Three different things are easy to mix up:

- **Available:** the server lists the tool. This page is made from that list.
- **Covered:** a skill explains how to use it. This page shows which.
- **Tried:** a scenario calls it against a made-up server. The column on the right shows which. It does not show that a real assistant did: see [testing](testing.md).

| Tool | What it does | Access | Skills | Scenarios |
|---|---|---|---|---|
| `search_rides` | Reads | No account needed. Signed in: `rides:read` | check-cycling-conditions, find-group-ride | 15 |
| `get_ride` | Reads | No account needed. Signed in: `rides:read` | find-group-ride, organise-group-rides, plan-bike-bus | 11 |
| `list_my_rides` | Reads | `rides:read` | check-cycling-conditions, find-group-ride, organise-group-rides, plan-bike-bus, review-my-cycling | 13 |
| `create_party` | Changes | `rides:write` | organise-group-rides, plan-bike-bus | 4 |
| `update_party` | Changes, and can overwrite or remove | `rides:write` | organise-group-rides | 2 |
| `cancel_party` | Changes, and can overwrite or remove | `rides:write` | organise-group-rides | 1 |
| `join_party` | Changes | `rides:write` | find-group-ride | 3 |
| `leave_party` | Changes, and can overwrite or remove | `rides:write` | find-group-ride | 1 |
| `invite_to_party` | Changes, and can overwrite or remove | `rides:write` | organise-group-rides | 2 |
| `find_places` | Reads | No account needed. Signed in: `rides:read` | find-cycling-routes, find-group-ride, plan-bike-bus, plan-shared-commute | 16 |
| `plan_ride` | Reads | No account needed. Signed in: `rides:read` | organise-group-rides, plan-bike-bus, plan-ride | 11 |
| `search_routes` | Reads | No account needed | check-cycling-conditions, curate-route-collection, find-cycling-routes | 6 |
| `get_route` | Reads | No account needed. Signed in: `rides:read` | curate-route-collection, find-cycling-routes | 2 |
| `list_my_routes` | Reads | `rides:read` | check-cycling-conditions, curate-route-collection, find-cycling-routes, plan-ride | 4 |
| `create_route` | Changes | `rides:write` | plan-ride | 2 |
| `list_my_collections` | Reads | `rides:read` | curate-route-collection | 3 |
| `get_collection` | Reads | `rides:read` | curate-route-collection | 2 |
| `create_collection` | Changes | `rides:write` | curate-route-collection | 1 |
| `update_collection` | Changes, and can overwrite or remove | `rides:write` | curate-route-collection | 1 |
| `add_route_to_collection` | Changes | `rides:write` | curate-route-collection | 1 |
| `remove_route_from_collection` | Changes, and can overwrite or remove | `rides:write` | curate-route-collection | 1 |
| `get_route_weather` | Reads | No account needed. Signed in: `rides:read` | check-cycling-conditions, find-group-ride, organise-group-rides | 6 |
| `compare_routes` | Reads | No account needed. Signed in: `rides:read` | find-cycling-routes, plan-ride | 2 |
| `export_route` | Reads | No account needed. Signed in: `rides:read` | curate-route-collection | 2 |
| `find_shared_commute` | Reads | No account needed | plan-shared-commute | 2 |
| `plan_bike_bus` | Reads | No account needed | plan-bike-bus | 5 |
| `create_recurring_party` | Changes | `rides:write` | organise-group-rides, plan-bike-bus | 3 |
| `join_bike_bus_stop` | Changes, and can overwrite or remove | `rides:write` | find-group-ride | 1 |
| `get_city_scorecard` | Reads | No account needed | city-cycling-scorecard | 4 |
| `compare_cities` | Reads | No account needed | city-cycling-scorecard | 2 |
| `get_cycling_facilities` | Reads | No account needed | find-cycling-routes, organise-group-rides | 3 |
| `get_city_report` | Reads | `city:read` | city-cycling-briefing | 3 |
| `get_cycling_conditions` | Reads | `rides:read` | check-cycling-conditions | 5 |
| `who_am_i` | Reads | `rides:read` | review-my-cycling | 1 |
| `get_ride_statistics` | Reads | `rides:read` | review-my-cycling | 5 |
| `get_ride_recap` | Reads | `rides:read` | review-my-cycling | 2 |
| `list_my_organisations` | Reads | `rides:read` | find-group-ride, organisation-cycling-report, organise-group-rides, plan-bike-bus | 6 |
| `get_organisation_impact` | Reads | `organisation:read` | organisation-cycling-report | 3 |
| `get_city_changes` | Reads | `city:read` | city-cycling-briefing | 2 |
| `get_city_daily_briefing` | Reads | `city:read` | city-cycling-briefing | 2 |
| `get_infrastructure_trends` | Reads | `city:read` | city-cycling-briefing | 1 |
| `get_pilot_progress` | Reads | `city:read` | city-cycling-briefing | 1 |
| `get_organisation_changes` | Reads | `organisation:read` | organisation-cycling-report | 2 |
| `get_organisation_daily_briefing` | Reads | `organisation:read` | organisation-cycling-report | 2 |

## Skills

| Skill | For | Changes things | Tools |
|---|---|---|---|
| `find-group-ride` | Finding, checking, joining and leaving rides | Yes, after a yes | 9 |
| `find-cycling-routes` | Finding and comparing routes, and places to park, repair and refill | No | 6 |
| `plan-ride` | Working out a new route and saving it | Yes, after a yes | 4 |
| `curate-route-collection` | Collections, tours in stages and route files | Yes, after a yes | 10 |
| `check-cycling-conditions` | Whether and when to ride | No | 6 |
| `plan-shared-commute` | Who can ride together to one place | No | 2 |
| `plan-bike-bus` | A timetable with pick-up stops, once or every week | Yes, after a yes | 8 |
| `organise-group-rides` | Creating, running, changing and cancelling rides | Yes, after a yes | 11 |
| `review-my-cycling` | A rider's own totals and recaps, and the connected account | No | 4 |
| `city-cycling-scorecard` | Public City Cycling Index scores | No | 2 |
| `city-cycling-briefing` | Briefings for officials with access to a city | No | 5 |
| `organisation-cycling-report` | Reports for people who run an organisation | No | 4 |
