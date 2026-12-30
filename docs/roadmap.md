# Roadmap and tasks

Status marks: `[x]` done in the scaffold, `[ ]` to do by the team.

## Phase 0 - Set up (week 1)

- [x] GitHub repo, README, .gitignore, CI, docs, code scaffold
- [x] Synthetic data and end-to-end smoke test (proves the pipeline works)
- [ ] Register the topic with the lecturer (first-come rule - do this before anything else)
- [ ] Fill in group name and member names in `docs/plan/CocoaGrade_Project_Plan.docx`
- [ ] Assign owners (table below)
- [ ] Each member: clone the repo, install, run `pytest`, run the quick start

## Phase 1 - Research and design (week 1-2)

- [ ] Read the official cut-test standard (ISO 2451 and national rules)
- [ ] Talk to 2-3 experts, farmers, or buyers; write short notes
- [ ] Confirm the six classes and the grading limits with IRAD / MINADER
- [ ] Update `GRADE_LIMITS` in `src/cocoagrade/config.py` if the limits change
- [ ] Agree the exact app screens (`app/README.md`) and pick Flutter or Kotlin
- [ ] Prepare consent text, KoBoToolbox form, and field sheets

## Phase 2 - Data collection (week 2-4)

- [ ] Send access requests (IRAD, IITA, cooperatives, MINADER, ENSA/Dschang)
- [ ] Visit cocoa zones: cut-test sessions, photos, metadata, consent
- [ ] Crop bean halves and build `data/processed/labels.csv`
- [ ] Double-label 200 beans to check agreement
- [ ] Share data on the team drive under `cocoagrade_data/` (never in git)
- [ ] Target: 400-800 beans for pilot, then 2,000-5,000 total

## Phase 3 - Train the AI (week 3-5)

- [x] Training, evaluation, and quantization scripts
- [x] Synthetic smoke test run
- [ ] Pilot training on real data (start from ImageNet weights, Colab GPU)
- [ ] Compare `mobilenetv3small`, `mobilenetv2`, and `efficientnetb0` (size vs accuracy)
- [ ] Use `--balanced` if rare classes are weak
- [ ] Record results in a simple table (model, image size, epochs, accuracy, macro F1, size)
- [ ] Quantize the best model; check the accuracy drop and the file size
- [ ] Copy the final model files to the shared folder for the app team

## Phase 4 - Build the app (week 4-6)

- [ ] Camera screen with a guide (white plate, cut side up, good light, no overlap)
- [ ] Segmentation port (or first prototype: whole photo to model)
- [ ] TFLite classification of each crop
- [ ] Result screen: counts, percentages, grade, advice, or warning on unclear beans
- [ ] Save result locally (history screen), offline storage
- [ ] Build APK; send `model_int8.tflite` + `metadata.json` with the app version

## Phase 5 - Evaluate (week 6-7)

- [ ] Collect a held-out test sample set (unseen samples, real photos)
- [ ] Per-bean accuracy, macro F1, confusion matrix
- [ ] Sample-level agreement with the expert cut test (mean error in points)
- [ ] Repeatability (same beans twice), speed on 2-3 phones, airplane-mode test
- [ ] Failure cases (blur, light, touching beans, rare classes)
- [ ] Update the model card (`docs/model_card_template.md`)

## Phase 6 - Report and demo (week 7-8)

- [ ] Write the report (use the rubric and the plan document)
- [ ] Prepare the 10-minute offline demo script and slides
- [ ] Practice the viva: every member answers questions on their part
- [ ] Test the demo on the exact phone and room (no internet)
- [ ] Package `final_project_<GroupName>.zip` and email it to the lecturer
- [ ] Optional: speed/peer-vote bonus material

## Owners (fill in at the first meeting)

| Area | Owner(s) | Notes |
|---|---|---|
| Project lead / lecturer contact | | sends registration and final ZIP |
| Data collection and labelling | | field visits, labels.csv, consent |
| Model training and evaluation | | Colab, metrics, quantization |
| App (Android) | | screens, offline storage, TFLite |
| Report, slides, demo | | report, model card, viva practice |

## Deliverables checklist

- [ ] Labelled dataset + data sheet (local/shared drive; not in git)
- [ ] Training code + evaluation reports (in repo `runs/` outputs shared)
- [ ] `model_int8.tflite` + `metadata.json` + `quantization_report.json`
- [ ] Android APK that runs fully offline
- [ ] Report (PDF + source), slides
- [ ] Demo script + viva preparation
- [ ] `final_project_<GroupName>.zip` sent to kuetche.fotsing@ictuniversity.edu.cm
