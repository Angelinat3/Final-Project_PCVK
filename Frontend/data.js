const DAILY_PROTEIN_TARGET = 80;

function makeDishSvg(label, bgHex, accentHex) {
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="600" height="360" viewBox="0 0 600 360">
      <rect width="600" height="360" fill="${bgHex}"/>
      <circle cx="300" cy="175" r="115" fill="#ffffff" stroke="#e5e7eb" stroke-width="6"/>
      <circle cx="300" cy="175" r="82" fill="${accentHex}" fill-opacity="0.16"/>
      <text x="300" y="170" text-anchor="middle" font-family="sans-serif" font-size="26" font-weight="700" fill="#111827">${label}</text>
      <text x="300" y="202" text-anchor="middle" font-family="sans-serif" font-size="13" fill="#4b5563">NutriSnap Sample</text>
    </svg>`;
  return "data:image/svg+xml;charset=UTF-8," + encodeURIComponent(svg);
}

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
    image: makeDishSvg("Sate Ayam", "#fff7ed", "#ea580c")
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
    image: makeDishSvg("Soto Ayam", "#fefce8", "#ca8a04")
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
    image: makeDishSvg("Nasi Goreng", "#fef2f2", "#dc2626")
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


const NUTRISNAP_DB = "nutrisnap_db";
const NUTRISNAP_STORE = "uploaded_images";

function openNutriSnapDB() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(NUTRISNAP_DB, 1);

    request.onupgradeneeded = () => {
      const db = request.result;
      if (!db.objectStoreNames.contains(NUTRISNAP_STORE)) {
        db.createObjectStore(NUTRISNAP_STORE);
      }
    };

    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function saveUploadedImage(file) {
  const db = await openNutriSnapDB();

  return new Promise((resolve, reject) => {
    const transaction = db.transaction(NUTRISNAP_STORE, "readwrite");
    transaction.objectStore(NUTRISNAP_STORE).put(file, "latest");

    transaction.oncomplete = () => {
      db.close();
      resolve();
    };

    transaction.onerror = () => {
      db.close();
      reject(transaction.error);
    };
  });
}

async function getUploadedImage() {
  const db = await openNutriSnapDB();

  return new Promise((resolve, reject) => {
    const transaction = db.transaction(NUTRISNAP_STORE, "readonly");
    const request = transaction.objectStore(NUTRISNAP_STORE).get("latest");

    request.onsuccess = () => {
      db.close();
      resolve(request.result || null);
    };

    request.onerror = () => {
      db.close();
      reject(request.error);
    };
  });
}
