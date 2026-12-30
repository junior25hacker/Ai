# System architecture

## The flow (one photo -> one result)

```
Phone photo of cut beans on a light plate
        |
        v
[1] Photo check (light, blur)          simple image checks (app)
        |
        v
[2] Bean segmentation                  colour-distance mask + morphology (+ watershed)
        |
        v
[3] Crop each bean to H x W RGB        resize to model input
        |
        v
[4] Bean classifier (MAIN AI)          MobileNetV3-Small, INT8 TFLite
        |                              one class + confidence per bean
        v
[5] Count and percentages              plain code
        |
        v
[6] Grade + advice                     rule engine (grading.py)
        |
        v
[7] Show result, save record           local database (app)
```

Everything runs on the device. There is no server and no internet call.

## What the AI does and does not do

- The **classifier** predicts one of six classes per bean half:
  `well_fermented`, `under_fermented`, `slaty`, `mouldy`, `insect_damaged`, `broken`.
- Segmentation, counting, grade, and advice are **not** AI. They are simple
  deterministic code. That makes the result easy to explain and to defend in
  the viva: the AI only judges the inside of each bean.
- Why a CNN? Inner bean colour mixes fermentation, variety, and light. Simple
  colour rules misjudge many beans. An online API is not allowed because the
  system must work offline.

## Code map

| Module | Role | Needs TensorFlow? |
|---|---|---|
| `cocoagrade/config.py` | Classes, image size, split ratios, grading limits | No |
| `cocoagrade/dataset.py` | Read/check `labels.csv`, split by `sample_id`, load images | No |
| `cocoagrade/synthetic.py` | Fake crops and scenes for tests only | No |
| `cocoagrade/segmentation.py` | Find beans on a light background, crop | No (OpenCV) |
| `cocoagrade/models.py` | Build small CNN (MobileNetV3-Small default) | Yes |
| `cocoagrade/train.py` | Training loop, checkpoint, test metrics | Yes |
| `cocoagrade/evaluate.py` | Accuracy, macro F1, per-class scores, confusion matrix | Only for `.keras` |
| `cocoagrade/quantize.py` | Keras -> INT8 TFLite | Yes |
| `cocoagrade/inference.py` | Offline pipeline on a TFLite model | Yes (TFLite interpreter) |
| `cocoagrade/grading.py` | Counts -> percentages -> grade -> advice | No |

## Data flow

```
data/processed/labels.csv + images/
        |  make_splits() by sample_id (70/15/15)
        v
data/processed/splits/{train,val,test}.csv
        |  load_images(): RGB float32, 0..255, H x W
        v
train.py  --> runs/<run>/best_model.keras + metadata.json + class_names.json + test_metrics.json
        |  quantize.py (INT8, calibration images from train split)
        v
runs/<run>/model_int8.tflite  (about 1-5 MB)
        |
        v
inference.py / Android app  (TFLite interpreter)
```

## Model contract (must not change without updating all places)

| Item | Value |
|---|---|
| Input | `float32` RGB, range `0-255` (not divided), shape `[1, H, W, 3]` |
| Input size | `H = W = image_size` from `metadata.json` (default 128) |
| Output | `float32[n_classes]` softmax, class order = `class_names` in `metadata.json` |
| Classes | `well_fermented`, `under_fermented`, `slaty`, `mouldy`, `insect_damaged`, `broken` |
| Quantization | INT8 inside, float32 input/output |

Models compared in training:

| Name | Backbone | Approx size (INT8) |
|---|---|---|
| `mobilenetv3small` (default) | MobileNetV3-Small | 2-3 MB |
| `mobilenetv3large` | MobileNetV3-Large | 4-6 MB |
| `mobilenetv2` | MobileNetV2 | 3-4 MB |
| `efficientnetb0` | EfficientNetB0 | ~5 MB (check) |

We start from ImageNet weights (transfer learning), train a new 6-class head,
then optionally unfreeze the backbone for a few fine-tune epochs. Training
augmentation: flips, small brightness/contrast changes.

## Grading and advice

`cocoagrade/grading.py` turns counts into percentages and compares them with
`GRADE_LIMITS` in `config.py` (Grade I, Grade II, else Sub-standard). Advice
is a short list of plain sentences based on simple rules (for example mould
over 3%, under-fermented + slaty over 10%). **The limits are starter values**
until confirmed with IRAD/MINADER. The app should use the same numbers, so
update `config.py` and the app together.

## App side (Android)

See `app/README.md` for the contract, flow, and screens. In short: capture
photo -> segment beans -> crop to `H x W` -> TFLite classify -> count ->
apply the same grading rules -> show and save. No network call at any step.

## Resource targets (from the project plan)

| Item | Target |
|---|---|
| Model file | 1-5 MB |
| App total | Under 30 MB |
| RAM during analysis | Under 200 MB |
| Phone | Android 8+, 2 GB RAM, CPU only |
| Speed | Under 3 seconds per photo on a low-end phone |
| Network | None after install |

## Evaluation (what to report)

- Per-bean accuracy, macro F1, per-class precision/recall/F1
- Confusion matrix (which classes get mixed)
- Keras vs quantized TFLite accuracy (quantization drop must be small)
- Sample-level agreement with expert cut-test percentages (mean error in points)
- Repeatability (same beans, two analyses)
- Speed on 2-3 phone models, offline (airplane mode) test
- Failure cases: blur, bad light, touching beans, rare classes
