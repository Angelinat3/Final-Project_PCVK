
import cv2
import numpy as np


class ImagePreprocessor:
    """
    Reproduces the image preprocessing configuration
    from preprocessing_labeling2.ipynb.
    """

    SIZE = 128
    RESIZE_MODE = "pad"
    COLOR = "rgb"

    def resize_image(
        self,
        image: np.ndarray,
        size: int = SIZE,
        mode: str = RESIZE_MODE
    ) -> np.ndarray:

        if mode == "stretch":
            return cv2.resize(
                image,
                (size, size),
                interpolation=cv2.INTER_AREA
            )

        if mode != "pad":
            raise ValueError(f"Unsupported resize mode: {mode}")

        height, width = image.shape[:2]

        scale = size / max(height, width)

        new_width = max(1, round(width * scale))
        new_height = max(1, round(height * scale))

        interpolation = (
            cv2.INTER_AREA
            if scale < 1
            else cv2.INTER_CUBIC
        )

        resized = cv2.resize(
            image,
            (new_width, new_height),
            interpolation=interpolation
        )

        canvas = np.zeros(
            (size, size, 3),
            dtype=np.uint8
        )

        y0 = (size - new_height) // 2
        x0 = (size - new_width) // 2

        canvas[
            y0:y0 + new_height,
            x0:x0 + new_width
        ] = resized

        return canvas

    def convert_color(
        self,
        image_bgr: np.ndarray,
        color: str = COLOR
    ) -> np.ndarray:

        color_codes = {
            "rgb": cv2.COLOR_BGR2RGB,
            "hsv": cv2.COLOR_BGR2HSV,
            "lab": cv2.COLOR_BGR2LAB,
            "gray": cv2.COLOR_BGR2GRAY
        }

        if color not in color_codes:
            raise ValueError(f"Unsupported color space: {color}")

        return cv2.cvtColor(
            image_bgr,
            color_codes[color]
        )

    def preprocess(
        self,
        image_bgr: np.ndarray,
        size: int = SIZE,
        resize_mode: str = RESIZE_MODE,
        color: str = COLOR
    ) -> np.ndarray:

        resized = self.resize_image(
            image_bgr,
            size,
            resize_mode
        )

        return self.convert_color(
            resized,
            color
        )

    def preprocess_bytes(
        self,
        image_bytes: bytes
    ) -> np.ndarray:

        if not image_bytes:
            raise ValueError("Image bytes cannot be empty")

        raw = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        image_bgr = cv2.imdecode(
            raw,
            cv2.IMREAD_COLOR
        )

        if image_bgr is None:
            raise ValueError("Unable to decode uploaded image")

        return self.preprocess(image_bgr)
