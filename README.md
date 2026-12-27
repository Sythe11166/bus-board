# Isthmus bus board

Every all-day frequent bus route on Auckland's isthmus as lights on a train-map style board, inspired by [Kea Studios' LED rail maps](https://keastudios.co.nz).

- **Live view:** type an Auckland Transport API key on the page. It stays in that browser and goes only to Auckland Transport. Positions update every 30 seconds, and stop while the page is hidden.
- **Timetable view:** Auckland Transport's published departures for weekdays, Saturdays, Sundays and public holidays, no key needed.
- **Pick a route** to dim the rest. Arrows show which way each bus is heading. Tap a light to see the bus.

Never put a key in this repo: it is public.

The earlier version with six parts of the network (trains, North, West, South and East, Waiheke) is in this repo's history at commit `bbcec22`.

"Full screen" shows just the map, clock and tapped light, and keeps the screen awake. Where a browser has no full screen (iPhone), the map fills the window. The bus beside the title is our own drawing from GlanceOS, not Auckland Transport's logo.

## Files
| Path | What |
| --- | --- |
| `index.html`, `board.css`, `board.js` | The page. Its security policy lets it talk to itself and `api.at.govt.nz` only |
| `days.js` | Weekday, Saturday, Sunday or public holiday. `MATARIKI` needs new dates after 2038 |
| `network.js` | The lines, lights, names and timetables. Made by `tools/build.py`, don't edit it by hand |
| `tools/isthmus.py` | The streets, routes, layout and interchanges: `HUBS` are set by hand, `MEET` lists places build.py joins by itself |
| `tools/timetable.py` | Auckland Transport's departures and trip times, typed from its timetable PDFs. `usual.json` has trip times for the four routes whose pages give none, and the 24s' speed along the way |
| `tools/net.py` | The geometry the other tools share |
| `tools/lay.py` | Gives each route a lane it keeps on shared streets. Writes `lane.json`. Only needed when streets change |
| `tools/build.py` | Draws the lines, dots, line ends, outlines and names |
| `tools/check_routes.py` | Compares the streets with Auckland Transport's route lines in `official.py` |
| `tests/board_test.py` | The whole board with a pretend Auckland Transport. Must print `board ok` |
| `tests/stress.py` | Broken data, bad connections, a full day, random tapping, hours left running, a slow phone, every screen size. Must print `stress ok`. GitHub runs both tests on every push, in Chrome's engine and in the one iPhones and iPads use |

## Drawing rules (the test checks these)
1. Lines are straight or at 45°, solid, and pass cleanly over each other.
2. Every line has a light about every 0.8 of a unit from end to end. Where lines run side by side their lights share rows. The only longer gaps are where a line passes under others.
3. Where lines cross, the one that is bending goes over the straight one, so a curve reads as one stroke (`BENDS` and `BELOW` in tools/isthmus.py are the exceptions). Lines meet colour on colour, with no gap cut, so the one underneath never goes blank. No light on a crossing (unless it is an interchange), and none hidden by a route number.
4. Every line finishes in a round end holding a light, clear of other lines.
5. Where several lines meet, each gets a white bead with its colour in the middle, on one of its own lights. Beads side by side merge inside one black outline, and one straight link joins any that sit apart, never bent and always centre to centre (the spots are set by hand in `HUBS`, or found by build.py for `MEET`). A bus there is the same symbol as anywhere else (its colour round a white centre, a white ring for two or more), filling the bead.
6. A place name sits beside a line that stops there, and touches nothing. Names come in two levels (`MAIN` is bigger and white), and places buses only pass (`PASS`) aren't written, only used when you tap a bus. A yellow badge marks the places in `TRAIN` and `FERRY` (tools/isthmus.py), where a train station or ferry terminal is about 300 m away at most.
7. Route labels sit beside their line, spread evenly along it, about as far apart as the 22's, never over a corner, a fork or another line.
8. The Waitematā Harbour is waves only just lighter than the board (`tools/texture.py`). The shoreline follows the real one (Whau River, Rosebank, Pt Chevalier, downtown, Hobson Bay, Tāmaki Drive, Glendowie), checked against OpenStreetMap. The waves stop short of every route, name and number, and never move.

## Changing a route
Edit `tools/isthmus.py` (streets) or `tools/timetable.py` (times), then from `tools/`: `python3 lay.py`, `python3 build.py`, `python3 check_routes.py`, and `python3 ../tests/board_test.py`. Look at the picture too.

## Accuracy
Checked on 25 December 2026 against Auckland Transport's open route data, updated 20 December 2026: 733 of 734 corner points are within 150 m, and the other is 183 m away. That covers the 64's September 2026 change and the 25B's December 2026 extension. The page shows a bus up to 200 m from its line. 

Timetables were read on 27 December 2026 and hold until Auckland Transport changes them. Departures are the published ones, but the City, Inner and OuterLink publish only first and last buses and how often they run, so those are evenly spaced. Where a bus is between its first and last stop is worked out from the trip time, so it can be a stop or two out. Interchanges join routes that stop within about 220 m of each other. Not yet tried with real buses.

Contains Auckland Transport data. Fonts: Inter, SIL Open Font License (`fonts/LICENSE.txt`).
