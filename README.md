# VDV Live

An iOS app that shows the live positions of buses and trains in the Vysočina
Region (Czechia) on Apple Maps, and a small Apple Watch app that shows the same
thing for the lines pinned on the phone.

The data comes from the public map at
`https://mapavdv.kr-vysocina.cz/`, which publishes every tracked vehicle as a
JSON array. The app polls that endpoint, draws every vehicle as a marker and
draws them on a map that is framed - and locked - to the region.

<p align="center">
  <img src="VdvLive/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png" width="180" alt="App icon: a white bus on a blue to teal gradient">
</p>

## What it does today

- **Live map of the region.** Apple Maps, standard style, camera restricted to
  the Vysočina Region so the map cannot be panned into the sea.
- **An Apple Watch app.** A map of the lines pinned on the phone and nothing
  else: every vehicle those lines are running, as a dot coloured by how late it
  is - green up to five minutes, amber from five to ten, red beyond, grey when
  the feed does not say. The digital crown zooms and a finger pans. No menus, no
  filters and no favourite stars, because the only vehicles on screen are
  favourites by definition. See "Apple Watch" below.
- **Your own position.** The map draws the system's blue dot, with its accuracy
  ring, where you are. It is on by default and switched off in the settings. It
  needs the same permission as opening the map at your location, so iOS is not
  asked for anything unless one of the two wants it. The position never leaves
  the device: MapKit draws the dot, and the last fix is kept in the app's own
  storage so that the widget knows what is near you. See "Widgets" below.
- **A glass bar, and a quiet strip.** The map is the screen: navigation floats over
  it as one translucent bar - Lines, Stations, Reload, Settings - with the search
  circle beside it, clear of the bar because finding a line is not a place to be.
  The top carries two lines rather than a card: how many vehicles are on screen and
  when they were fetched, then the filters. The map's own controls - the whole
  region and following your position - sit at the top right, and the compass joins
  them only once the map has actually been turned.
- **Following the position.** Off by default, and turned on from the map's controls
  or from the settings. The map then keeps the position in the middle as you move,
  which is the mode to use in a car. Panning counts as looking at something else
  and stops it, and so do the controls that fly the map somewhere themselves -
  the whole-region button, a tap on a vehicle, a jump to a pinned line.
- **Opens on the current location.** The map starts about 10 km around where you
  are, so the first thing on screen is your neighbourhood rather than a region
  seen from far out. The position is read once per launch, never leaves the
  device, and is only used when it falls inside the region the feed covers: a map
  of somewhere with no vehicles on it would be worse than the region view. The
  saved view in the settings does the opposite - it remembers the viewport you are
  looking at, zoom included, and opens there from then on, which suits a commute
  you check every morning. Both are in the settings, and turning the saved view off
  forgets it.
- **Distance legend.** A bare scale bar at the right of the filter row says what a
  stretch of the map is worth ("10 km"), so a marker a couple of centimetres away
  can be read as a real distance. It has no capsule around it on purpose: it shares
  that row with the filter chips, and anything with a background up there reads as
  another chip. It follows the zoom level and rounds to numbers worth
  labelling. It is worked out from the latitude span MapKit fits to the map's
  height, which is exact while the camera is flat - tilting the map stretches
  the projection, and then it is only roughly right.
- **Refresh countdown.** A hairline, translucent rainbow grows across the top edge
  of the screen over one refresh interval, so it answers "when is this updated
  next?" without asking for attention: it is faint enough to go unnoticed until
  you look for it. It is an indicator and nothing else - automatic refresh is
  switched in the settings - and it is not drawn at all when automatic refresh is
  off, because then there is no next refresh to count down to.
- **Vehicles move instead of jumping.** Each payload puts a bus somewhere new, so
  the marker for a single vehicle travels there over two seconds - a straight line
  at a constant speed from the position it was drawn at to the position the feed
  reports. Markers that appear or disappear are placed immediately, so only the
  ones already on screen travel. The movement is sampled 30 times a second, so
  judge it in DeviceHub: the browser mirror in `make live` shows about one frame
  per second by construction.
- **A vehicle that goes quiet is held on to.** The feed drops a vehicle for a
  payload or two before reporting it again, so a marker that stops being reported
  stays where it was last seen, drawn grey, and leaves the map only after five
  consecutive payloads without news. A greyed marker carrying a live bus is never
  drawn grey: a cluster is stale only when nothing in it is being reported. A
  failed load is not news either, so it never ages anything, and the count line
  keeps counting what the feed actually reports.
