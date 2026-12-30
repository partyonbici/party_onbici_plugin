# Party Onbici

Ride bikes together. This plugin connects Claude to [Party Onbici](https://www.partyonbici.com/), a free app for
group bike rides, and adds twelve skills that show Claude how to use it well.

## What you can ask

- "Find a relaxed group ride near Marrickville this weekend. I have never been on one."
- "Plan a ride from my office to the beach with a coffee stop."
- "Is seven or nine better for my ride to work tomorrow?"
- "Plan a bike bus to school from these five corners, arriving at 8:45 am."
- "Put together a three-day bike trip along the Po."
- "How far have I ridden in the last month?"
- "Compare the cycling scorecards of Milan, Turin and Bologna."
- "What changed in my city since the last committee meeting?" (for officials with access to it)

## What is in it

| Skill | What it does | Changes anything? |
|---|---|---|
| `find-group-ride` | Finds rides you can join, checks they suit you, and joins or leaves them | After you say yes |
| `find-cycling-routes` | Finds and compares routes, and places to park, repair and refill | No |
| `plan-ride` | Plans a new route through your stops and saves it | After you say yes |
| `curate-route-collection` | Keeps routes together, plans tours in stages and gets files for a bike computer | After you say yes |
| `check-cycling-conditions` | Says what riding is like at a place or along a route in the next 48 hours | No |
| `plan-shared-commute` | Works out who of two to eight people can ride together | No |
| `plan-bike-bus` | Works out a timetable with pick-up stops, and sets it up once or every week | After you say yes |
| `organise-group-rides` | Sets up, briefs, changes, invites people to and cancels your rides | After you say yes |
| `review-my-cycling` | Sums up your own riding and past rides | No |
| `city-cycling-scorecard` | Explains and compares cities on the City Cycling Index | No |
| `city-cycling-briefing` | Briefs city officials who have access to their city's portal | No |
| `organisation-cycling-report` | Reports for people who run a workplace, school or club | No |

The skills use the Party Onbici connector, the hosted service at `https://mcp.partyonbici.com/mcp`.

## Signing in

You can search public rides and routes, look up places, plan a ride or a bike bus and see city scorecards without an
account.

To check cycling conditions at a place, see your own rides, or let Claude create, change, join or leave rides,
connect Party Onbici and sign in. On claude.ai, open the plugin's page and use **Connectors**. In Claude Code, type
`/mcp`. You choose at sign-in what Claude may do, and Claude sees only what you could see in the app:

| Permission | What it allows |
|---|---|
| Your rides | Seeing your rides, routes, collections, organisations and totals |
| Changes | Creating, changing, joining, leaving and cancelling rides, saving routes and sending invitations |
| Organisation reports | Reading reports of an organisation you run or report for |
| City portal | Reading your city's portal, if Party Onbici gave you access to it |

You need to be 16 or older to have an account.

## What it runs, sends and stores

- **Runs:** nothing on your computer. The plugin is text files and a web address. It has no scripts, hooks or packages.
- **Sends:** what a request needs, such as place names, stops, dates and ride details, to `mcp.partyonbici.com`.
  It connects to no other address.
- **Changes:** with your permission, your rides, routes and collections. Invitations are emailed as soon as they are
  sent and cannot be recalled.
- **Stores:** nothing itself. What you save goes into your Party Onbici account. The
  [privacy policy](https://www.partyonbici.com/policies/privacy-policy/#ai-assistants) says what is kept and for how long.

## What it cannot do

- Say that a road or a route is safe. The figures come from maps, not from the street.
- Forecast more than 48 hours ahead.
- Show where another rider is, who was on a ride, or one person's riding.
- Send a route to your bike computer. It gives you the file to import.
- Prove that a new bike path caused more riding, or say how many people cycle in a city.

## If something goes wrong

| What you see | What to do |
|---|---|
| Claude says that it needs a permission | Connect Party Onbici again and tick it |
| It says that the connection has expired | Connect again. Nothing is lost |
| A ride can be joined only on its page | It is held in our other region. Open the link |
| Some rides may be missing | One of our two regions did not answer. Ask again in a few minutes |
| You are not sure whether something was saved | Ask Claude to look, before you ask it to try again |

## Suppliers Party Onbici uses

The plugin and its skills talk only to Party Onbici. To do what you ask, Party Onbici's own servers use:

| Supplier | What for |
|---|---|
| Stadia Maps | Looking up places, planning routes and drawing maps |
| Azure Maps | The weather along a route, and cycling conditions at a place |
| Amazon Web Services | Hosting, sending emails, and checking the text of group rides for abusive language |
| Firebase Cloud Messaging and Apple Push Notification Services | Notifying riders, for example when a ride changes |
| Datadog and Sentry | Finding faults on our servers |

If you make a ride or route public, its web address may be sent to search engines such as Bing, so that people can
find it.

Live rides, group tracking and turn-by-turn directions stay in the Party Onbici app.

To disconnect, open Apps and Devices in your Party Onbici account, or remove the connector in Claude.

## Help

- [How to connect an assistant](https://www.partyonbici.com/mcp/)
- [Contact us](https://www.partyonbici.com/contact/), also to report a security problem
- [Terms](https://www.partyonbici.com/policies/terms-and-conditions/)

## Licence

The files here are under the [MIT licence](LICENSE). It gives no right to use the Party Onbici name or logo for
another product.
