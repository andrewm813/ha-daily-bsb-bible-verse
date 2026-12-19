# Daily BSB Bible Verse

A [Home Assistant](https://www.home-assistant.io) custom integration that
shows a different Bible verse every day from the **Berean Standard Bible
(BSB)**. The verse is selected pseudo-randomly for each local date, and
the selection system guarantees that **no verse repeats within a calendar
year**.

The integration creates exactly two sensors:

| Entity ID | State |
|---|---|
| `sensor.daily_verse` | Today's verse text |
| `sensor.daily_verse_reference` | Where the verse comes from, e.g. `Matthew 10:10` |

The verse text is bundled with the integration, so after installation it
works completely offline — no API key, no account, and no internet
connection are needed at runtime.

## Screenshots

Screenshots are placeholders for now and will be added in a future update:

| View | Screenshot |
|---|---|
| Dashboard card showing verse and reference | *Placeholder — screenshot to be added* |
| Device page with both sensors | *Placeholder — screenshot to be added* |
| Entities list (`sensor.daily_verse`, `sensor.daily_verse_reference`) | *Placeholder — screenshot to be added* |

## Features

- **Two sensors:** `sensor.daily_verse` (verse text) and
  `sensor.daily_verse_reference` (Bible reference).
- **No repeats within a calendar year:** each year's verses are a seeded
  permutation of the whole verse pool, so every day gets a different
  verse (see [How the yearly no-repeat system works](#how-the-yearly-no-repeat-system-works)).
- **Changes at local midnight:** based on Home Assistant's configured time
  zone; the same verse is shown all day, across restarts.
- **Offline and self-contained:** the BSB verse text is bundled in the
  integration. No cloud service, account, API key, or network calls at
  runtime.
- **Useful attributes:** both sensors expose the reference, verse text,
  book, chapter, verse number, translation, date, day of year, and pool
  size as attributes (see [Sensor documentation](#sensor-documentation)).
- **Grouped as one device:** both sensors appear under a single
  "Daily BSB Bible Verse" device in Home Assistant.
- **Nothing to configure:** one confirm step in the config flow, no
  options, no credential prompts. Only one instance can be added.

## Requirements and compatibility

- **Home Assistant 2024.11.0 or newer** (declared as the minimum version
  in `hacs.json`; the integration uses `runtime_data`, introduced in
  Home Assistant 2024.11).
- Developed and tested with **Home Assistant 2026.2.3**.
- [HACS](https://hacs.xyz) is optional — manual installation is supported
  (see below).
- No Python package dependencies: the integration ships no `requirements`
  and uses only Home Assistant/Python standard functionality plus its
  bundled data file, so it runs on any Home Assistant installation type
  (Container, Core, Supervised/OS, etc.).

## Installation

### HACS installation (recommended)

This integration is available in the **default HACS store**:

1. In Home Assistant, open **HACS → Integrations**.
2. Find **Daily BSB Bible Verse** in the integrations list (use the search
   box at the top if needed) and click it.
3. Click **Download** to install it.
4. Restart Home Assistant if HACS prompts you to.
5. Continue with [Integration setup](#integration-setup).

> Installing as a **custom repository** also works, if you prefer to track
> this repository directly: **HACS → Integrations → ⋮ → Custom
> repositories**, add `https://github.com/andrewm813/ha-daily-bsb-bible-verse`
> with category **Integration**, then download **Daily BSB Bible Verse** as
> above.

### Manual installation

1. Download this repository (GitHub **Code → Download ZIP**) or clone it:
   `https://github.com/andrewm813/ha-daily-bsb-bible-verse`
2. Copy the **`custom_components/daily_bible_verse`** folder — including
   `verses.tsv` and `manifest.json` — into your Home Assistant
   configuration's `custom_components` directory, so the result is:

   ```text
   config/custom_components/daily_bible_verse/manifest.json
   config/custom_components/daily_bible_verse/verses.tsv
   config/custom_components/daily_bible_verse/sensor.py
   ... (the rest of the folder)
   ```

3. Restart Home Assistant.
4. Continue with [Integration setup](#integration-setup).

## Integration setup

1. Go to **Settings → Devices & services**.
2. Click **Add integration** (bottom right) and search for
   **Daily BSB Bible Verse**.
3. Submit the confirmation form. There are no fields to fill in and no
   further settings afterwards.
4. The integration creates one device ("Daily BSB Bible Verse") with two
   sensors, by default:
   - `sensor.daily_verse`
   - `sensor.daily_verse_reference`

Only **one** instance can be configured. Trying to add it a second time
aborts with `single_instance_allowed`, because one pair of sensors always
shows the same daily verse. If the default entity IDs are already taken
for example by a template sensor you created yourself, Home Assistant
suffixes the new ones (e.g. `sensor.daily_verse_2`); you can rename
entity IDs under **Settings → Devices & services → Entities**.

> **Upgrading from v1.0.1 or earlier:** the default entity IDs changed from
> `sensor.daily_bible_verse` / `sensor.daily_bible_verse_reference` to the
> shorter IDs above. Existing installations keep their current entity IDs
> automatically (Home Assistant preserves registered entity IDs, and this
> integration's unique IDs are unchanged, so no history or automations are
> lost). To adopt the new IDs, rename the entities under
> **Settings → Devices & services → Entities**, or remove and re-add the
> integration. New installations get `sensor.daily_verse` and
> `sensor.daily_verse_reference` by default.

### Example dashboard card

```yaml
type: markdown
content: >-
  {{ states('sensor.daily_verse') }}

  — **{{ states('sensor.daily_verse_reference') }}** (Berean Standard Bible)
```

Both sensors can also be added to a plain **Entities** card.

## Sensor documentation

Both sensors describe the same verse for the current local date. They are
refreshed when the integration is set up and again at local midnight;
there is no polling interval and no “next verse” action.

### `sensor.daily_verse`

| Field | Value |
|---|---|
| Name | Daily Bible Verse |
| State | The verse text for today |
| Example state | `Take no bag for the road, or second tunic, or sandals, or staff; for the worker is worthy of his provisions.` |
| Example reference (attribute) | `Matthew 10:10` |

### `sensor.daily_verse_reference`

| Field | Value |
|---|---|
| Name | Daily Bible Verse Reference |
| State | Where today's verse comes from, as `Book Chapter:Verse` |
| Example state | `Matthew 10:10` |
| Example verse text (attribute) | `Take no bag for the road, or second tunic, or sandals, or staff; for the worker is worthy of his provisions.` |

(The examples above are the verse selected for 2026-12-08 with the
bundled data.)

### Attributes

Both sensors carry the same attributes:

| Attribute | Type | Description |
|---|---|---|
| `reference` | string | Full reference, e.g. `Matthew 10:10` |
| `verse_text` | string | The full verse text |
| `book` | string | Book name, e.g. `Matthew`, `1 Samuel`, `Psalm` |
| `chapter` | integer | Chapter number |
| `verse` | integer | Verse number within the chapter |
| `translation` | string | `Berean Standard Bible (BSB)` |
| `date` | string | Local date the verse is for, ISO format (`YYYY-MM-DD`) |
| `day_of_year` | integer | Day of the year (1–365, or 1–366 in a leap year) |
| `pool_size` | integer | Number of verses in the current pool (26,887 with the bundled data) |

## How the yearly no-repeat system works

- The bundled `verses.tsv` is the official BSB verse-by-verse text in
  Bible order (31,086 verses with text). At load time it is reduced to a
  pool of **26,887 verses** that can stand alone as a daily verse:
  - verses with no text in the source are skipped,
  - verses whose text duplicates an earlier verse (parallel passages;
    the first reference is kept, so the verse *text* cannot repeat
    either), and
  - verses cut off mid-sentence by the verse division — i.e. not ending
    in `.`, `?`, `!`, or a closing quote — are skipped.
- For each calendar year, the pool is placed in a deterministic,
  seeded permutation (a Fisher–Yates shuffle driven by a small built-in
  SplitMix64 PRNG seeded with a hash of the year). The verse for a date
  is `permutation[day_of_year - 1]`.
- Because a permutation contains every verse exactly once, **no verse
  can repeat within the same calendar year**, including leap years
  (366 days, 366 different verses). A new permutation is used each year,
  so a verse may appear in a later year.
- Because the selection is purely a function of the local date, it is
  identical on every installation and restart, and does not depend on
  the Python version's `random` implementation. Nothing about which
  verses have been shown needs to be stored.

Note that this is a random verse from the whole Bible, not a curated list
of popular or encouraging verses: on a given day you may receive a Psalm,
a parable, a proverb, or a verse of narrative history.

## Data storage and persistence behavior

- **Bundled data:** `custom_components/daily_bible_verse/verses.tsv`
  (the BSB text) is read from disk when the integration is set up —
  in Home Assistant's executor, not the event loop — reduced to the
  pool described above, and cached in memory for the life of the
  Home Assistant process.
- **Stored by the integration:** nothing. The integration creates no
  files in `.storage`, uses no database tables of its own, and writes no
  restore-state entries. The config entry stores only an empty `data`
  dictionary and its title, as created by the config flow.
- **Stored by Home Assistant core:** the standard device and entity
  registry entries for the one device and two sensors, exactly as for
  any other integration.
- **Selection state:** not stored anywhere. Today's verse is recomputed
  from today's date whenever needed, so restarting Home Assistant (or
  restoring a backup onto another machine with the same bundled data)
  always shows the same verse for the same local date. The no-repeat
  guarantee applies within a calendar year for a given installed version
  of the bundled data.
- **Network:** none at runtime. The integration makes no API calls and
  sends no telemetry. (Downloading the integration itself, or rebuilding
  the data file with the script below, obviously requires internet.)

## Troubleshooting

**The integration doesn't appear in “Add integration” after installing**

- Restart Home Assistant after installing (both HACS and manual installs
  require a restart before the integration can be added).
- For manual installs, check the folder structure: it must be
  `config/custom_components/daily_bible_verse/manifest.json` — not nested
  inside an extra folder — and `verses.tsv` must be in the same folder.

**The sensors are missing or unavailable**

- Check **Settings → Devices & services** for the “Daily BSB Bible Verse”
  device, and **Settings → System → Logs** for `daily_bible_verse`
  errors.
- Confirm your Home Assistant version is 2024.11.0 or newer.
- Reinstall or re-copy the complete `daily_bible_verse` folder (in
  particular `verses.tsv`) and restart.

**My entity IDs are different (e.g. `sensor.daily_verse_2`)**

That happens when the default IDs were already in use. Rename them under
**Settings → Devices & services → Entities**, or remove the conflicting
sensor if it was only a placeholder.

**The verse didn't change when I expected it to**

The verse changes at **midnight in Home Assistant's configured time
zone** (check **Settings → System**), not at midnight UTC and not when
the integration is restarted — a restart recomputes the same day's verse.
If you are just before midnight, wait for the rollover.

**Adding the integration a second time is refused**

That is by design (`single_instance_allowed`): there is only one daily
verse, so a second pair of sensors would be a duplicate. Remove the
existing config entry first if you need to recreate it, then add it
again.

**HACS doesn't find the integration**

It is available in the default HACS store — search for **Daily BSB Bible
Verse** in **HACS → Integrations**. If it still doesn't appear, refresh the
HACS integrations list, make sure your HACS/HACS data is up to date, or add
the repository as a **custom repository** (category **Integration**) using
the URL above.

## Development

The verse pool and selection logic in
`custom_components/daily_bible_verse/verses.py` has no Home Assistant
dependencies and can be tested with plain `pytest`:

```bash
pip install pytest
python3 -m pytest tests/test_verses.py
```

The Home Assistant integration tests use
[pytest-homeassistant-custom-component](https://github.com/MatthewFlamm/pytest-homeassistant-custom-component)
(which installs the matching Home Assistant version):

```bash
pip install pytest-homeassistant-custom-component
python3 -m pytest tests/ha
```

To rebuild `verses.tsv` from the official BSB text (e.g. after a new BSB
printing — this needs internet access):

```bash
python3 scripts/build_verses.py
```

GitHub Actions validates the integration with the HACS and hassfest
validators and runs both test suites on every push and pull request.

## License and attribution

- **Integration code:** MIT-licensed — see [LICENSE](LICENSE).
- **Berean Standard Bible text:** the BSB was dedicated to the **public
  domain** on 30 April 2023; no licence is required for any use. See
  [NOTICE](NOTICE), the [BSB licensing page](https://berean.bible/licensing.htm),
  and the [BSB terms](https://berean.bible/terms.htm).

`verses.tsv` is derived, with whitespace normalised, from the official
BSB verse-by-verse text published by the Berean Bible Translation
Committee at [bereanbible.com](https://bereanbible.com/downloads.htm):

> The Holy Bible, Berean Standard Bible, BSB is produced in cooperation
> with Bible Hub, Discovery Bible, unfoldingWord, Bible Aquifer,
> OpenBible.com, and the Berean Bible Translation Committee. This text of
> God's Word has been dedicated to the public domain. Free resources and
> databases are available at BereanBible.com.

## Links

- Repository: https://github.com/andrewm813/ha-daily-bsb-bible-verse
- Issues: https://github.com/andrewm813/ha-daily-bsb-bible-verse/issues
- Releases: https://github.com/andrewm813/ha-daily-bsb-bible-verse/releases