- **Coming back to the screen shows grey, then shows live.** What is on the map
  when the app is sent to the background is older than the refresh interval by the
  time it comes back, and iOS suspends the automatic refresh meanwhile. So the
  whole map is greyed straight away, and a payload is fetched at once rather than
  when the interval next comes round. Each marker takes its colour back from the
  payload that reports it again; a fetch that fails leaves everything grey, with
  the error on screen, instead of passing old positions off as current. Launching
  the app is not a return: there is nothing to grey.
- **Grouping nearby vehicles, within a radius you choose.** Every vehicle is
  drawn on its own by default, which is what you want when you are looking for a
  particular bus. Pick a radius in the settings and buses within that distance of
  each other are drawn as one marker carrying their count instead, which is what
  makes a town centre readable. A marker shows a line number while it stands for
  one vehicle and a count while it stands for several.

  A grouped marker is a place on the map rather than a vehicle, so it holds the
  position it was drawn at and does not drift about as its members move inside
  it. It is placed afresh only when a bus joins or leaves the group, and a group
  is named after its anchor - the lowest numbered bus in it - so it keeps both its
  identity and its position for as long as it stands for the same vehicles.

  The radius is a distance on the ground, not a size on screen: raising it groups
  more, while zooming out does not group anything that a closer look would not.

- **Detail card.** Tap a marker for the line, destination, traction and delay.
  The line is shown the way a passenger knows it - `815` rather than `795815`,
  with `795` named as the licence area - and for a single vehicle the app also
  looks up the run: the service number (`Spoj`), the last reported stop
  (`Zastávka`, the last known position of the vehicle), the next stop with their
  timetable times, and whether the vehicle is accessible. Tap one vehicle of a merged
  marker to fly to it. The timetable endpoint is cross-checked against the run
  the info window names, so a page for a different run is ignored rather than
  producing a wrong next stop; when the timetable is unavailable the card says so.
- **Pinned lines.** Pin the lines you care about, either from a vehicle's star on
  the map or by number in the bar's Lines screen. A pinned line stays in the list
  when it is not running, which matters for a line that only operates at certain
  hours. Pin 420 and 337 and the map rings their markers in amber with a star, and
  the `Pinned` chip filters the map down to them.
- **A quiet map that stays quiet.** Choosing the `Pinned` filter is remembered
  across launches (there is a switch for it in the pinned lines screen too), so
  showing only your own lines is one decision rather than one per launch. If none
  of them happen to be in view the banner says so and offers a jump to the first
  pinned line that is running.
- **Traction filter.** Chips for the tractions actually present in the last
  payload.
- **Refresh.** The bar's Reload item, plus automatic refresh that can be switched
  off. The interval is chosen in the settings and remembered: anything from 5
  seconds up, 15 by default.
- **Settings.** One screen for the refresh interval (automatic refresh can also
  be turned off there), where the map opens, and the language. Czech is the
  default; English and "follow the device" are one tap away. A language change is
  written to `AppleLanguages` and shows up the next time the app is launched,
  which is what the screen says.
- **Official timetables, on demand.** The settings screen downloads the index of
  the Ministry of Transport's timetable archive (a couple of megabytes, once).
  After that, the card of a selected bus lists **all the stops of its run** with the
  times they are actually expected - the published time moved by the delay the feed
  reports - and marks the stop the vehicle was last seen at. Request stops, which
  the archive marks with `<`, are labelled as such instead of being given a time.
  Each line's timetable is then fetched on its own, a few kilobytes at a time, and
  kept on disk, so it works offline afterwards. The Ministry rebuilds the archive
  three times a week, so the screen also manages it: **check for updates** asks the
  archive which version it is offering - one range request, about a kilobyte, and
  no download - and says whether the index in hand is still the published one,
  along with the date it was published. When it is not, **update** reads the index
  again. **Remove** deletes it, and with it the record of which archive it came
  from. The line-to-entry mapping the app ships with ages every time the ministry
  republishes the archive, so a stale copy is replaced from the project's site,
  and the timetables screen has a **Diagnostics** view that says which mapping is
  in force, what it names, and what each line's last download did.
  `docs/timetables.md` has the whole investigation, including why the 106 MB
  archive is never downloaded.
