NutriSnap Frontend Integration Patch

Files:
- take-picture.html: retains camera/gallery UI and uses FastAPI POST /api/v1/predictions/predict with multipart field `file`.
- data.js: adds API endpoint constants and a dedicated IndexedDB store for uploaded/captured image blobs.
- description.html: loads the stored image blob on the Description page.

Backend contract expected (previously tested):
POST http://<frontend-host>:8000/api/v1/predictions/predict
Content-Type: multipart/form-data
Field: file
JSON response: { success, prediction, confidence, class_probabilities }
prediction labels: sate_ayam, soto_ayam, nasi_goreng
GET /api/v1/predictions/status is used for the API badge.

Nutrition macros remain the existing static values from DISHES; the classifier returns the food class, not nutrition values.
No backend files or dependencies are changed.

Install:
1. Back up current frontend files.
2. Replace take-picture.html, data.js, and description.html with these files.
3. Keep styles.css and image assets unchanged.
4. Run frontend and backend, then test one real photo from Take Picture.
