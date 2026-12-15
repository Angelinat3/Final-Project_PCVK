const DAILY_PROTEIN_TARGET = 80;

const DISHES = {
  "sate-ayam": {
    id: "sate-ayam",
    name: "Sate Ayam",
    fileName: "sate-ayam.jpg",
    desc: "Ayam bakar tusuk dengan bumbu kacang dan kecap manis.",
    portionLabel: "10 tusuk (±220 g)",
    protein: 32,
    calories: 480,
    carbs: 34,
    fat: 24,
    confidence: "96.4% confidence",
    ocrText: "OCR: Menu Sate Ayam & Bumbu Kacang",
    proteinSource: "Sumber protein utama: daging ayam dan kacang tanah.",
    ingredients: ["Daging Ayam", "Bumbu Kacang", "Kecap Manis", "Bawang Merah", "Jeruk Limau"],
    image: "images/sate_ayam.jpg"
  },
  "soto-ayam": {
    id: "soto-ayam",
    name: "Soto Ayam",
    fileName: "soto-ayam.jpg",
    desc: "Kuah ayam berempah kuning dengan suwiran ayam, telur, dan sayuran segar.",
    portionLabel: "1 mangkuk (±350 g)",
    protein: 24,
    calories: 320,
    carbs: 26,
    fat: 13,
    confidence: "94.8% confidence",
    ocrText: "OCR: Soto Ayam Kuah Kuning",
    proteinSource: "Sumber protein utama: suwiran ayam dan telur rebus.",
    ingredients: ["Suwiran Ayam", "Kuah Kunyit", "Telur Rebus", "Soun", "Kol & Seledri"],
    image: "images/soto_ayam.jpg"
  },
  "nasi-goreng": {
    id: "nasi-goreng",
    name: "Nasi Goreng",
    fileName: "nasi-goreng.jpg",
    desc: "Nasi berbumbu kecap dengan telur, suwiran ayam, dan sayuran.",
    portionLabel: "1 piring (±300 g)",
    protein: 18,
    calories: 520,
    carbs: 64,
    fat: 21,
    confidence: "95.2% confidence",
    ocrText: "OCR: Nasi Goreng Spesial",
    proteinSource: "Sumber protein utama: telur orak-arik dan potongan ayam.",
    ingredients: ["Nasi Putih", "Telur", "Suwiran Ayam", "Kecap Manis", "Bawang & Cabai"],
    image: "images/nasi_goreng.jpg"
  }
};

const DEFAULT_HISTORY = [
  { dish: "Sate Ayam", time: "Hari ini, 12.30", bucket: "Hari ini", protein: 32, calories: 480, status: "Terdeteksi" },
  { dish: "Soto Ayam", time: "Hari ini, 08.15", bucket: "Hari ini", protein: 24, calories: 320, status: "Terdeteksi" },
  { dish: "Nasi Goreng", time: "Kemarin, 19.10", bucket: "Kemarin", protein: 18, calories: 520, status: "Terdeteksi" }
];

function getDetectionState() {
  try {
    return JSON.parse(localStorage.getItem("nutrisnap_detection")) || null;
  } catch {
    return null;
  }
}

function setDetectionState(data) {
  if (data) {
    localStorage.setItem("nutrisnap_detection", JSON.stringify(data));
  } else {
    localStorage.removeItem("nutrisnap_detection");
  }
}

function getHistoryState() {
  try {
    const saved = JSON.parse(localStorage.getItem("nutrisnap_history"));
    return Array.isArray(saved) && saved.length ? saved : [...DEFAULT_HISTORY];
  } catch {
    return [...DEFAULT_HISTORY];
  }
}

function addHistoryItem(dish) {
  const history = getHistoryState();
  const now = new Date();
  const hh = String(now.getHours()).padStart(2, "0");
  const mm = String(now.getMinutes()).padStart(2, "0");
  history.unshift({
    dish: dish.name,
    time: `Hari ini, ${hh}.${mm}`,
    bucket: "Hari ini",
    protein: dish.protein,
    calories: dish.calories,
    status: "Terdeteksi"
  });
  localStorage.setItem("nutrisnap_history", JSON.stringify(history));
}

// ==============================
// Backend integration (FastAPI)
// ==============================
const API_BASE_URL = `${window.location.protocol}//${window.location.hostname}:8000`;
const PREDICTION_ENDPOINT = `${API_BASE_URL}/api/v1/predictions/predict`;
const API_STATUS_ENDPOINT = `${API_BASE_URL}/api/v1/predictions/status`;

// Separate IndexedDB database keeps uploaded/captured image blobs out of localStorage.
const NUTRISNAP_IMAGE_DB = "nutrisnap_detection_images";
const NUTRISNAP_IMAGE_STORE = "images";

function openNutriSnapImageDB() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(NUTRISNAP_IMAGE_DB, 1);
    request.onupgradeneeded = () => {
      const db = request.result;
      if (!db.objectStoreNames.contains(NUTRISNAP_IMAGE_STORE)) {
        db.createObjectStore(NUTRISNAP_IMAGE_STORE, { keyPath: "id" });
      }
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error || new Error("Unable to open image database."));
  });
}

async function saveDetectionImage(id, blob) {
  const db = await openNutriSnapImageDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(NUTRISNAP_IMAGE_STORE, "readwrite");
    tx.objectStore(NUTRISNAP_IMAGE_STORE).put({
      id,
      blob,
      savedAt: new Date().toISOString()
    });
    tx.oncomplete = () => { db.close(); resolve(id); };
    tx.onerror = () => { const error = tx.error; db.close(); reject(error); };
    tx.onabort = () => { const error = tx.error; db.close(); reject(error); };
  });
}

async function getDetectionImage(id) {
  if (!id) return null;
  const db = await openNutriSnapImageDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(NUTRISNAP_IMAGE_STORE, "readonly");
    const request = tx.objectStore(NUTRISNAP_IMAGE_STORE).get(id);
    request.onsuccess = () => {
      const result = request.result;
      db.close();
      resolve(result?.blob || null);
    };
    request.onerror = () => { const error = request.error; db.close(); reject(error); };
  });
}

function normalizePredictionClass(rawClass) {
  const value = String(rawClass || "").trim().toLowerCase().replaceAll("-", "_").replaceAll(" ", "_");
  const classMap = {
    sate_ayam: "sate-ayam",
    soto_ayam: "soto-ayam",
    nasi_goreng: "nasi-goreng"
  };
  return classMap[value] || null;
}

function getApiErrorMessage(payload, fallback) {
  if (typeof payload?.detail === "string") return payload.detail;
  if (typeof payload?.error === "string") return payload.error;
  if (typeof payload?.message === "string") return payload.message;
  return fallback;
}
