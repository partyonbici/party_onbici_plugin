# Party Onbici

Ride bikes together. This plugin connects Claude to [Party Onbici](https://www.partyonbici.com/), a free app for
group bike rides, and adds four skills that show Claude how to use it well.

## What you can ask

- "Find a relaxed group ride near Marrickville this weekend."
- "Plan a ride from my office to the beach with a coffee stop, then check the weather."
- "Plan a bike bus to school from these five streets, arriving at 8:45 am."
- "What is it like to ride in Marrickville right now?"
- "Compare the cycling scorecards of Milan, Turin and Bologna."

## What is in it

| Part | What it does |
|---|---|
| `find-group-ride` skill | Finds rides near you that you can join, and checks the details first |
| `plan-ride` skill | Plans a route through your stops, and saves it or turns it into a group ride |
| `plan-bike-bus` skill | Works out a timetable for a ride that picks people up on the way |
| `city-cycling-scorecard` skill | Explains and compares cities on the City Cycling Index |
| Party Onbici connector | The hosted service the skills use, at `https://mcp.partyonbici.com/mcp` |

## Signing in

You can search public rides and routes, look up places, plan a ride and see city scorecards without an account.

To check cycling conditions at a place, see your own rides, or let Claude create, change, join or leave rides,
connect Party Onbici and sign in. On claude.ai, open the plugin's page and use **Connectors**. In Claude Code, type
`/mcp`. You choose at sign-in what Claude may do, and Claude sees only what you could see in the app.

## What it runs, sends and stores

- **Runs:** nothing on your computer. The plugin is text files and a web address. It has no scripts, hooks or packages.
- **Sends:** what a request needs, such as place names, stops, dates and ride details, to `mcp.partyonbici.com`.
  It connects to no other address.
- **Changes:** with your permission, your rides, routes and collections. Invitations are emailed as soon as they are
  sent and cannot be recalled.
- **Stores:** nothing itself. What you save goes into your Party Onbici account. The
  [privacy policy](https://www.partyonbici.com/policies/privacy-policy/#ai-assistants) says what is kept and for how long.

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
