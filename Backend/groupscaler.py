
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import StandardScaler


class GroupScaler(BaseEstimator, TransformerMixin):

    def __init__(self, slices=None):
        self.slices = slices

    @property
    def n_features_in_(self):
        """
        Mengambil jumlah fitur dari StandardScaler internal.
        Tetap berfungsi untuk model yang sudah disimpan
        menggunakan joblib.
        """
        return self.scaler_.n_features_in_

    def fit(self, X, y=None):
        self.scaler_ = StandardScaler().fit(X)

        w = np.ones(X.shape[1], dtype=np.float32)

        for s, e in self.slices:
            w[s:e] = 1.0 / np.sqrt(e - s)

        self.w_ = w

        return self

    def transform(self, X):
        return self.scaler_.transform(X) * self.w_
