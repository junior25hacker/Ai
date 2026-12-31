# Web resources used

This page lists the web sources used to pick and build the CocoaGrade AI
model.

## Model and pretrained weights (transfer learning)

- TensorFlow API docs for MobileNetV3-Small: https://www.tensorflow.org/api_docs/python/tf/keras/applications/MobileNetV3Small
- TensorFlow models repo, MobileNet checkpoints (all model variants): https://github.com/tensorflow/models/blob/master/research/slim/nets/mobilenet
- Pretrained MobileNetV3-Small weights (no top, 224x224): https://storage.googleapis.com/tensorflow/keras-applications/mobilenet_v3/weights_mobilenet_v3_small_224_1.0_float_no_top_v2.h5
- MobileNetV3 paper: https://arxiv.org/abs/1905.02244
- Same doc pages exist for MobileNetV3-Large, MobileNetV2, EfficientNetB0 (see `src/cocoagrade/models.py`).

## INT8 quantization to TFLite

- TFLite post-training quantization guide: https://www.tensorflow.org/lite/performance/post_training_quantization
- The project uses the converter defaults plus a representative dataset
  (calibration images from the train split) and keeps float32 input/output.

## Web research: INT8 can hurt accuracy

Benchmarks found that naive full-integer INT8 post-training quantization
can collapse accuracy. Example: MobileNetV3-Small Top-1 on ImageNet fell
from 69.4% to 0.6% in one benchmark. Using a representative dataset for
calibration keeps the drop much smaller (about 1.3% on MobileNetV3-Small).

Links:
- https://github.com/sangsoolee/android-edge-ai-benchmark-lab
- https://tildalice.io/mobilenetv3-vs-efficientnet-lite-arm-latency
- https://developer.arm.com/ai/models (Arm model zoo examples)

The project uses representative dataset calibration, but always check
accuracy after quantization (the quantize step writes a comparison of
Keras and TFLite accuracy in the run folder).

## Environment note (this machine)

The default XNNPACK delegate failed to prepare for the produced model on
this CPU. `TFLiteClassifier` now falls back to the built-in op resolver
without default delegates (see `src/cocoagrade/inference.py`). The model
still runs; on a phone the usual LiteRT runtime can be used.

## Python packages used (installed from PyPI)

tensorflow, numpy, opencv-python-headless, scikit-learn, pillow,
pandas, pytest.
