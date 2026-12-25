# Star Show

A small learning game. The page itself is in `docs/`.

## Putting out a new build
1. Save the approved page as `src/live.html` (never committed).
2. `npm i --prefix work esbuild @fontsource/andika @fontsource/bagel-fat-one`
3. `python3 tools/make_home.py src/live.html docs` (it stops by itself if the game changed somewhere it does not expect)
4. Run `tools/test_home.py` against a save in `private/save.txt`, then commit `docs/` and push to `main`.
5. Open the page and check that `version.json` shows the new build. Devices pick it up the next time they open the game online.

## Rules
- Only builds that have been approved go here.
- No names, saves or codes in this project. `private/`, `src/` and `work/` stay out of it.
- Saves live on the device under `starshow.v3`. Another game on this same address needs its own save name.
