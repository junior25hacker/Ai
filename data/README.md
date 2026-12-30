# Data folder

Photos and labels stay **out of git**. Keep them in a shared drive and
copy them here locally. Only this README and the CSV template are tracked.

| Folder | What goes here | In git? |
|---|---|---|
| `data/raw/` | Original photos, field sheets, consent forms, expert cut-test counts | No |
| `data/interim/` | Working files (for example auto-crops before review) | No |
| `data/processed/` | Final crops + `labels.csv` used for training | No |
| `data/splits/` | `train.csv`, `val.csv`, `test.csv` made by the code | No |
| `data/synthetic/` | Fake images from `scripts/make_synthetic_data.py` for smoke tests | No |

## labels.csv format

One row per **bean half** image:

| Column | Meaning | Example |
|---|---|---|
| `filename` | Path to the crop, relative to the data folder | `images/S01_bean001.png` |
| `label` | One of the six class names (see below) | `well_fermented` |
| `sample_id` | ID of the cut-test sample the bean came from | `S01` |
| `grader` | Name or code of the person who labelled it | `grader_A` |
| `notes` | Optional comment (for example "unclear") | `blur` |

Allowed labels (fixed order, do not rename):
`well_fermented`, `under_fermented`, `slaty`, `mouldy`, `insect_damaged`, `broken`.

A template is in `data/labels.template.csv`. See `docs/labelling_guide.md`
for the full protocol.
