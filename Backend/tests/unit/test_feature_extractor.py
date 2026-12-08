
from pathlib import Path

import joblib
import numpy as np

from app.infrastructure.ml.feature_extractor import FeatureExtractor
from app.infrastructure.image_processing.image_preprocessor import (
    ImagePreprocessor,
)


BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "models" / "best_model_v2.joblib"
FIXTURE_DIR = BASE_DIR / "tests" / "fixtures"

IMAGE_PATH = FIXTURE_DIR / "Nasi Goreng_001.jpg"
REFERENCE_PATH = FIXTURE_DIR / "reference_features.npz"


def test_feature_extraction_parity():
    bundle = joblib.load(MODEL_PATH)

    image_bytes = IMAGE_PATH.read_bytes()

    rgb = ImagePreprocessor().preprocess_bytes(image_bytes)

    extractor = FeatureExtractor(bundle)

    actual_groups = extractor.extract_groups(rgb)

    with np.load(
        REFERENCE_PATH,
        allow_pickle=False,
    ) as reference:

        expected_groups = {
            group: reference[f"feature_{group}"]
            for group in bundle["feature_groups"]
        }

    print("\nFEATURE EXTRACTION PARITY")

    for group in bundle["feature_groups"]:
        actual = actual_groups[group]
        expected = expected_groups[group]

        max_diff = np.max(
            np.abs(actual - expected)
        )

        print(
            f"{group:10s} | "
            f"shape={actual.shape} | "
            f"max_diff={max_diff:.10f}"
        )

        assert actual.shape == expected.shape

        np.testing.assert_allclose(
            actual,
            expected,
            rtol=1e-5,
            atol=1e-6,
            err_msg=f"Feature mismatch: {group}",
        )

    actual_vector = extractor.extract(rgb)

    assert actual_vector.shape == (872,)
    assert np.isfinite(actual_vector).all()

    print("\nFEATURE EXTRACTION PARITY: PASSED")
