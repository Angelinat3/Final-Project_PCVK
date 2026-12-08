
from enum import Enum


class FoodClass(str, Enum):
    SATE_AYAM = "sate_ayam"
    SOTO_AYAM = "soto_ayam"
    NASI_GORENG = "nasi_goreng"

#Enum membatasi kelas makanan yang valid.
#str memungkinkan nilai enum digunakan sebagai string.
#Nama kelas dibuat konsisten agar mudah dipakai frontend