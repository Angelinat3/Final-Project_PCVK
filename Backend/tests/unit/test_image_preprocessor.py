

from pathlib import Path

import numpy as np

from app.infrastructure.image_processing.image_preprocessor import (
    ImagePreprocessor
)


BASE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_DIR = BASE_DIR / "fixtures"

IMAGE_PATH = FIXTURE_DIR / "Nasi Goreng_001.jpg"
REFERENCE_PATH = FIXTURE_DIR / "reference_features.npz"


def test_image_preprocessing_parity():

    preprocessor = ImagePreprocessor()

    image_bytes = IMAGE_PATH.read_bytes()

    backend_rgb = preprocessor.preprocess_bytes(
        image_bytes
    )

    with np.load(
        REFERENCE_PATH,
        allow_pickle=False
    ) as reference:

        notebook_rgb = reference["image_rgb"]

    print("\nBackend shape:", backend_rgb.shape)
    print("Notebook shape:", notebook_rgb.shape)

    print("Backend dtype:", backend_rgb.dtype)
    print("Notebook dtype:", notebook_rgb.dtype)

    assert backend_rgb.shape == (128, 128, 3)
    assert backend_rgb.dtype == np.uint8

    assert np.array_equal(
        backend_rgb,
        notebook_rgb
    ), "Preprocessing output differs from notebook!"

    print("\nPREPROCESSING PARITY: PASSED")
