# Devo Dispatch Generator

Generates each week's Devo Dispatch post, formatted to paste straight into Substack.

## Weekly workflow (the only thing you do each week)

```bash
cd C:\Users\iddev\devo-dispatch
python main.py
```

The post (e.g. `dispatch_2027-01-03.html`) is saved in the project folder and
opens in your browser.

**Then, in a new Substack post:**

1. Click **Copy title** and paste it into the title field
2. Click **Copy subtitle** and paste it into the subtitle field
3. Click **Copy post** and paste it into the body
4. Replace `[Write your reflection here.]` and `[Write your personal story here.]`
5. Add your photos, tidy the "Looking Ahead" line, and publish

The notes come through as plain `[1]`, `[2]`, `[3]` with the text at the bottom.
To use Substack's own footnotes, insert them where the markers are.

---

## Setup (one-time)

```bash
cd C:\Users\iddev\devo-dispatch
pip install -r requirements.txt
```

## Optional flags

```bash
# Generate for a specific Sunday
python main.py --date 2026-12-25

# Write the file to a specific location
python main.py --output C:\Users\iddev\Desktop\draft.html

# Don't open the browser
python main.py --no-open
```

---

## Project structure

```
devo-dispatch/
├── main.py                                  # Run this each week
├── config.yaml                              # Catechism + Lord's Day anchors
├── requirements.txt
├── catechisms/
│   ├── loader.py                            # Loads the right catechism and week
│   └── data/
│       ├── heidelberg.json                  # Heidelberg Catechism (52 Lord's Days)
│       ├── luther_small.json                # Luther's Small Catechism (52 Lord's Days)
│       └── westminster_kids.json            # Westminster Kids Catechism (138 questions, weekly rotation)
├── lectionary/
│   ├── rcl.py
│   └── data/
│       ├── year_a.json                      # RCL Year A — Advent 2025 through Advent 2026
│       ├── year_b.json                      # RCL Year B — Advent 2026 through Advent 2027
│       ├── year_c.json                      # RCL Year C — Advent 2027 through Advent 2028
│       └── daily.json                       # Monday–Saturday readings, Nov 2026 through Nov 2028
├── liturgical/
│   └── calendar.py                          # All liturgical date math
└── templates/
    └── dispatch.html.j2                     # Edit to change output format
```

---

## config.yaml explained

```yaml
catechisms:
  2025: heidelberg          # Which catechism to use for each calendar year
  2026: westminster_kids    # Westminster Kids rotates 1 question/week through all 138
  2027: luther_small        # Luther's Small Catechism, spread over 52 Lord's Days
  # 2028: heidelberg        # Uncomment and add for future years

lords_day_anchors:
  2026: "2026-01-04"        # First Sunday of 2026 — used to count Lord's Days
  2027: "2027-01-03"        # Update each January with that year's first Sunday

looking_ahead_days: 14      # How far "Looking Ahead" looks for feasts and fasts
```

---

## Adding a new year

When a new calendar year begins, add one line to each section of `config.yaml`:

```yaml
lords_day_anchors:
  2028: "2028-01-02"   # first Sunday of that year

catechisms:
  2028: heidelberg
```

RCL data files for Years A, B and C are included, covering Advent 2025 through
the end of November 2028. Each file is laid out for its specific dates: which
readings fall on, say, the Third Sunday after Pentecost depends on when Easter
is. When Year A returns in Advent 2028, re-check its weeks and dates
against https://lectionary.library.vanderbilt.edu/ before reusing it.

---

## Readings

Sunday readings come from `year_a.json`, `year_b.json` and `year_c.json`.
Monday to Saturday come from `daily.json`, which lists them by date, using the
semi-continuous series. Both were taken from or checked against
https://lectionary.library.vanderbilt.edu/. A weekday missing from `daily.json`
shows `[Add readings]`; that applies to dates before November 30, 2026 and to
March 21, 2028, which the site leaves out.

## Feasts and fasts

"Looking Ahead" and the week's heading are worked out in `liturgical/calendar.py`.
To add, rename or remove a feast that has a fixed date, edit `_FIXED_FEASTS`.
To have a weekday feast share the heading (as in "Fourth Sunday in Advent /
Nativity of the Lord"), add its name to `_HEADING_FEASTS`.

---

## Catechism formats

**Heidelberg** (`heidelberg.json`): 52 Lord's Days, each with its own fixed set
of Q&As (1–4 per week), grouped exactly as the Christian Reformed Church
publishes them (https://www.crcna.org/welcome/beliefs/confessions/heidelberg-catechism).
Lord's Day 1 is the first Sunday of every year, and nothing carries over from one
year to the next. In a year with 53 Sundays (2028, 2034), the last one repeats
Lord's Day 1.

**Luther's Small Catechism** (`luther_small.json`): 52 Lord's Days, from the First
Commandment to the Home Chart, starting again each year. Luther's catechism has no
official weekly division, so this one was made for the Devo Dispatch. Each entry
shows its title in place of a question number. The text is Robert E. Smith's
public domain translation (https://www.gutenberg.org/ebooks/1670).

**Westminster Kids** (`westminster_kids.json`): 138 questions in a flat list.
The script selects one question per Sunday, carrying on from year to year across
every year set to `westminster_kids`, and wrapping around after question 138. One full cycle ≈ 2.65 years.

To switch catechisms, update the year entry in `config.yaml`.
