# Devo Dispatch Generator

Generates a ready-to-edit Markdown draft for each week's Devo Dispatch newsletter.

## Setup (one time)

```bash
cd C:\Users\iddev\devo-dispatch
pip install -r requirements.txt
```

## Generating a draft every week

Run this from the project folder each week. The default produces a draft for the
coming Sunday automatically — no date needed:

```bash
cd C:\Users\iddev\devo-dispatch
python main.py
```

The output file (e.g. `dispatch_2026-03-08.md`) will appear in the same folder.

### Optional flags

```bash
# Generate for a specific Sunday
python main.py --date 2026-04-05

# Write the file to a different location
python main.py --output C:\Users\iddev\Desktop\draft.md
```

## Weekly workflow

1. **Run the script** — generates `dispatch_YYYY-MM-DD.md` in the project folder.
2. **Open the file** in any text editor or paste it directly into Substack's editor.
3. **Set the post title** — copy from the comment at the top of the file:
   `Lord's Day [N]: [Date]`
4. **Set the subtitle** — also in the comment at the top:
   e.g. `Third Sunday of Lent`
5. **Fill in the two placeholder sections:**
   - `*[Write your reflection here.]*` — your weekly reflection
   - `*[Write your personal story here.]*` — Remarkably ordinary moment
6. **Publish** on Substack.

## Project structure

```
devo-dispatch/
├── main.py                        # Run this each week
├── config.yaml                    # Catechism + Lord's Day anchor settings
├── requirements.txt
├── catechisms/data/heidelberg.json
├── lectionary/data/year_a.json    # RCL Year A (Advent 2025 – Advent 2026)
└── templates/dispatch.md.j2       # Edit this to change the output format
```

## Adding a new year

When a new liturgical year begins, update `config.yaml`:

```yaml
lords_day_anchors:
  2026: "2026-01-04"
  2027: "2027-01-03"   # add the first Sunday of the new year

catechisms:
  2026: heidelberg
  2027: heidelberg
```

Also add the new RCL year data file (e.g. `lectionary/data/year_b.json`) for
Year B, which begins Advent 2026.
