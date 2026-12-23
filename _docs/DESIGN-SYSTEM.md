# Design system

The site is static HTML. `_src/build.py` writes the pages, `_src/design.py` holds the shared parts, `css/site.css` the styles, `js/site.js` the behaviour. No framework and no build tool besides Python.

## Rules
1. **A filled yellow button means "get help":** call, text or request. Nothing else is filled yellow.
2. **Black areas are for acting, white areas for reading.** Header, first screen, problem list, page headers, closing block and footer are black.
3. **ABR's own photos are the only other colour.** No stock photos, drawings, gradients or dark layers over photos.
4. **Say the problem before the service.** "My car won't start", then "Battery boost".
5. **Lines separate things.** Shadows are only for menus and the photo viewer, because they float.
6. **One pair of call and text buttons per screen.** On phones the bottom bar appears when the page's own pair leaves the screen.
7. **No claim without a source.** No prices outside `/towing-rates.html`, no promised arrival time, no "cheapest", no rating without its date.

## Values (`:root` in `css/site.css`)
| Name | Value | Use |
|---|---|---|
| `--black` | #000 | Acting areas. Same black as the logo |
| `--asphalt` | #1b1b1b | Panels on black |
| `--yellow` | #ffc21a | Help buttons, problem icons, stars |
| `--concrete` | #f3f3f2 | Second reading background, side panels |
| `--text`, `--text-2` | #1a1a1a, #4d4d4d | Text on white |
| `--on-black-2` | #c9c9c9 | Quiet text on black |
| `--r`, `--r-s` | 8 px, 5 px | Corners |
| `--section` | 36 to 60 px | Space above and below a section |
| `--header`, `--bar` | 60 or 72 px, 76 px | Heights that anchors and the page end depend on |

**Type:** Overpass, weights 400 to 800, one file on our own server (`fonts/`, open licence in `fonts/OFL.txt`). `font-display: optional`: if it is late, the phone's own font stays and nothing jumps. To add characters use `_src/make_font.py` and give the file a new name.
**Icons:** `ICONS` in `design.py`, from Tabler (MIT), plus three drawn for this site: tow, flatbed, stuck.
**Widths:** 320 to 1920 px. Changes happen at 480, 600, 700, 900 and 1100 px. The full menu starts at 1100 px.

## Parts (`_src/design.py`)
| Part | Use it for |
|---|---|
| `page_hero(trail, h1, lead, buttons, photo, caption)` | The header of every inner page |
| `actions(first=True)` | The call and text pair. `first=True` marks the pair that the phone bar waits for |
| `problem_tiles()`, `service_groups()` | The homepage chooser. Content in `PROBLEMS`, `SERVICE_GROUPS`, `GROUP_TEXT` |
| `service_rows()`, `related_panel()` | Lists of services with one line each. `RELATED` sets which |
| `area_tiles()`, `area_items()`, `city_links()` | Areas. Mississauga always first |
| `glance(rows)` | Short facts at the top of a city page |
| `faq_block(faqs)` | Questions that open. The same texts feed the structured data |
| `plate()` | The Ontario certificate number |
| `gallery_section()`, `page_photo(path)` | Photos from `gallery` in `site.json` |
| `closing(...)` | The last block on a page |
| `header()`, `footer()`, `callbar()` | On every page |

## How to
- **Add or change a service:** `SERVICES` and `SUMMARIES` in `build.py`; its name, icon, group and neighbours in `design.py`.
- **Add a city:** `service_areas` in `site.json`, its texts in `_src/areas.py`, its region in `REGIONS`. Only with facts that are true for that city.
- **Add a photo:** two files in `img/photos` (full and `-640`, both WebP, no location data, plates covered), one line in `gallery` with alternative text and the pages where it is the header photo. `crop` (`high`, `upper`, `middle`) keeps the vehicle in view on phones. `"page_only": true` keeps a photo off the homepage gallery, which is for trucks and tows.
- **Change the cover:** `hero_photo()` and `COVER_ALT` in `build.py`, three files in `img/hero` (desktop 1120 x 810, phones 800 x 429 and 480 x 258) and `img/share-cover.jpg` (1200 x 630) for shared links. Give new files new names. The door logo and the certificate number must stay in view at 320, 390, 900 and 1920 px.
- **Change css or js:** raise `ASSET_VERSION` in `build.py`, or returning visitors keep the old file.
- **Before every commit:** `python3 _src/build.py`, then the checks below.

## Checks
```
python3 _src/validate.py
python3 _src/test_towing_rates.py
python3 _src/test_indexnow.py
python3 _src/cloudflare_build.py && node _src/cloudflare-test.mjs
python3 -m http.server 8000 &   # then:
npm install --no-save playwright@1.56.1 axe-core@4.14.1
CHROME_PATH=$(command -v google-chrome) node _src/browser-test.cjs
```
`_src/ux-test.cjs` runs inside the browser test. It holds the promises of this design: call and text within one tap at every scroll position, every service and city within two taps, controls of at least 44 px, menus and photo viewer by keyboard, everything reachable without scripts, no accessibility faults on any page.
