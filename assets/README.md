# Profile graphics

Every graphic is a window onto one sky, the same one [ashtonlong.github.io](https://ashtonlong.github.io/) flies through. Reading the profile top to bottom is the flight, nine stops from night in the hero to sunrise at the contact line.

## Design

- **Sky.** The six sky keyframes (night, high cloud, pre-dawn, first light, sunrise, morning) are copied from the portfolio's `main.js` into `sky.py`. Each panel picks an hour between them, so the colours on the profile and the site can never drift apart by hand.
- **Colour.** Night `#0A1424`, cloud `#1C2C4C`, pre-dawn `#4B4370`, first light `#EFC9A0`, morning `#DCE4EC`, star `#F2F5F9`. First light is the only warm colour and it has one job: it marks whatever is live. The takeoff lights, the drone, a held key, the source of a card, a nerve signal, a drawn game, the dawn.
- **Type.** Jost Light and Regular (SIL Open Font License, in `fonts/`), set with HarfBuzz and converted to outlines, since GitHub does not load fonts inside images.
- **Ground.** The grid of capture points uses the portfolio's projection. A row at depth `dz` is the unit row scaled by `1/dz` about the vanishing point, so each row is one path under one scale animation, and the grid drifts toward you one row every eight seconds.
- **Figures.** The project drawings are the portfolio's own, redrawn as constellations: fine star-white lines with stars at the points that matter. Drawfish is not on the portfolio, so its board is drawn here in the same hand. A figure stays put and one small thing moves through it.
- **Route bar.** The line of dots at the top of every panel is the portfolio's route bar. The lit dot is where you are in the flight. Small tracked capitals either side name the chapter (Projects 01/05, Toolkit, Activity, Contact) and the sky at that stop (Night, Late night, High cloud, Moonset, Pre-dawn, Blue hour, First light, Daybreak, Sunrise), so the README needs no Markdown headings. The early skies each carry the one thing their name promises: a lift on the horizon, high cirrus, the moon going down.
- **Panels.** Project panels follow the portfolio's project layout: a meta line (first light only for current work), the name, one line, the stack, and a link cue. Current work leads, a size up from the rest; after it the figure and the text swap sides from one project to the next.
- **Grain.** A small PNG tile of film grain sits over each panel. It breaks up banding in the dark gradients.
- **Motion.** CSS keyframes plus one SMIL path, which run inside `<img>`. `prefers-reduced-motion` stops everything on a complete frame. The panels carry their own background, so they read the same on GitHub's light and dark themes.

## Graphics

- `hero.svg`: night. Name and role over the ground of capture points; approach lights run down the centre line to the status once a loop.
- `projects/scanair.svg`: a survey area and its serpentine route. A light flies the route, capture points come on behind it, then the site blooms out of Gaussian splats and resolves into roofs and trees.
- `projects/flow.svg`: a key is held, speech moves as a waveform, and on release the words land at the caret.
- `projects/ankigpt.svg`: a page of notes is read line by line, sparks carry it to a stack of cards, a question and its answer are written on the front card, and the answer is traced back to the line it came from.
- `projects/fruitfly.svg`: a fruit fly the way a star atlas draws its figures, a faint outline with a constellation over it. Here the constellation is the fly's nervous system: eyes and antennae to the brain, down the nerve cord, out to the legs and wings. Signals travel that route.
- `projects/drawfish.svg`: a chessboard drawn in stars, from Drawfish's own demo. It is a queen up, but its bishop checks from h7, steps back to d3 and checks again; the position comes round a third time and the game is drawn, half a point each.
- `toolkit.svg`: the toolkit as a star chart, in three magnitudes: what I reach for first, often, and also.
- `activity.svg` (CI): daybreak. Each day of the past year is a star in the calendar's grid, brighter on busier days; the weekly totals stand as a ridge on the horizon, one peak under each column.
- `contact.svg`: sunrise, where the flight lands. The runway lights run out to meet the sun, and the contact line.

Each graphic has a `-mobile` layout that the README selects below 600px.

## Regenerate

From the repository root:

```sh
python -m pip install -r assets/requirements.txt
python assets/generate.py
```

`generate.py` writes the hero, the project panels, the toolkit and the contact panel; commit them alongside the script. Output is deterministic.

The activity graphic is not committed. `.github/workflows/activity.yml` runs `activity.py` every hour and on every push to `main`. When the drawing has changed it publishes `activity.svg` and `activity-mobile.svg` to the `output` branch, and each scheduled run re-enables the workflow so GitHub does not switch it off after 60 quiet days. To draw it locally:

```sh
GITHUB_TOKEN=$(gh auth token) python assets/activity.py --out dist
```
