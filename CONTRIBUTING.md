# How we work together

Simple rules so the team does not step on each other's work.

## First time

```bash
git clone https://github.com/junior25hacker/Ai.git
cd Ai
pip install -r requirements-dev.txt
pytest
```

If tests pass, your setup is ready.

## Branches

Never push directly to `main`. Make a branch for each task:

```bash
git checkout main
git pull
git checkout -b feature/labelling-guide     # docs, data tools
git checkout -b feature/app-camera-screen   # app work
git checkout -b fix/split-bug               # bug fixes
```

Small commits with clear messages:
- `data: add cropping script for cut beans`
- `train: add balanced class weights flag`
- `app: add result screen with percentages`
- `docs: explain consent step`

## Pull requests

1. Push your branch and open a pull request on GitHub.
2. Ask one teammate to review.
3. The reviewer checks that tests pass and nothing unrelated changed.
4. Merge after review.

## Do not commit

- Photos, labels from the field, consent forms (personal data).
- Large model files (`*.keras`, `*.tflite`, `*.h5`).
- Virtual environments and editor files.

These are in `.gitignore`. Share data and models by a drive link instead.

## Where to put things

| You work on | Edit | Do not edit |
|---|---|---|
| Classes, limits, image size | `src/cocoagrade/config.py` | model code |
| Data loading and splits | `src/cocoagrade/dataset.py` | grading rules |
| Model and training | `models.py`, `train.py` | app contract without telling the team |
| Evaluation and quantization | `evaluate.py`, `quantize.py` | - |
| App | `app/` | Python training code |
| Docs | `docs/` | code |

If you change the **model contract** (input size, class order, input range),
update `metadata.json`, `docs/architecture.md`, `app/README.md`, and tell the
app team in the group chat.

## Tests

- Run `pytest` before you push.
- Add a test when you change grading rules, segmentation, splits, or data loading.
- `tests/test_e2e_smoke.py` needs TensorFlow. It skips itself when TensorFlow
  is not installed.

## Data and privacy

- Ask for consent before taking photos of beans at a farm or cooperative.
- Do not photograph faces, names, or personal documents.
- Use sample codes (for example `S01`) instead of people's names in file names.
