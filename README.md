# Practical Exam

Study app for the German class B practical driving exam in east Berlin (Lichtenberg, Marzahn). Rules in Turkish, technical questions in German and English, basic manoeuvres, unclear situations, and a map with speed limits, the exam routes and photo pins.

## Open it

Double-click `app/open-in-browser.html`. Pins are read only there.

## Use it in Claude, with editable pins

Give Claude this repository (or the zip) and write:

> Read CLAUDE.md and publish the app folder as a new artifact.

In the artifact you can add, change and delete pins and photos. These changes are saved in the artifact, not in this repository.

## Change the map

Ask Claude, or run the script (Python 3):

```
python3 tools/map.py find "Siegfriedstr"
python3 tools/map.py limit 50 8123
python3 tools/map.py route 8123
python3 tools/map.py add "New Street" 30 52.5260,13.5328 52.5265,13.5340
python3 tools/build_browser.py
```

The ids come from `find`.

## Another city

1. On https://overpass-turbo.eu run this query with your own start point (three times the same numbers), then Export, raw OSM data (JSON):

```
[out:json][timeout:120];
(way(around:7100,52.5260,13.5328)[highway];
 way(around:7100,52.5260,13.5328)[railway];
 way(around:7100,52.5260,13.5328)[~"^(natural|leisure|landuse)$"~"^(water|wood|park|forest)$"];);
out geom;
```

2. `python3 tools/map.py import export.json 52.5260,13.5328`
3. Put `[]` into `app/pins.json` and empty `app/photos` to start without the Berlin pins.
4. `python3 tools/build_browser.py`

Streets without a limit in OpenStreetMap are grey. Set them with `map.py limit`.

## Good to know

- Speed limits and rules are from December 2026 and can be wrong or out of date. The signs on the road count.
- Map data: OpenStreetMap contributors (ODbL), Overture Maps, TomTom. Keep this credit.
- Some photos are Google Maps and Street View screenshots, and some show number plates or people. Keep the repository private, or remove them first.
