# NT Business Finder

Search and filter page over Northern Territory businesses found in public sources: NT Government and council tender awards, NT and Commonwealth grant lists, industry awards, news, and the Supply Nation and NTIBN directories.

- `businesses.json`: the public data. Each business has a stable ID (`NTB-xxxxxxx`) that matches column P of the private prospects workbook.
- Eligibility ratings, size tiers, finance signals and evidence notes are **not** in this repository.

## Adding the private fields later

The page can merge private fields by ID from an encrypted file, so they stay unreadable without a password:

1. Keep the private fields file (`{"NTB-xxxxxxx": {"el": ..., "t": ..., "fs": ..., "ev": ..., "val": ...}}`) on your own computer.
2. Run `node encrypt-private.mjs path/to/private-fields.json` and choose a long password.
3. Commit only the `private.enc` it writes, next to `index.html`. An "Unlock full data" button then appears; the password is checked in the browser and never sent anywhere.

On a phone, use `encrypt.html` (same format, runs in the browser, makes no network calls), then upload `private.enc` through GitHub's Add file → Upload files.

Tested end to end: a file made by the script opens in the page with the right password and is refused with a wrong one.

## Search engines

The page carries `noindex, nofollow, noarchive` tags and `/robots.txt` disallows `/data/`, so well-behaved search engines skip it. Anyone with the link can still open it.

The encrypted file is still public, so its safety rests on the password's length. Don't commit the unencrypted file or put the password in the repository.

## Map and regions

`places.json` maps each town or suburb named in `businesses.json` to a point (latitude, longitude), taken from a public suburbs dataset (ABS-based). Businesses are pinned at their town, never a street address. Businesses with no town on record are left off the map. The map loads Leaflet from unpkg and uses OpenStreetMap tiles (no key).

## Refresh, 15 December 2026

- Pulled again: NT Tenders Online awards (Sep–Dec 2026), the Aboriginal Investment NT grants register, NIAA grant listings, Resourcing the Territory, the Aboriginal Tourism Development Support grant, and news and awards (including the 2026 Blak Business Awards and Brolga Awards).
- Matching was re-run, and split records for the same business were joined. Old ids still open through `meta.mv`.
- `nw` marks rows that are new (2) or updated (1) in this refresh. Both show in the Signal filter.
- `lx` marks a town taken from the business name, used only for the map when no address was found.
- New rows have no private fields until `private.enc` is made again on the encrypt page.

## Update, 16 December 2026

- More sources: council and Power and Water contract awards, Defence NT, NIAA contracts, AINT executed-grants reports, land council news, Desart, ALPA, Outback Stores and ILSC.
- `ai` marks a business with a grant on Aboriginal Investment NT's own published grant lists ("AINT funded" tag and filter).
- `wb` is the business's own website and `lg` a logo or site icon on that site, both checked by hand. Logos load from the business's site with no referrer; if one fails, the initials show.
- The detail view shows a funding-by-year bar chart when a business has more than 3 grants or tenders with a value.
- ABNs were checked with the ABN check-digit rule. ABN Lookup blocks automated checks, so status, GST and entity details still open per business through the ABN Lookup link.

### 16 December 2026 (later)
- Duplicate grant and tender entries removed (173 across 167 businesses): same type, year and amount with matching description or date. One entry kept, with both source links (`us`).
- Watch points (`fx`) on 11 businesses from public news, shown as a ! on cards, a box in the detail view and a "Watch point" signal filter.
- News tab: every News item across the filtered businesses, newest first, with date, list, region, business (opens its details) and source.
- UI refresh: warm palette with orange accent, pill search, solid tabs, borderless cards with soft shadows, compact 4-up stats on phones; light and dark.
- Colours aligned to Aboriginal Investment NT's website palette (black, ochre #cf8a1f, sand #ffc872), no logo or name.
- 16 Dec 2026: merged 40 grants listed under both NTAIC and AINT names (same funder after the name change); NTAIC-era grants count as AINT funded.
- 16 Dec 2026 (late): Tiwi Plantations added; Intract and Miwatj news; cards show funding totals and fewer tags; back-to-top button.
- Dec 16 night pass: NTG homelands housing contracts, AINT approved grants list, art centres, ranger hosts, NT export award winners; 23 new businesses, 31 updated. List count now shows the funding total of the current view; CSV adds AINT and watch-point columns.
- Dec 16 third pass: ORIC administrations, deregistrations and prosecutions as watch points; Desart and ANKA art centres; IVAIS 2026-27 and arts grants; Tourism NT Aboriginal tourism grants; NTG contracts and 2026 NT industry awards. 34 name-variant duplicates merged.
- Dec 17 fourth pass: council contract registers (Darwin, Palmerston, Roper Gulf, Barkly, Alice Springs, Central Desert, East Arnhem, MacDonnell, Tiwi), IBA/ILSC/land council items, native title bodies, NT insolvencies and business news. Funding totals now count only grants and contracts.
- Dec 17 fifth pass: NTG awarded contracts Aug to Dec 2026 (tendersonline), Litchfield, Katherine, West Arnhem, West Daly and Victoria Daly council awards, ABC Alice Springs and Katherine briefings, 2026 Brolga winners.
- 17 Dec 2026: interstate NT presence check. Of 169 interstate entries, 41 have a confirmed NT office (tagged "NT office" and moved to their NT region), 62 none found, 66 unclear. Each shows its check result and source. ABN Lookup was not reachable for this check.
- 17 Dec 2026: interstate home towns (e.g. Cairns for The Mob Group, from its Supply Nation listing address) no longer show as a map location; they show as "Based in". Confirmed NT offices now map to their NT town. Fixed Cossack and Wickham pins, which had been placed in WA instead of the NT.
- 17 Dec 2026: second, deeper check of all 169 interstate entries: 39 NT office confirmed, 43 NT work or links but no office, 65 none, 22 unclear. Juju Athletic (Tennant Creek, ORIC) and Prodigy Gold (Darwin) moved to NT regions. Home towns show as "Based in".
- 17 Dec 2026: new Home view (chosen dashboard-first design): totals, region chart, top by grants and tenders, latest updates; bottom tab bar on phones.
