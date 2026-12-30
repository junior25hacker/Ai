# Mobile app (Android) - starting notes

The AI team gives the app team two files from a training run:

- `model_int8.tflite` (about 1-5 MB, runs on CPU)
- `metadata.json` (image size, class order, input/output format)

The app does **not** call any server. Everything runs on the phone.

## Model contract

| Item | Value |
|---|---|
| File | `model_int8.tflite` (TensorFlow Lite, INT8) |
| Input | `float32`, RGB, range `0-255`, shape `[1, H, W, 3]` (H = W from `metadata.json`, default 128) |
| Output | `float32[6]` softmax probabilities |
| Class order | `well_fermented`, `under_fermented`, `slaty`, `mouldy`, `insect_damaged`, `broken` |
| Preprocessing | Resize crop to `H x W`, keep RGB order, **do not divide by 255** (the model has its own scaling inside) |

If `metadata.json` says a different input type, follow `metadata.json`.

## Flow to implement

1. **Capture** a photo of cut beans on a plain light plate (from above).
2. **Find beans** on the light background (segmentation). The Python
   reference is `src/cocoagrade/segmentation.py` (colour distance from the
   background + contour + watershed for touching beans). You can port the
   steps with OpenCV for Android, or start by sending the whole photo to the
   model only for a first prototype.
3. **Crop** each bean to a square and resize to `H x W`.
4. **Classify** each crop with the TFLite model. Show a warning on beans with
   confidence under 0.5.
5. **Count** classes and compute percentages (same as `grading.py`).
6. **Grade and advise** with the same rules as `src/cocoagrade/grading.py`.
7. **Save** the result locally (SQLite or JSON files). Add a history screen.

You can copy the grading rules and advice text from `grading.py` into Kotlin.
Keep the same wording and class order so results match the report.

## Test the model before writing the app

```bash
python -m cocoagrade.inference --model runs/<run>/model_int8.tflite \
    --image scene.jpg --out result.json --annotated annotated.png
```

`result.json` shows the exact fields the app should show to the user:
`n_beans`, `beans[]` (bbox, label, confidence), `counts`, `percentages`,
`grade`, `advice`.

## Planned screens

1. **Home** - "New test", "History", short "How to take the photo" guide.
2. **Camera guide** - white plate, cut side up, good light, beans not touching.
3. **Result** - photo with boxes, class counts and percentages, grade,
   advice list, "Save".
4. **History** - saved results with date and place, offline.

## Suggested stack

Flutter (one code base, good TFLite support via `tflite_flutter`) or native
Android (Kotlin + LiteRT). Pick one at the first team meeting and write it
in this file.

## What the app team should not do

- Do not rename classes or change class order.
- Do not re-train the model in the app.
- Do not add any network call in the analysis flow (the course requires offline use).