- **Lines the feed has gone quiet about.** The regional feed drops whole lines for
  stretches of the day, and the map then shows a town with nothing running while the
  buses are out. With **fill in lines the feed leaves out** switched on - off by
  default, on the timetables screen - the app reads every regional line's timetable
  in the background, a few kilobytes at a time and cached on disk, and after each
  payload compares what the timetables expect with what the feed reports. A line
  that should be running and reports nothing gets one marker, at the stop its run
  is due at: the call nearest the clock, placed with the shipped stop positions.
  It is drawn as a dashed amber badge with an exclamation triangle, it never moves,
  and it cannot be selected - it is a published stop, not a measurement, and
  `docs/timetables.md` records what the archive cannot tell the app about it.
- **Acknowledgements, and who to complain to.** The same screen names every source
  the app depends on - the region's live feed, the Ministry of Transport's timetable
  dataset with its licence and database right, and Apple Maps - and says who wrote
  the app, with the address to send feedback, bug reports and feature requests to.
  It is all static text, so it reads offline, and the address opens a message with
  the subject already filled in.
- **Offline, and honest about it.** Losing the network does not empty the map. The
  last payload is kept on disk and comes back on the next launch, drawn grey until
  a live payload replaces it, because a position from an hour ago is not the map.
  The status line says `Offline · last 12:34` in place of the vehicle count, and
  the banner says what is on screen and offers a retry. Nothing else is kept, and
  `docs/offline.md` records what and why.
- **Sharing.** The open vehicle and the open stop board can be shared through the
  system share sheet: line, destination, delay and stops for a vehicle, the next
  five departures for a board. The message carries a universal link, so a tap
  opens the same thing in the app - or, for someone without it, a page that
  offers it. See `docs/share.md`.
- **Honest failure handling.** Errors keep the last good data on screen and show
  a banner with a retry button.
- **Two home-screen widgets.** A departure board for a stop you choose, and the
  pinned lines' vehicles nearest to you. Both read what the app already knows -
  the pins, the starred stops, the last position and the downloaded timetables -
  through an App Group, and fetch the live feed themselves. See "Widgets" below.

## Getting started

Requirements: Xcode 26 or newer and iOS 26 or newer on the device or simulator.
There are no third party dependencies, so there is nothing to resolve before
building.

Those are the requirements for *running* the app. Compiling and testing it is
CI's job: [`.github/workflows/ci.yml`](.github/workflows/ci.yml) builds the scheme
and runs the unit tests on a macOS runner for every push, so editing the code
does not need Xcode on the machine you edit on.

```sh
open VdvLive.xcodeproj          # or: make open
make build                     # build for the simulator
make test                      # run the unit tests
make run                       # build, install and launch on a simulator
make deploy                    # build, install and launch on a plugged-in iPhone
make launch                    # relaunch the app that is already installed
make screenshot                # save one frame of the running app
make live                      # mirror the running app into a browser tab, 1 fps
make watch                     # build the watch app on its own
make watchrun                  # build, install and launch it in a watch simulator
make watchshot                 # save one frame of the watch simulator
make devices                   # list simulators, then: make run SIMULATOR="iPhone 16"
make watches                   # list watch simulators, then: make watchrun WATCH_SIMULATOR="..."
make iphones                   # list the iPhones plugged into this Mac
make mapping                   # refresh the shipped line to entry mapping
make mapping-deploy            # keep the published mapping current on the server
```

`make mapping-deploy` installs a systemd timer on the host that serves
`vdv.ondralinek.cz`. It asks the ministry's portal for the archive's ETag hourly
and rebuilds the published mapping only when that answer changed - the mapping is
only true for the archive it was built from, and the portal republishes about
three times a week and renumbers every entry when it does.

The portal is a ministry IIS server and does answer 500, or nothing at all, for
hours around a republication - and on 28 November 2026 it emptied `/pub/JDF/`
outright and answered 404 for the rest of the day. A poll that could not read it,
for any of those reasons, exits `EX_TEMPFAIL` (75), which the unit counts as a
completed run, so a change upstream is not reported as a broken unit; the timer
tries again next hour.

On 30 November 2026 it came back serving a *different* dataset at the same URL:
44,823,623 bytes - the municipal archive - which yields ten lines for this region
instead of about 380. The publisher refuses that (`refused:`, still `EX_TEMPFAIL`,
since no restart fixes it) and the site keeps the last verified mapping. A refusal
is mailed on the first hour rather than after the twelve-hour grace period,
because the app downloads the same URL and is affected too. The wrapper
counts the deferrals and mails the owner once the mapping has been unverified for
twelve of them, then at most once a day, and once more when the portal answers
again. Failures that are ours - a mapping with too few lines, an unwritable file -
still exit non-zero, so the host report says so.

