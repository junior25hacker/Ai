# CocoaGrade (CutTest AI)

Offline AI tool for the cocoa **cut test**: one photo of cut beans gives you
counts, percentages, a grade estimate, and simple advice. The model runs on
the device. No internet is needed after installation.

CSC 4121 Artificial Intelligence project, ICT University, Fall 2026.

## Status

This repo is the project foundation. It works end to end **with fake
synthetic data** (for code tests). Real training starts when the team
adds labelled photos to `data/processed/`.

What is ready:
- Data format, sample-level split, and image loader
- Bean segmentation (find cut beans on a plain light background)
- Training script (MobileNetV3-Small, MobileNetV2, EfficientNetB0; transfer learning)
- Evaluation (accuracy, macro F1, per-class scores, confusion matrix)
- INT8 quantization to TensorFlow Lite (small model for phones)
- Offline inference: photo -> boxes -> counts -> grade -> advice
- Grading rules and advice engine (starter limits, see `src/cocoagrade/config.py`)
- Synthetic data generator and end-to-end smoke test
- Docs: labelling guide, data collection, architecture, roadmap, model card, web resources (see `docs/resources.md`)

What is next:
- Collect and label real photos (see `docs/labelling_guide.md`)
- Train and evaluate on real data
- Build the Android app on top of the model contract (`app/README.md`)

## Quick start

Needs Python 3.10 or newer.

```bash
# 1. Install (use a virtual environment if you like)
pip install -r requirements-dev.txt

# 2. Make fake data and run the whole thing on CPU (about 1-2 minutes)
python scripts/make_synthetic_data.py
python -m cocoagrade.train --data-dir data/synthetic --weights none --epochs 1
python -m cocoagrade.quantize --model runs/<run>/best_model.keras --data-dir data/synthetic

# 3. Try one photo of cut beans (use any scene; or make a fake one with make_scene)
python -m cocoagrade.inference --model runs/<run>/model_int8.tflite \
    --image my_scene.jpg --out result.json --annotated annotated.png

# 4. Run the tests
pytest
```

`<run>` is the folder printed by the training script, for example
`runs/mobilenetv3small_20261230_120000`.

## Commands

| Task | Command |
|---|---|
| Make fake data for tests | `python scripts/make_synthetic_data.py` |
| Train on real data | `python -m cocoagrade.train --data-dir data/processed --model-name mobilenetv3small --weights imagenet --epochs 15 --fine-tune-epochs 5 --balanced --output runs/v1` |
| Make new splits | add `--reshuffle` (delete old `data/processed/splits/` first) |
| Evaluate a model | `python -m cocoagrade.evaluate --model runs/v1/best_model.keras --data-dir data/processed --split test` |
| Quantize to TFLite | `python -m cocoagrade.quantize --model runs/v1/best_model.keras --data-dir data/processed` |
| Classify one photo | `python -m cocoagrade.inference --model runs/v1/model_int8.tflite --image scene.jpg --out result.json` |
| Run tests | `pytest` |

## Real data workflow (summary)

1. Collect photos of cut beans and label each bean half (see
   `docs/labelling_guide.md` and `docs/data_collection.md`).
2. Put crops in `data/processed/images/` and the table in
   `data/processed/labels.csv`.
3. Train on Colab (`notebooks/train_colab.ipynb`) or locally.
4. Quantize, check the test metrics, and hand `model_int8.tflite` +
   `metadata.json` to the app team.

The split is made **by sample_id**, so beans from the same sample never
appear in both train and test.

## Project structure

```
src/cocoagrade/
  config.py       classes, image size, grading limits (edit here)
  dataset.py      read labels.csv, make splits, load images
  synthetic.py    fake bean images + scenes for tests only
  segmentation.py find beans on a plain background, crop them
  models.py       small CNN builders (MobileNetV3-Small default)
  train.py        training CLI
  evaluate.py     metrics and confusion matrix
  quantize.py     Keras -> INT8 TFLite
  inference.py    offline photo -> grade + advice (reference for the app)
  grading.py      counts -> percentages -> grade -> advice (pure Python)
scripts/          data generator, plan-doc builder
tests/            pytest tests (end-to-end test skips without TensorFlow)
docs/             labelling guide, data collection, architecture, roadmap, plan
notebooks/        Colab training notebook
app/              mobile app contract and starter notes
app_flutter/     Flutter app to test the model on a phone
data/             data folders (not tracked; see data/README.md)
```

## Model contract (for the app team)

- Input: RGB image, float32, range 0-255, shape `[1, H, W, 3]` (H = W = 128 by default).
- Output: 6 softmax probabilities.
- Class order: `well_fermented`, `under_fermented`, `slaty`, `mouldy`,
  `insect_damaged`, `broken`.
- See `docs/architecture.md` and `app/README.md` for the full flow and screens.

## Grading limits are starter values

The limits in `src/cocoagrade/config.py` are simple starter values from the
project plan. They are **not** the official standard. Confirm them with
IRAD / MINADER before the final evaluation, then change only that file.

## Team workflow

- Read `CONTRIBUTING.md` before your first push.
- Small branches, clear pull requests, one owner per area (see `docs/roadmap.md`).
- Never push photos, personal data, or large model files to git.

## Docs

- `docs/plan/CocoaGrade_Project_Plan.docx` - full project plan (problem, AI, plan, rubric)
- `docs/labelling_guide.md` - classes, photo rules, labels.csv
- `docs/data_collection.md` - sources in Cameroon and field procedure
- `docs/architecture.md` - system pipeline and app integration
- `docs/roadmap.md` - phases, tasks, owners
- `docs/model_card_template.md` - fill this for the final report

## Licence

MIT (see `LICENSE`).
