
import cv2
import numpy as np


class ImagePreprocessor:
    """
    Preprocessing gambar berdasarkan implementasi
    notebook preprocessing_labeling2.

    Input:
        Gambar dalam format BGR (OpenCV).

    Output:
        Gambar RGB berukuran 128x128 dengan dtype uint8.
    """

    def __init__(
        self,
        size: int = 128,
        resize_mode: str = "pad",
        color: str = "rgb",
    ):
        self.size = size
        self.resize_mode = resize_mode
        self.color = color

        self.color_codes = {
            "rgb": cv2.COLOR_BGR2RGB,
            "hsv": cv2.COLOR_BGR2HSV,
            "lab": cv2.COLOR_BGR2LAB,
            "gray": cv2.COLOR_BGR2GRAY,
        }

        if resize_mode not in ("pad", "stretch"):
            raise ValueError(
                f"Unsupported resize mode: {resize_mode}"
            )

        if color not in self.color_codes:
            raise ValueError(
                f"Unsupported color space: {color}"
            )

    def resize_image(self, image: np.ndarray) -> np.ndarray:
        """
        Resize gambar sesuai konfigurasi notebook.
        """

        if self.resize_mode == "stretch":
            return cv2.resize(
                image,
                (self.size, self.size),
                interpolation=cv2.INTER_AREA,
            )

        height, width = image.shape[:2]

        scale = self.size / max(height, width)

        new_width = max(1, round(width * scale))
        new_height = max(1, round(height * scale))

        resized = cv2.resize(
            image,
            (new_width, new_height),
            interpolation=(
                cv2.INTER_AREA
                if scale < 1
                else cv2.INTER_CUBIC
            ),
        )

        canvas = np.zeros(
            (self.size, self.size, 3),
            dtype=np.uint8,
        )

        y0 = (self.size - new_height) // 2
        x0 = (self.size - new_width) // 2

        canvas[
            y0:y0 + new_height,
            x0:x0 + new_width
        ] = resized

        return canvas

    def convert_color(self, image: np.ndarray) -> np.ndarray:
        """
        Konversi BGR ke color space yang ditentukan.
        """

        return cv2.cvtColor(
            image,
            self.color_codes[self.color],
        )

    def preprocess(self, image_bgr: np.ndarray) -> np.ndarray:
        """
        Menjalankan seluruh proses preprocessing.
        """

        if image_bgr is None:
            raise ValueError("Input image cannot be None")

        if (
            image_bgr.ndim != 3
            or image_bgr.shape[2] != 3
            or image_bgr.dtype != np.uint8
        ):
            raise ValueError(
                "Input must be a 3-channel uint8 BGR image"
            )

        resized = self.resize_image(image_bgr)

        processed = self.convert_color(resized)

        return processed
