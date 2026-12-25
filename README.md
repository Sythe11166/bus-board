# Auckland transit board

Auckland's trains, rapid buses and every frequent bus route as lights on train-map style boards, inspired by [Kea Studios' LED rail maps](https://keastudios.co.nz).

- **Live view:** type an Auckland Transport API key on the page. It stays in that browser and goes only to Auckland Transport. Positions update every 30 seconds, and stop while the page is hidden.
- **Timetable view:** an estimate from the weekday timetable, no key needed.
- **Pick a route** to dim the rest. Arrows show which way each bus is heading. Tap a light to see the bus.

Never put a key in this repo: it is public.

Six parts, one tab each: Rapid transit (`#rapid`, laid out like Auckland Transport's rapid transit map), Central, North (`#north`), West (`#west`), South and East (`#south`) and Waiheke (`#waiheke`). Central's timetable comes from Auckland Transport's first and last trips, gaps and trip times. The others are rounder guesses.

## Files
| Path | What |
| --- | --- |
| `index.html`, `board.css`, `board.js` | The page. Its security policy lets it talk to itself and `api.at.govt.nz` only |
| `start.js` | The tabs: picks the part of the network and loads its map file |
| `areas/*.js` | The same as `network.js` for the other parts. Made by `AREA=north python3 build.py` in `tools/`, don't edit by hand |
| `days.js` | Weekday, Saturday, Sunday or public holiday, and the weekend estimate. `MATARIKI` needs new dates after 2038 |
| `network.js` | Central's lines, lights, names and the timetable estimate. Made by `tools/build.py`, don't edit it by hand |
| `tools/isthmus.py` | Central's streets, routes, layout and interchanges |
| `tools/rapid.py`, `north.py`, `west.py`, `south.py`, `waiheke.py` | The other parts: places, streets, services, colours, and `PIN` = where each line's stop sits at an interchange. `areakit.py` turns them into streets and trips, from Auckland Transport's lines in `official_areas.py` |
| `tools/net.py` | Loads the part named by `AREA` (Central if none) and the shared geometry |
| `tools/lay.py` | Gives each route a lane it keeps on shared streets. Writes `lane.json`. Only needed when streets change |
| `tools/build.py` | Draws the lines, dots, line ends, outlines and names |
| `tools/check_routes.py` | Compares the streets with Auckland Transport's route lines in `official.py` |
| `tests/board_test.py` | The whole board with a pretend Auckland Transport. Must print `board ok` |
| `tests/stress.py` | Broken data, bad connections, a full day, random tapping, hours left running, a slow phone, every screen size. Must print `stress ok`. GitHub runs both tests on every push, in Chrome's engine and in the one iPhones and iPads use |

## Drawing rules (the test checks these)
1. Lines are straight or at 45°, solid, and pass cleanly over each other.
2. Lights share one grid. Where lines run side by side, a row has a light on every line or on none.
3. No light on a crossing, and none squeezed into a corner.
4. Every line finishes in a round end holding a light, clear of other lines.
5. Where several lines meet, each gets a white bead with its colour in the middle, on one of its own lights. Beads side by side merge inside one black outline, and one straight link joins any that sit apart, never bent and always centre to centre (the spots are set by hand in `HUBS`, tools/build.py). A bus there is the same symbol as anywhere else (its colour round a white centre, a white ring for two or more), filling the bead.
6. A place name sits beside a line that stops there, and touches nothing.
7. Route labels are spread evenly along their route, about as far apart as the 22's, never over a corner, a fork or another line.

## Changing a route
Edit the part's file (`tools/isthmus.py` for Central), then with `AREA` set from `tools/`: `python3 lay.py`, `python3 build.py`, `python3 check_routes.py`, and `python3 ../tests/board_test.py`. Look at the picture too.

## Accuracy
Checked on 25 December 2026 against Auckland Transport's open route data, updated 20 December 2026: 733 of 734 corner points are within 150 m, and the other is 183 m away. That covers the 64's September 2026 change and the 25B's December 2026 extension. The page shows a bus up to 200 m from its line. Trip times for several routes are estimates, and only the 24B and 24R use their full timetable. Not yet tried with real buses.

Contains Auckland Transport data. Fonts: Inter, SIL Open Font License (`fonts/LICENSE.txt`).
