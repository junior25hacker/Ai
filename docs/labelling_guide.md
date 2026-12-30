# Labelling guide

This guide tells data collectors and graders how to make clean,
consistent labels for CocoaGrade.

## 1. The six classes

Every bean half gets **exactly one** class. Look at the **inside** of the
cut bean, in good light.

| Class name in `labels.csv` | Display name | What you see inside the bean |
|---|---|---|
| `well_fermented` | Well-fermented | Mostly brown, from light to dark brown; small cracks are normal. |
| `under_fermented` | Under-fermented | Mix of brown and purple; part of the bean is still purple. |
| `slaty` | Slaty | Grey-blue or slate colour over most of the inside; little or no fermentation. |
| `mouldy` | Mouldy | White, grey, or black mould visible inside. |
| `insect_damaged` | Insect-damaged | Holes, tunnels, or insect remains inside. |
| `broken` | Broken / unusable | The half is damaged or too small to judge (for example cut edge only). |

### Rules for unclear beans

1. If the main defect is clear, choose that class (for example a bean with
   mould **and** purple is `mouldy`).
2. If two graders would disagree, mark `grader` notes as `unclear` and
   **remove the image from the final dataset**. Do not guess.
3. Do not label the same bean twice.

## 2. Photo protocol (field)

For each cut-test sample (100 beans):

1. Record the sample: date, place, cooperative/farm code, variety if known,
   who did the official cut test, and the official percentages.
2. Cut 100 beans in half with a clean knife on a board.
3. Put the halves **cut side up** on a white plate or plain light sheet.
   - One layer only. No overlap.
   - Keep a small space between beans where possible.
4. Take photos **from above**, in even daylight or bright shade.
   - No flash glare, no strong shadow.
   - The whole plate must be inside the photo.
5. Take one **overview photo** (all beans) and **close-up photos** of
   groups of about 10-15 beans so every half is easy to see.
6. Repeat for the other side if needed. Note the photo file names next to
   the sample record.

Good: sharp, even light, white background, beans separate.
Bad: blur, dark room, coloured cloth, beans touching or piled, fingers in the photo.

## 3. From photos to training crops

We need one small image per bean half.

1. Run the segmentation helper on the overview/close-up photos (or crop by
   hand in any image tool). Save each bean as a small square crop.
2. File name rule: `images/<sample_id>_<grader>_<number>.png`
   (example: `images/S01_A_0001.png`).
3. A helper script to auto-crop from scene photos can be added later; manual
   crops are fine for the first 2,000 beans.

## 4. `labels.csv`

One row per crop image. Save as `data/processed/labels.csv`.

```csv
filename,label,sample_id,grader,notes
images/S01_A_0001.png,well_fermented,S01,A,
images/S01_A_0002.png,under_fermented,S01,A,
images/S01_A_0003.png,slaty,S01,B,unclear edge
```

- `filename`: path relative to `data/processed/`.
- `label`: one of the six class names above, spelling exactly.
- `sample_id`: the cut-test sample. **All crops from one sample share the ID.**
  The split is done by `sample_id`, so this column must be correct.
- `grader`: short code of the person who labelled (A, B, ...).
- `notes`: optional, for example `unclear` or `blur`.

Check the file before training:

```bash
python -c "from cocoagrade.dataset import load_labels; df=load_labels('data/processed'); print(len(df)); print(df['label'].value_counts())"
```

## 5. How many and what balance

Target: **2,000-5,000 bean halves** from **at least 10-20 samples**
(2-3 cooperatives, at least 2 regions).

- It is normal that well-fermented beans are the most common.
- Try to collect enough of the rare classes: `mouldy`, `slaty`,
  `insect_damaged`. Ask for samples from farmers with known problems.
- Aim for at least **100 examples of each rare class** before the final training.
- Use at least two phones and two light conditions.

## 6. Quality checks

- **Double labelling:** two graders label the same 200 beans (without
  looking at each other). Report how often they agree. This is a good
  number for the report.
- **Sample review:** the data lead checks 10% of all labels.
- **Remove** blurry, too-dark, or confusing images instead of guessing.
- Do not add synthetic (fake) images to the real training data.

## 7. Consent (short text)

Say this before taking photos:

> "We are students at ICT University. We are building a free tool that
> checks the quality of cocoa beans with a phone photo. We will take photos
> of cut beans only, not of people. Your name and farm name will not be
> shown. May we take photos of your bean sample?"

If the person says no, thank them and move to the next sample. Write the
date and place of each consent in the field sheet (or KoBoToolbox form).
