
import cv2
import numpy as np

from skimage.feature import (
    local_binary_pattern,
    graycomatrix,
    graycoprops,
    hog,
)


class FeatureExtractor:
    """Extract the exact feature groups selected by best_model_v2."""

    H_BINS, S_BINS, V_BINS = 16, 8, 8
    LBP_SETTINGS = [(8, 1), (16, 2)]

    GLCM_LEVELS = 32
    GLCM_DISTANCES = [1, 3]
    GLCM_ANGLES = [
        0, np.pi / 4, np.pi / 2, 3 * np.pi / 4
    ]
    GLCM_PROPS = [
        "contrast",
        "dissimilarity",
        "homogeneity",
        "energy",
        "correlation",
    ]

    HOG_ORIENT = 9
    HOG_PPC = (32, 32)
    HOG_CPB = (2, 2)

    def __init__(self, model_bundle):
        self.groups = model_bundle["feature_groups"]
        self.codebook = model_bundle["codebook"]
        self.config = model_bundle["extraction_config"]

        self.hsv3d_bins = tuple(
            self.config["hsv3d_bins"]
        )
        self.lab_bins = self.config["lab_bins"]

        self.gabor_thetas = self.config["gabor_thetas"]
        self.gabor_lambdas = self.config["gabor_lambdas"]

        self.sift_step = self.config["sift_step"]
        self.sift_size = self.config["sift_size"]

        self.sift = cv2.SIFT_create()
        self.gabor_bank = self._make_gabor_bank()

        self.expected_dimensions = {
            "color": 38,
            "lbp": 28,
            "glcm": 10,
            "hog": 324,
            "hsv3d": 128,
            "labab": 64,
            "gabor": 24,
            "bovw": 256,
        }

    @staticmethod
    def content_mask(rgb):
        return (
            (rgb.max(axis=2) > 0).astype(np.uint8) * 255
        )

    @staticmethod
    def erode(mask, k):
        return cv2.erode(
            mask,
            np.ones((k, k), np.uint8)
        )

    @staticmethod
    def sqrt_l1(hist):
        hist = np.asarray(
            hist, dtype=np.float32
        ).ravel()

        return np.sqrt(
            hist / max(hist.sum(), 1e-8)
        )

    # -------------------------
    # V1 FEATURES
    # -------------------------

    @classmethod
    def color_features(cls, rgb, mask):
        hsv = cv2.cvtColor(
            rgb, cv2.COLOR_RGB2HSV
        )

        def norm_hist(hist):
            hist = hist.flatten().astype(np.float32)
            return hist / max(hist.sum(), 1e-8)

        h_hist = norm_hist(
            cv2.calcHist(
                [hsv], [0], mask,
                [cls.H_BINS], [0, 180]
            )
        )

        s_hist = norm_hist(
            cv2.calcHist(
                [hsv], [1], mask,
                [cls.S_BINS], [0, 256]
            )
        )

        v_hist = norm_hist(
            cv2.calcHist(
                [hsv], [2], mask,
                [cls.V_BINS], [0, 256]
            )
        )

        px = hsv[mask > 0].astype(np.float32)

        if len(px) == 0:
            moments = np.zeros(6, np.float32)
        else:
            theta = px[:, 0] / 180.0 * 2 * np.pi
            s = px[:, 1] / 255.0
            v = px[:, 2] / 255.0

            moments = np.array(
                [
                    np.cos(theta).mean(),
                    np.sin(theta).mean(),
                    s.mean(),
                    s.std(),
                    v.mean(),
                    v.std(),
                ],
                dtype=np.float32,
            )

        return np.concatenate(
            [h_hist, s_hist, v_hist, moments]
        )

    @classmethod
    def lbp_features(cls, gray, mask):
        m = cls.erode(mask, 5)
        output = []

        for p, r in cls.LBP_SETTINGS:
            lbp = local_binary_pattern(
                gray, p, r, method="uniform"
            )

            values = lbp[m > 0].astype(np.int64)

            hist = np.bincount(
                values, minlength=p + 2
            ).astype(np.float32)

            output.append(
                hist / max(hist.sum(), 1.0)
            )

        return np.concatenate(output)

    @classmethod
    def glcm_features(cls, gray, mask):
        q = np.zeros(gray.shape, np.uint8)
        inside = mask > 0

        q[inside] = (
            1
            + (
                gray[inside].astype(np.int32)
                * (cls.GLCM_LEVELS - 2)
            ) // 255
        )

        p = graycomatrix(
            q,
            cls.GLCM_DISTANCES,
            cls.GLCM_ANGLES,
            levels=cls.GLCM_LEVELS,
            symmetric=True,
            normed=False,
        ).astype(np.float64)

        p[0, :, :, :] = 0
        p[:, 0, :, :] = 0

        p = p / np.maximum(
            p.sum(axis=(0, 1), keepdims=True),
            1.0,
        )

        output = []

        for prop in cls.GLCM_PROPS:
            values = graycoprops(p, prop)
            output.extend(values.mean(axis=1))

        return np.nan_to_num(
            np.array(output, np.float32)
        )

    @classmethod
    def hog_features(cls, gray):
        return hog(
            gray,
            orientations=cls.HOG_ORIENT,
            pixels_per_cell=cls.HOG_PPC,
            cells_per_block=cls.HOG_CPB,
            block_norm="L2-Hys",
            feature_vector=True,
        ).astype(np.float32)

    # -------------------------
    # V2 FEATURES
    # -------------------------

    def hsv3d_features(self, rgb, mask):
        hsv = cv2.cvtColor(
            rgb, cv2.COLOR_RGB2HSV
        )

        hist = cv2.calcHist(
            [hsv],
            [0, 1, 2],
            mask,
            list(self.hsv3d_bins),
            [0, 180, 0, 256, 0, 256],
        )

        return self.sqrt_l1(hist)

    def lab_ab_features(self, rgb, mask):
        lab = cv2.cvtColor(
            rgb, cv2.COLOR_RGB2LAB
        )

        hist = cv2.calcHist(
            [lab],
            [1, 2],
            mask,
            [
                self.lab_bins,
                self.lab_bins,
            ],
            [0, 256, 0, 256],
        )

        return self.sqrt_l1(hist)

    def _make_gabor_bank(self):
        bank = []

        for lam in self.gabor_lambdas:
            sigma = 0.56 * lam

            ksize = min(
                31,
                2 * int(round(2.5 * sigma)) + 1,
            )

            for theta in self.gabor_thetas:
                kernel = cv2.getGaborKernel(
                    (ksize, ksize),
                    sigma,
                    np.deg2rad(theta),
                    lam,
                    0.5,
                    0,
                )

                bank.append(kernel)

        return bank

    def gabor_features(self, gray, mask):
        g = gray.astype(np.float32) / 255.0
        m = self.erode(mask, 9) > 0

        output = []

        for kernel in self.gabor_bank:
            response = np.abs(
                cv2.filter2D(
                    g,
                    cv2.CV_32F,
                    kernel,
                )
            )[m]

            if response.size:
                output.extend(
                    [response.mean(), response.std()]
                )
            else:
                output.extend([0.0, 0.0])

        return np.array(output, np.float32)

    def dense_sift(self, gray, mask):
        h, w = gray.shape
        half = self.sift_size // 2

        m = self.erode(
            mask,
            max(3, half),
        )

        keypoints = [
            cv2.KeyPoint(
                float(x),
                float(y),
                float(self.sift_size),
            )
            for y in range(
                half, h - half + 1, self.sift_step
            )
            for x in range(
                half, w - half + 1, self.sift_step
            )
            if m[y, x] > 0
        ]

        if not keypoints:
            return np.zeros((0, 128), np.float32)

        _, descriptors = self.sift.compute(
            gray, keypoints
        )

        if descriptors is None or len(descriptors) == 0:
            return np.zeros((0, 128), np.float32)

        descriptors = descriptors / (
            descriptors.sum(axis=1, keepdims=True)
            + 1e-8
        )

        return np.sqrt(descriptors).astype(np.float32)

    def bovw_features(self, descriptors):
        if len(descriptors) == 0:
            return np.zeros(
                self.codebook.n_clusters,
                np.float32,
            )

        hist = np.bincount(
            self.codebook.predict(descriptors),
            minlength=self.codebook.n_clusters,
        )

        return self.sqrt_l1(hist)

    # -------------------------
    # COMPLETE EXTRACTION
    # -------------------------

    def extract_groups(self, rgb):
        if (
            rgb.shape != (128, 128, 3)
            or rgb.dtype != np.uint8
        ):
            raise ValueError(
                "Expected RGB image with shape "
                "(128, 128, 3) and dtype uint8"
            )

        mask = self.content_mask(rgb)
        gray = cv2.cvtColor(
            rgb, cv2.COLOR_RGB2GRAY
        )

        result = {}

        for group in self.groups:
            if group == "color":
                result[group] = self.color_features(
                    rgb, mask
                )

            elif group == "lbp":
                result[group] = self.lbp_features(
                    gray, mask
                )

            elif group == "glcm":
                result[group] = self.glcm_features(
                    gray, mask
                )

            elif group == "hog":
                result[group] = self.hog_features(gray)

            elif group == "hsv3d":
                result[group] = self.hsv3d_features(
                    rgb, mask
                )

            elif group == "labab":
                result[group] = self.lab_ab_features(
                    rgb, mask
                )

            elif group == "gabor":
                result[group] = self.gabor_features(
                    gray, mask
                )

            elif group == "bovw":
                descriptors = self.dense_sift(
                    gray, mask
                )

                result[group] = self.bovw_features(
                    descriptors
                )

            else:
                raise ValueError(
                    f"Unsupported feature group: {group}"
                )

        return result

    def extract(self, rgb):
        groups = self.extract_groups(rgb)

        for name, values in groups.items():
            expected = self.expected_dimensions[name]

            if len(values) != expected:
                raise ValueError(
                    f"{name}: expected {expected}, "
                    f"got {len(values)}"
                )

        vector = np.concatenate(
            [groups[name] for name in self.groups]
        ).astype(np.float32)

        if vector.shape != (872,):
            raise ValueError(
                f"Expected 872 features, got {vector.shape}"
            )

        if not np.isfinite(vector).all():
            raise ValueError(
                "Feature vector contains NaN or infinity"
            )

        return vector