```sh
journalctl -u vdvlive-mapping -n 30     # what the last polls said
cat /var/lib/vdvlive-mapping/state      # deferred=<hours> mailed=<0|1> last_mail=<epoch>
make mapping-deploy                     # re-install the timer and run it once
```

`make run` installs and launches the app whether or not a Simulator window is
available. Some Xcode installations (including trimmed ones that lack
`Contents/Developer/Applications/Simulator.app`) can only run devices headlessly,
so the app is there but there is no window to look at; open the device in Xcode's
DeviceHub, or use `make screenshot` / `make live`. `make live` is a read-only
mirror, so interactions have to go through DeviceHub, Xcode or a device build.

`make deploy` does the same on a real iPhone. Four things have to be in place
first, and the first two need the Xcode application rather than the command line:

- **An Apple ID under Xcode > Settings > Accounts.** A free Apple ID is enough.
- **A team chosen for the VdvLive target**, under Signing & Capabilities, with
  "Automatically manage signing" ticked. Adding the account alone creates neither
  a certificate nor a profile - selecting the team is what does, and without it
  the build stops at `Signing for "VdvLive" requires a development team`. The
  project records the team as `DEVELOPMENT_TEAM`, so this is a one-off; use
  `make deploy TEAM=<team id>` to override it.
- **Developer Mode on the iPhone**, under Settings > Privacy & Security >
  Developer Mode, followed by a restart. Without it every device operation fails
  with "The operation failed because Developer Mode is turned off", which is also
  the state `make iphones` reports.
- **Trusting the developer on the phone** after the first install. A certificate
  from an Apple ID is not one iOS knows in advance, so the first launch is refused
  with "has not been explicitly trusted by the user" until the Apple ID is trusted
  under Settings > General > VPN & Device Management > Developer App. Also a
  one-off; `make launch` relaunches the installed app afterwards.

A free Apple ID signs for seven days at a time, so a free account means repeating
`make deploy` weekly; a paid membership extends that to a year. With several
iPhones plugged in, `make iphones` lists them and `make deploy DEVICE=<udid>` picks
one. The app id is `cz.ondralinek.VdvLive`, so with a free account that id has to be
free too. A launch that is refused is reported by `make launch` as what it is:
iOS will not open an app while the phone is locked, and it will not open one
signed by a developer it has not been told to trust.

The Xcode project uses file system synchronised groups, so new files inside
`VdvLive/` or `VdvLiveTests/` are picked up automatically - there is no `.pbxproj`
merge conflict to worry about.

If the command line tools are pointed at the Command Line Tools rather than
Xcode, `make` already passes `DEVELOPER_DIR` for you. If `xcodebuild` still
refuses to run with a licence message, accept it once:

```sh
sudo xcodebuild -license accept
```

## Widgets

`VdvLiveWidgets` is an extension with two widgets, both in the three home-screen
sizes, on the iPhone and the iPad.

- **Departure board.** Touch and hold the widget, choose Edit Widget, and pick a
  stop: the picker searches the same shipped stop table the app does and opens on
  the stops you starred, then the stops of your pinned lines. Each row carries the
  line, the destination, the time it leaves and whether that is the timetable's time
  or the live one - `podle řádu` before a vehicle reports, `včas`, `+3 min` after -
  in the same colours the map uses, so the numbers are readable without knowing the
  scale. Until a stop is chosen it says so,
  which is also what a freshly placed widget looks like: there is no sensible
  default stop, and guessing one would be a board about somebody else's journey.
  It needs the timetable index the settings screen downloads; when that is missing
  it says where to get it rather than showing an empty board.
- **Starred traffic.** The vehicles of the lines you pinned, nearest first, with
  how late each is and how far away. Pinned lines only: the widget never widens to
  other lines, because an empty answer is a true one. Touch and hold it, choose Edit
  Widget and pick a stop to look around - leaving it empty keeps the last position
  the app had, which is what a widget added without configuration shows. When
  nothing of yours is within the ten kilometre radius the widget draws the map
  around that same place rather than a sentence about emptiness. With nothing pinned
  it asks for a pin, and with no position and no stop it says so.

Both widgets run out of process, so they cannot read the app's `UserDefaults` or
its caches. Everything they share lives behind `SharedContainer`: the group
`group.cz.ondralinek.VdvLive`, the shared defaults for pins, stars and the last
position, and the timetable cache moved into the group's container so a board is
built from the archive the app downloaded rather than a second copy. The first
launch after the update copies what was in the app's own defaults into the group,
once, without overwriting anything already there - otherwise the update would
forget every pin.

