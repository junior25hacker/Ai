# CocoaGrade Flutter App

A Flutter app to test the CocoaGrade cut-test model on a phone.

## What it does

- Pick a photo from the gallery (`image_picker`).
- The app resizes the photo to the model input size (224x224).
- It runs the bundled INT8 TFLite model (`assets/model_int8.tflite`).
- It shows the 6 class probabilities. Class order:
  `well_fermented`, `under_fermented`, `slaty`, `mouldy`,
  `insect_damaged`, `broken`.

The model input is RGB float32, range 0-255, shape `[1, 224, 224, 3]`.
The output is 6 softmax probabilities, shape `[1, 6]`.

Note: for this first version the whole photo is sent to the model.
Bean detection and per-bean classification are not implemented yet
(see `app/README.md`).

## Run

```bash
cd app_flutter
flutter pub get
flutter analyze
flutter test
flutter run
```

Use a device or emulator to run the app.

The TFLite plugin used is `tflite_flutter` (the simple API). It is
discontinued; `flutter_litert` is the successor, but the simple API
here is easier for a first prototype.
