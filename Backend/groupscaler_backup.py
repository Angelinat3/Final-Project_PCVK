import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import StandardScaler


class GroupScaler(BaseEstimator, TransformerMixin):
    # StandardScaler per kolom, lalu tiap kolom dikali 1/sqrt(jumlah kolom kelompoknya)
    def __init__(self, slices=None):
        self.slices = slices

    def fit(self, X, y=None):
        self.scaler_ = StandardScaler().fit(X)
        w = np.ones(X.shape[1], np.float32)
        for s, e in self.slices:
            w[s:e] = 1.0 / np.sqrt(e - s)
        self.w_ = w
        return self

    def transform(self, X):
        return self.scaler_.transform(X) * self.w_