The board timeline carries an entry every five minutes for half an hour, so the
times tick down on screen without a new fetch; the traffic widget asks again every
ten minutes, and WidgetKit decides what it grants. Starring a stop, pinning a line,
taking a fix, or downloading the timetable index asks WidgetKit to reload.

The extension compiles the shared `Domain` and `Data` layers and nothing from the
screens, so the rules it applies are the same ones the app applies - and they are
tested in `VdvLiveTests`, not through a widget host.

## Apple Watch

`VdvLiveWatch` is a companion app with one screen: the lines pinned on the phone,
and how late they are. The phone sends the pinned lines over WatchConnectivity as
the session's application context, and keeps them in the watch's own user
defaults, so the map has content before the phone has said anything. The watch
fetches the feed itself, so the phone does not have to be awake or nearby for the
map to be current, and nothing about the vehicles travels between the two.

The crown zooms geometrically - the same proportion per turn wherever you are -
and the two stops either side of the range are the region's own span and about
four hundred metres across. Panning is done with a finger, and the next turn of
the crown starts from wherever that left the map.

```sh
make watch                     # build the watch app on its own
make watchrun                  # build, install and launch it in a watch simulator
make watchshot                 # save one frame of the watch
make watches                   # list watch simulators, then: make watchrun WATCH_SIMULATOR="..."
make watchrun WATCH_ARGS=-watchDelayBands   # one sample per delay colour
```

With nothing pinned the map is empty on purpose, so a simulator needs lines
before there is anything to look at:

```sh
xcrun simctl spawn 'VDV Watch' defaults write cz.ondralinek.VdvLive.watchkitapp \
    favouriteLines -array 358300 764330
```

`WATCH_ARGS=-watchDelayBands` swaps the live feed for one vehicle in each band, so
the four colours can be looked at without waiting for a late bus to drive past.
The simulator also needs the watchOS platform, which Xcode downloads on demand:
`xcodebuild -downloadPlatform watchOS`.

A real watch gets the app through the phone: `make deploy` installs the phone app
with the watch app inside its `Watch` folder, and the phone offers it to the
paired watch. Developer Mode has to be on for the watch as well as for the phone,
and the watch has to be paired, unlocked and near the phone.

## Project layout

```
VdvLive/
  App/            entry point and the one place that builds the live stack
  Domain/         value types: Vehicle, Traction, VehicleDelay, FavouriteLines,
                  the region, and the clusterer that turns vehicles into markers,
                  and the app settings and language
  Data/           the feed client, its request configuration, the decoder, and the
                  pinned-lines and settings stores
  Features/       the map screen, its view model, the pinned lines screen and the
                  settings screen
  DesignSystem/   colours and symbols for domain values
  Resources/      asset catalog (app icon, accent colour)
  Support/        sample data used by SwiftUI previews (#if DEBUG)
  Localizable.xcstrings   English source strings with Czech translations
VdvLiveWatch/      the watch app: the map, its model, and the session that
                   receives the pinned lines from the phone
VdvLiveWidgets/    the home-screen widgets: the board and the starred traffic,
                   plus the stop picker their configuration offers
Config/            the App Group entitlements and the widget's Info.plist
VdvLiveTests/      unit tests plus JSON fixtures captured from the live feed
tools/            the app icon generator, the live mirror page, and the JDF
                  investigation scripts (see docs/timetables.md)
docs/api.md       what the feed returns, as verified against a live sample
docs/timetables.md  what official timetable data exists, how it joins to the
                  live feed, and what the app could do with it
```

The dependency direction is one way: `Features` knows `Domain` and `Data`,
`Data` knows `Domain`, and `Domain` knows nobody. Networking sits behind the
`VehicleFetching` protocol, which is what makes the view model testable without
a network.

## Testing

`make test` runs the unit tests, which cover:

- decoding the feed, including every quirk listed in `docs/api.md`
- the delay sentinel and the `N/a` destination placeholder
- line codes: licence area prefixes, matching a pinned line against `764337`, and
  grouping the running lines by the passenger facing number
- the detail card's HTML: entity decoding, the misspelled accessibility label,
  the stop list, and deriving the next stop from the run
- grouping: the radius, the anchor a group is named after, ordering, dominance,
  and every vehicle ending up in exactly one marker
