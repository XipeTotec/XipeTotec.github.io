# xipetotec.github.io

Browser games and apps, served with GitHub Pages at https://xipetotec.github.io/

| Page | What it is |
| --- | --- |
| [`index.html`](https://xipetotec.github.io/) | Home page that links to everything below |
| [`settings.html`](https://xipetotec.github.io/settings.html) | Site settings: pick the colours (Match my phone, Mangrove or Night water), saved on the device |
| [`data/nt-business/`](https://xipetotec.github.io/data/nt-business/) | NT Business Finder, a search and filter page over Northern Territory businesses from public tenders, grants, news, awards and directories (data in `businesses.json`; eligibility and finance notes are kept out of the public data, see `data/nt-business/README.md`) |
| [`meridian.html`](https://xipetotec.github.io/meridian.html) | Meridian, a world map quiz |
| [`outline.html`](https://xipetotec.github.io/outline.html) | Outline, a daily country-shape guessing game with border distance and direction hints, practice by region, and capital and flag bonus questions. Country shapes come from Natural Earth (public domain) and flags from flagcdn |
| [`borderline.html`](https://xipetotec.github.io/borderline.html) | Borderline, a 60-second geography quiz: name a country that borders both of two countries, with a map of the pair and a best score per region |
| [`higher-or-lower.html`](https://xipetotec.github.io/higher-or-lower.html) | Higher or Lower: pick which of two countries has more people, area or coastline and keep a streak going |
| [`capital-chain.html`](https://xipetotec.github.io/capital-chain.html) | Capital Chain: each capital city must start with the last letter of the one before, with an optional clock and hints |
| [`manifest.html`](https://xipetotec.github.io/manifest.html) | Manifest: name a country from a block chart of its five biggest exports in six guesses, with distance and direction for each guess and clues (export earnings, biggest buyers, region) that unlock with misses. Daily and free play. Export data from the CIA World Factbook in `geo/exports.js` |
| [`rungs.html`](https://xipetotec.github.io/rungs.html) | Rungs, a word ladder game: Daily Climb with past ladders to catch up on, Levels, Endless, Sprint, Par or Bust and Marathon, light and dark themes |
| [`wordl/`](https://xipetotec.github.io/wordl/) | Wordl, a five-letter word game: Daily word, past puzzles to catch up on, endless Classic runs (Easy, Normal, Expert), levels and tiered badges, light and dark themes |
| [`history.html`](https://xipetotec.github.io/history.html) | Year by Year, a history dates quiz (events load from `history-events.json`) |
| [`bescaled.html`](https://xipetotec.github.io/bescaled.html) | Bescaled, a cartoon fishing swap-and-match game: swap lures and shells on a tackle-box grid, match three or more, make rips, nets and whirlpools, swap specials together for combos, plan with a next-drop preview, and chase three bounties per trip for extra casts. Each trip has weather conditions and a two-perk loadout; line tension to bank before it snaps; baitfish that draw predators; weed and rock snags; and tides that slide the top rows. Second casts for specials made by a swap, a charge meter and one-time power for each lure, treasure chests to sink, spreading algae, stinging jellyfish, and a Spots campaign of five regions with 12 spots each (hard spots, a boss fish to wear down in every region, goals and up to three stars), plus a weekly water with a twist and an angler level that unlocks perks, a third perk slot and tackle-box colours. Daily trip (same box for everyone, 25 casts), free trips, an Endless dive (go deeper every few catches, with more snags, predators and faster algae, a new perk every 5 depths, and the best depth and fish count on the Stats page), a gaff power-up and a logbook |
| [`tides.html`](https://xipetotec.github.io/tides.html) | Nightcliff Tides, a tides, fishing and weather dashboard |

Each page is a single self-contained HTML file (Wordl lives in its own folder as `wordl/index.html`), except that Borderline, Higher or Lower and Capital Chain share `geo/data.js` (country data: Natural Earth shapes and borders; CIA World Factbook population, area and coastline; Manifest also loads `geo/exports.js`), `geo/common.js` and `geo/common.css`. On the home page, Outline and these three sit together as smaller cards under Geography quiz. Pushing to `main` deploys the site through `.github/workflows/pages.yml`.

The site look ("Tide chart": Fraunces headings, Nunito Sans text) lives in `site.css` and `site.js`. Each page loads both first in `<head>`. `site.js` sets `data-colour` (mangrove or night) and `data-page` on `<html>` and keeps each game's own light/dark switch in step; `site.css` points each page's colour variables at the shared tokens. Meridian, Nightcliff Tides and NT Business Finder keep their own looks for now.

The smoking games (Dragger, Tar Works, Pack Attack, Candy Sto', Spare One?) each have a two-track soundtrack from `music/`, about ten minutes long, streamed by `music.js`. It starts off, loads only when the music button (`#mus`) is tapped, and keeps one on/off choice for all of them in `localStorage` (`xp-music`). `data-tracks` on the script tag lists the files to play in order.

`radio.html` is State Radio, a player for all nine tracks in `music/`. To add one, put the MP3 in `music/` and add a line to the list at the top of its script.

The homepage footer shows a version number: the count of commits on `main`, stamped by the deploy workflow in place of `<!--version-->` in `index.html`.

`spareone.html` is Spare One?, a first-person street game. Its people, their traits and their conversations are in the `PEOPLE` list. Their pictures are in `img/spareone-people.png`: 120 by 236 pixels a frame, 12 across, three frames each (two steps, then standing), in the order of `ORDER`. The people are written in `tools/spareone/strangers.txt`, with their hats and gear in `west.txt` beside it. From `tools/spareone`, `python3 horror.py` draws the sheet, then `python3 integrate.py` puts the words into the page. It needs numpy and Pillow. The board game inside it (rules, stakes, borrowed parts, the four who block the road, fires and happenings) starts at "the board under the talk" in the page. `cast.txt` says which rule each stranger breaks and which piece they carry. `SKEW` evens out how hard each rule is. Both sides have lives, and a row takes one. `WANT` says what each borrowed piece costs you on the street, `GROUND` and `wilds()` draw the later stretches, and the daily street is seeded by date in `seed()`. Walks are kept in the browser as `spare-one-run`, and the ledger as `spare-one-ledger`.

To add a new game, put its HTML file in the root and add a card for it in `index.html`.
