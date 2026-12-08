# Daily Bible Verse for Home Assistant

A [Home Assistant](https://www.home-assistant.io) custom integration
(installable via [HACS](https://hacs.xyz)) that shows a different Bible
verse every day from the **Berean Standard Bible (BSB)** — chosen pseudo-
randomly, and guaranteed **never to repeat within a calendar year**.

It creates exactly two sensors:

| Entity ID | State |
|---|---|
| `sensor.daily_bible_verse` | Today's verse text |
| `sensor.daily_bible_verse_reference` | Where the verse comes from, e.g. `Psalm 119:101` |

Both sensors also carry attributes (`reference`, `verse_text`, `book`,
`chapter`, `verse`, `translation`, `date`, `day_of_year`, `pool_size`) so
they are easy to use in templates and dashboard cards. The verse is taken
from text bundled with the integration: there is no API key, no account,
and no internet connection needed at runtime.

## Example dashboard card

```yaml
type: markdown
content: >-
  {{ states('sensor.daily_bible_verse') }}

  — **{{ states('sensor.daily_bible_verse_reference') }}** (Berean Standard Bible)
card_mod:
  style: |
    ha-card { font-size: 18px; }
```

Or simply add both entities to an **Entities** card.

## Installation

### Via HACS (recommended)

1. In Home Assistant, open **HACS → Integrations**.
2. Open the **⋮** menu → **Custom repositories**.
3. Add this repository's GitHub URL, choose category **Integration**, and
   click **Add**.
4. Find **Daily Bible Verse** in HACS and click **Download** (install).
5. Restart Home Assistant if HACS prompts you to.
6. Go to **Settings → Devices & services → Add integration**, search for
   **Daily Bible Verse**, and submit the form. That's it — there are no
   settings to configure.

By default the sensors are created as `sensor.daily_bible_verse` and
`sensor.daily_bible_verse_reference`. If those entity IDs are already
taken (for example by a template sensor you made yourself), Home Assistant
will suffix them (`_2`, …); you can rename them under
**Settings → Devices & services → Entities**.

### Manual installation

Copy the `custom_components/daily_bible_verse` folder from this repository
into your Home Assistant `config/custom_components/` directory, restart
Home Assistant, then add the integration as in step 6 above.

## How the verse is chosen (and why it never repeats)

- The bundled BSB text is reduced at load time to a pool of **26,887
  complete verses** (see [The verse pool](#the-verse-pool) below).
- For each calendar year, the pool is put into a deterministic,
  seeded permutation (a shuffle driven by a small built-in PRNG seeded
  from the year — the same verse order on every install, every restart,
  and every Python version). The verse for a date is
  `permutation[day_of_year - 1]`.
- A permutation contains each verse exactly once, so **no verse can
  repeat within a calendar year** (365 days, or 366 in a leap year).
  The verse is the same all day and changes at local midnight in Home
  Assistant's configured time zone. A new permutation is used each year.
- Because the selection is purely a function of the date, nothing is
  stored in Home Assistant and restarts/backups can never cause a repeat.

## The verse pool

`custom_components/daily_bible_verse/verses.tsv` is the official BSB
verse-by-verse text (`bsb.txt` from [bereanbible.com](https://bereanbible.com/downloads.htm)),
in Bible order, with whitespace normalised. The BSB was dedicated to the
public domain on 30 April 2023 (see [NOTICE](NOTICE)).

Of its 31,086 verses with text, the daily pool excludes:

- verses with no text in the source (16 in the current release),
- verses whose text duplicates an earlier verse (parallel passages;
  the first reference is kept — this means the verse *text* itself can
  never repeat within a year either), and
- verses that are fragments cut off mid-sentence by the verse division,
  i.e. that do not end in `.`, `?`, `!` (or a closing quote), so they
  would not read sensibly on their own.

Short but complete verses such as John 11:35 ("Jesus wept.") stay in.

Note this is a *random verse from the whole Bible*, not a curated list of
popular or encouraging verses: on any given day you may get a Psalm, a
parable, a proverb, or a verse of narrative history.

To rebuild `verses.tsv` from the official source (e.g. after a new BSB
printing):

```bash
python3 scripts/build_verses.py
```

## Development

The verse-pool logic (`custom_components/daily_bible_verse/verses.py`)
has no Home Assistant dependencies and is tested with plain `pytest`:

```bash
pip install pytest
python3 -m pytest tests/test_verses.py
```

The Home Assistant integration tests use
[pytest-homeassistant-custom-component](https://github.com/matt2005/pytest-homeassistant-custom-component):

```bash
pip install pytest-homeassistant-custom-component
python3 -m pytest tests/ha
```

GitHub Actions validates the integration with the HACS and hassfest
validators and runs both test suites on every push/pull request.

## Publishing / installing your own fork via HACS

The repository root must contain `custom_components/daily_bible_verse/`
and `hacs.json` (both already here), so you can point HACS' *Custom
repositories* at a fork as described above. When publishing your own fork,
set `documentation` and `codeowners` in
`custom_components/daily_bible_verse/manifest.json` to your repository
(they are left generic here because they depend on your GitHub account;
`documentation` currently points at the BSB source site). To submit the
integration to the default HACS store, follow the
[HACS publishing documentation](https://hacs.xyz/docs/publish/start).

## Licence

The integration code is MIT-licensed (see [LICENSE](LICENSE)).
The bundled BSB text is public domain (see [NOTICE](NOTICE)).