- pinned lines: normalising what a user types, ordering, persistence through
  user defaults, the pinned filter on the map, and the remembered pinned-only mode
- request construction, including the session cookie being optional
- the API client end to end over a stubbed `URLProtocol`
- view model behaviour: loading, filtering, failure handling and auto refresh
- the settings store: defaults, the five second floor on the refresh interval,
  and writing the language for the next launch
- the scale legend: the round distance it picks per zoom level, how long the bar
  ends up, and the switch from metres to kilometres
- the refresh countdown: progress across the interval, clamped at both ends
- vehicles that go quiet: staying on the map greyed out, leaving on the fifth
  quiet payload, coming back live, and a failed load not counting as news
- coming back to the screen: the grey landing before the request goes out, the
  fetch happening out of cycle, the grey clearing per vehicle, a failed fetch
  leaving the map grey, and a launch not counting as a return
- marker motion: the easing curve, half way being half way, clamping, and that a
  marker which barely moved is not worth animating
- timetables, against real bytes from the official archive: reading the zip
  central directory from a range request, extracting (and nesting) entries,
  parsing a line's JDF files, request stops, and the line-to-entry mapping being
  verified before a timetable is trusted
- the update check: the one byte range request and the date it comes back with,
  a server that ignores the range, the ETag before the date before the size, and
  an index that predates the version being recorded
- offline: what the last launch left is drawn grey rather than as current, the
  mark appears when the feed cannot be reached and goes when it answers again, a
  corrupt payload file is ignored, and the payload is written once a session and
  again when the app goes away
- the string catalogue: both languages ship, the Czech translations are the
  expected ones, and counted strings use Czech plural forms (`1 vozidlo`,
  `3 vozidla`, `12 vozidel`)
- the watch's delay bands: the sentinel staying unknown rather than on time, the
  five and ten minute edges, and every delay of a day landing in one band
- the crown's zoom: the two ends of the range, the span only ever growing, the
  same proportion per step, values outside the range being clamped, and the map
  opening on the region it is about
- the widgets: pinned lines only and never a guess without a position, ordering
  by distance, the radius and the row limit, the rows a board keeps once their
  time has passed, and the copy of the app's defaults into the App Group

## Ship it

The app is in the App Store's shape: a privacy manifest declaring the one required
reason API it uses and no tracking, export compliance answered in the bundle,
single-size icons for the phone and the watch with no alpha channel, and a purpose
string for the position. `VdvLiveTests/AppStoreRequirementsTests.swift` fails if
any of that goes missing, because the upload is the worst place to find out.

An Apple Developer Program membership is what turns any of this into a submission.
Then, once:

```sh
echo B592D69P29 > .team   # the Team ID; not committed. Enrolling upgrades the
                          # personal team in place, so this is often unchanged
make check-release        # team, version, bundle ids, and the identities on this Mac
```

and, for every release:

```sh
make archive              # build/VdvLive.xcarchive, Release, stamped yyMMddHHmm
make upload               # ...and to App Store Connect, into TestFlight first
make shots                # iPhone 6.9" and iPad 13" screenshots
make shots-watch          # and the watch one
```

`docs/ship.md` walks the rest: the app record, the free-app agreement, the privacy
answers, what to write in the review notes, and how `docs/privacy.md` and
`docs/support.md` become the two URLs App Store Connect insists on (GitHub Pages,
`main` / `/docs`).

Three things specific to this app are worth knowing before review:

- **iPad is declared** (`TARGETED_DEVICE_FAMILY = "1,2"`), so iPad screenshots are
  required and review will look at the map on a tablet. Drop to `"1"` if that is
  not wanted.
- **The data is third-party.** The app calls the region's own map endpoint and the
  Ministry's timetable archive; it is not affiliated with either, and it names itself
  as `VdvLive/1.0` in the `User-Agent` rather than dressing as a browser. The review
  notes should say so, and the Acknowledgements screen - which links each source and
  its licence - is what answers the content-rights question.
- **The watch app is reviewed with the phone app** and has to stand on its own —
  it fetches its vehicles itself, so it does.

## Out of scope for now

- Route and line detail, stop timetables, vehicle history
- Translating the feed's own wording: place names, destinations and stop names
  arrive from the feed in Czech and are shown as they come
- Showing the user's own location, and any location permission
- Offline caching beyond what `URLCache` gives us
- Watch complications, and any way to pin a line from the watch itself

The `delay` field is displayed as reported. See `docs/api.md` for why its
meaning for some vehicles is still an open question.
