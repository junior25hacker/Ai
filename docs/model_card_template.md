# Model card - CocoaGrade bean classifier

Fill this after training on real data. It feeds the final report.

## 1. Model facts

| Item | Value |
|---|---|
| Model name | e.g. `mobilenetv3small` |
| Version / run | e.g. `runs/v1` |
| Date trained | |
| Trained by | |
| Framework | TensorFlow / Keras, converted to TensorFlow Lite |
| Input | RGB float32, 0-255, 128 x 128 (or actual size) |
| Output | 6 class probabilities |
| Classes | `well_fermented`, `under_fermented`, `slaty`, `mouldy`, `insect_damaged`, `broken` |
| Keras model size | |
| TFLite INT8 file size | MB |
| Training time / hardware | e.g. Colab T4 GPU, 12 min |

## 2. Training data

| Item | Value |
|---|---|
| Number of images | |
| Number of samples (`sample_id`) | |
| Number of regions / cooperatives | |
| Phone models used | |
| Light conditions | |
| Labelling | who labelled, double-labelled count, agreement % |
| Split | by `sample_id`: train / val / test |
| Rare classes | counts for mouldy, slaty, insect-damaged |
| Synthetic data in training? | No (must be No) |

## 3. Training setup

- Backbone: ImageNet pre-trained, head trained first, then fine-tuned for N epochs (if used).
- Augmentation: flips, brightness/contrast.
- Class weights: yes/no.
- Epochs, batch size, learning rate:
- Early stopping: patience.

## 4. Results (test split, unseen samples)

| Metric | Value |
|---|---|
| Accuracy | |
| Macro F1 | |
| Per-class F1 | |
| Keras accuracy -> TFLite accuracy | |
| Model size (MB) | |
| Inference time on phone | |

Per-class table:

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| well_fermented | | | | |
| under_fermented | | | | |
| slaty | | | | |
| mouldy | | | | |
| insect_damaged | | | | |
| broken | | | | |

Confusion matrix: paste from `eval_test_*.json` / report output.

Sample-level agreement with expert cut test:

| Test sample | Expert grade | App grade | Mean error (points) |
|---|---|---|---|
| | | | |

## 5. Limits and failure cases

- What confuses the model most?
- Effect of blur, dark light, wrong background, touching beans.
- Rare classes with few examples.
- Grading limits are starter values; official grade needs a trained grader.
- Beans from very different varieties/regions than the training data may be less reliable.

## 6. Intended use

- **Use for:** quick first check of bean quality for farmers, GICs, buyers;
  training and awareness; fair price discussions.
- **Do not use for:** official grading without a trained grader; other crops;
  disease detection on the tree; cocoa already processed.

## 7. Ethical notes

- Consent was obtained for all photos.
- No faces or personal names in the dataset.
- Photos stay on the phone; the app does not send data to the internet.

## 8. Reproduce

```bash
python -m cocoagrade.train --data-dir data/processed --model-name mobilenetv3small \
    --weights imagenet --epochs 15 --fine-tune-epochs 5 --balanced --output runs/v1
python -m cocoagrade.quantize --model runs/v1/best_model.keras --data-dir data/processed
python -m cocoagrade.evaluate --model runs/v1/model_int8.tflite --data-dir data/processed --split test
```
