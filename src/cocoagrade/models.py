"""Small image classifiers for bean-half quality classes.

All models take RGB images in 0..255 (float32) as input.
TensorFlow is imported only inside build_classifier, so the rest of the
package (grading, segmentation, dataset) works without TensorFlow.
"""

from __future__ import annotations

from typing import Optional

from .config import CLASSES, IMAGE_SIZE

MODEL_NAMES = ("mobilenetv3small", "mobilenetv3large", "mobilenetv2", "efficientnetb0")


def build_classifier(
    model_name: str = "mobilenetv3small",
    num_classes: int = len(CLASSES),
    image_size: int = IMAGE_SIZE,
    weights: Optional[str] = "imagenet",
):
    """Build a frozen-backbone classifier with a new softmax head.

    weights: 'imagenet' (transfer learning, needs internet the first time)
             or None (random start, used for quick offline smoke tests).
    """
    import tensorflow as tf

    name = model_name.lower()
    if weights is not None and weights.lower() == "none":
        weights = None
    input_shape = (image_size, image_size, 3)

    def _base(application, **kwargs):
        return application(
            input_shape=input_shape,
            include_top=False,
            weights=weights,
            pooling="avg",
            **kwargs,
        )

    if name == "mobilenetv3small":
        base = _base(tf.keras.applications.MobileNetV3Small, include_preprocessing=True)
        preprocess = None
    elif name == "mobilenetv3large":
        base = _base(tf.keras.applications.MobileNetV3Large, include_preprocessing=True)
        preprocess = None
    elif name == "mobilenetv2":
        # MobileNetV2 expects inputs scaled to [-1, 1]. Our pipeline gives 0..255.
        base = _base(tf.keras.applications.MobileNetV2)
        preprocess = tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1.0)
    elif name == "efficientnetb0":
        base = _base(tf.keras.applications.EfficientNetB0, include_preprocessing=True)
        preprocess = None
    else:
        raise ValueError(f"Unknown model_name '{model_name}'. Choose from {MODEL_NAMES}")

    base.trainable = False

    inputs = tf.keras.Input(shape=input_shape, name="bean_rgb_0_255")
    x = inputs
    if preprocess is not None:
        x = preprocess(x)
    x = base(x, training=False)
    x = tf.keras.layers.Dropout(0.2, name="head_dropout")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="quality")(x)
    model = tf.keras.Model(inputs=inputs, outputs=outputs, name=f"cocoagrade_{name}")
    return model


def base_model_of(model):
    """Return the frozen backbone sub-model inside a model from build_classifier."""
    for layer in model.layers:
        if hasattr(layer, "layers") and layer is not model:
            return layer
    raise ValueError("Base model not found inside the classifier.")
