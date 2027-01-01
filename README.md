# Devo Dispatch Generator

Generates a ready-to-edit Markdown draft for each week's Devo Dispatch newsletter.

## Weekly workflow (the only thing you do each week)

```bash
cd C:\Users\iddev\devo-dispatch
python main.py
```

That's it. The output file (e.g. `dispatch_2026-06-07.md`) appears in the project folder.

**Then:**

1. Open the `.md` file in any text editor (or paste directly into Substack)
2. **Post title** — use the bolded header: `Lord's Day [N]: [Date]`
3. **Subtitle** — the italicized second line, e.g. `Second Sunday after Pentecost`
4. Fill in `[Write your reflection here.]`
5. Fill in `[Write your personal story here.]`
6. Publish

If it's a feast or fast week, a 🕊️ or ✝️ note will already appear at the top — let it shape your reflection.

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
python main.py --output C:\Users\iddev\Desktop\draft.md
```

---

## Project structure

```
devo-dispatch/
├── main.py                                  # Run this each week
├── config.yaml                              # Catechism + Lord's Day anchors
├── requirements.txt
├── catechisms/
│   ├── loader.py                            # Handles both Heidelberg and Westminster Kids formats
│   └── data/
│       ├── heidelberg.json                  # Heidelberg Catechism (52 Lord's Days)
│       └── westminster_kids.json            # Westminster Kids Catechism (138 questions, weekly rotation)
├── lectionary/
│   ├── rcl.py
│   └── data/
│       ├── year_a.json                      # RCL Year A — Advent 2025 through Advent 2026
│       ├── year_b.json                      # RCL Year B — Advent 2026 through Advent 2027
│       └── year_c.json                      # RCL Year C — Advent 2027 through Advent 2028
├── liturgical/
│   └── calendar.py                          # All liturgical date math
└── templates/
    └── dispatch.md.j2                       # Edit to change output format
```

---

## config.yaml explained

```yaml
catechisms:
  2025: heidelberg          # Which catechism to use for each calendar year
  2026: westminster_kids    # Westminster Kids rotates 1 question/week through all 138
  2027: westminster_kids    # Continues from where 2026 left off (question 53)
  # 2028: heidelberg        # Uncomment and add for future years

lords_day_anchors:
  2026: "2026-01-04"        # First Sunday of 2026 — used to count Lord's Days
  2027: "2027-01-03"        # Update each January with that year's first Sunday

upcoming_weeks_count: 4     # How many weeks of "Looking Ahead" to show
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
is. When Year A returns in Advent 2028, re-check its weeks, dates and feast
notes against https://lectionary.library.vanderbilt.edu/ before reusing it.

---

## Feast and fast notes

Major feasts and fasts are annotated directly in the lectionary data files
(`year_a.json`, `year_b.json`, `year_c.json`). When a Sunday has a feast or fast, the draft
will automatically display it at the top:

```
🕊️ Feast: Easter Sunday — Resurrection of the Lord
✝️ Note: Holy Week — Maundy Thursday (Apr 2), Good Friday (Apr 3)
```

Feasts currently annotated: Christmas, Epiphany, Baptism of the Lord,
Transfiguration, Palm Sunday, Easter, Ascension, Pentecost, Trinity Sunday,
All Saints' Day, Christ the King.

Fasts/notes: Ash Wednesday week, Holy Week.

To add or edit annotations, open the relevant `lectionary/data/year_X.json`
file and add `"feast"` and/or `"fast"` keys to the appropriate week.

---

## Catechism formats

**Heidelberg** (`heidelberg.json`): 52 Lord's Days, each with its own fixed set
of Q&As (1–4 per week), grouped exactly as the Christian Reformed Church
publishes them (https://www.crcna.org/welcome/beliefs/confessions/heidelberg-catechism).
Lord's Day 1 is the first Sunday of every year, and nothing carries over from one
year to the next. In a year with 53 Sundays (2028, 2034), the last one repeats
Lord's Day 1.

**Westminster Kids** (`westminster_kids.json`): 138 questions in a flat list.
The script selects one question per Sunday, carrying on from year to year across
every year set to `westminster_kids`, and wrapping around after question 138. One full cycle ≈ 2.65 years.

To switch catechisms, update the year entry in `config.yaml`.
