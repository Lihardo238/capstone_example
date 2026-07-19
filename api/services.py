"""Services used by the API views."""

from functools import lru_cache
from pathlib import Path
from threading import Lock

from django.conf import settings


CLASS_NAMES = (
    "Eczema",
    "Carcinoma",
    "Rosacea",
    "Acne",
    "Milia",
    "Keratosis",
)

_interpreter_lock = Lock()


@lru_cache(maxsize=1)
def _get_interpreter():
    """Load the TFLite model once, on the first prediction request."""
    try:
        import tensorflow as tf

        Interpreter = tf.lite.Interpreter
    except (ImportError, AttributeError) as tensorflow_error:
        try:
            from tflite_runtime.interpreter import Interpreter
        except ImportError as exc:
            raise RuntimeError(
                "TensorFlow or tflite-runtime is required to run predictions."
            ) from tensorflow_error

    model_path = Path(settings.BASE_DIR) / "modelnew.tflite"
    if not model_path.exists():
        raise RuntimeError(f"Prediction model was not found at {model_path}.")

    interpreter = Interpreter(model_path=str(model_path))
    interpreter.allocate_tensors()
    return interpreter


def predict_disease(image_path):
    """Return the disease label with the highest model score."""
    try:
        import numpy as np
        from PIL import Image, ImageOps, UnidentifiedImageError
    except ImportError as exc:
        raise RuntimeError("NumPy and Pillow are required to process images.") from exc

    interpreter = _get_interpreter()
    input_detail = interpreter.get_input_details()[0]
    output_detail = interpreter.get_output_details()[0]
    _, height, width, channels = input_detail["shape"]

    try:
        with Image.open(image_path) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            image = image.resize(
                (int(width), int(height)), resample=Image.Resampling.BILINEAR
            )
            image_array = np.asarray(image)
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The uploaded file is not a valid image.") from exc

    if channels != 3:
        raise RuntimeError("The prediction model must accept RGB images.")

    input_dtype = input_detail["dtype"]
    if np.issubdtype(input_dtype, np.floating):
        image_array = image_array.astype(input_dtype) / 255.0
    else:
        image_array = image_array.astype(input_dtype)

    input_data = np.expand_dims(image_array, axis=0)
    with _interpreter_lock:
        interpreter.set_tensor(input_detail["index"], input_data)
        interpreter.invoke()
        output = interpreter.get_tensor(output_detail["index"])[0]

    class_index = int(np.argmax(output))
    if class_index >= len(CLASS_NAMES):
        raise RuntimeError("The model output does not match the configured diseases.")
    return CLASS_NAMES[class_index]
