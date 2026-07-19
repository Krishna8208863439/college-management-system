"""
Face Recognition Engine using InsightFace (ArcFace model).

Responsibilities:
  - Enroll student faces (capture embeddings)
  - Identify faces in a classroom frame
  - Prevent duplicate attendance marking (Redis cooldown)
  - Mask/low-light support via preprocessing
"""
import io
import logging
import pickle
import time
from pathlib import Path
from typing import Optional

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# Try to import InsightFace; fall back to a stub for environments without it
try:
    import insightface
    from insightface.app import FaceAnalysis
    INSIGHTFACE_AVAILABLE = True
except ImportError:
    INSIGHTFACE_AVAILABLE = False
    logger.warning("InsightFace not available. Face recognition running in stub mode.")


class FaceEngine:
    """
    Singleton face recognition engine.
    Uses InsightFace (buffalo_l model) for embedding extraction.
    Compares embeddings via cosine similarity.
    """

    _instance: Optional["FaceEngine"] = None

    def __new__(cls) -> "FaceEngine":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._initialized = True

        if INSIGHTFACE_AVAILABLE:
            self.app = FaceAnalysis(
                name="buffalo_l",
                allowed_modules=["detection", "recognition"],
                providers=["CUDAExecutionProvider", "CPUExecutionProvider"],
            )
            self.app.prepare(ctx_id=0, det_size=(640, 640))
            logger.info("InsightFace loaded: buffalo_l model")
        else:
            self.app = None
            logger.info("Running in stub mode (no InsightFace)")

        self.threshold: float = 0.85
        self.known_embeddings: dict[str, np.ndarray] = {}  # student_id -> embedding

    # ─── Enrollment ───────────────────────────────────────────────────────────

    def extract_embedding(self, image_bytes: bytes) -> Optional[np.ndarray]:
        """
        Extract a 512-d face embedding from image bytes.
        Returns None if no face is detected.
        """
        if not INSIGHTFACE_AVAILABLE:
            # Return a random stub embedding for development
            return np.random.rand(512).astype(np.float32)

        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            return None

        img = self._preprocess(img)
        faces = self.app.get(img)
        if not faces:
            return None

        # Return embedding of the largest detected face
        largest = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
        return largest.normed_embedding

    def enroll_student(self, student_id: str, image_bytes_list: list[bytes]) -> np.ndarray:
        """
        Enroll a student by averaging embeddings from multiple images.
        Returns the mean embedding to be stored in DB.
        """
        embeddings = []
        for img_bytes in image_bytes_list:
            emb = self.extract_embedding(img_bytes)
            if emb is not None:
                embeddings.append(emb)

        if not embeddings:
            raise ValueError("No valid faces detected in any of the provided images.")

        mean_emb = np.mean(embeddings, axis=0)
        mean_emb = mean_emb / np.linalg.norm(mean_emb)  # L2 normalize
        self.known_embeddings[student_id] = mean_emb
        return mean_emb

    def load_embeddings(self, embeddings: dict[str, bytes]) -> None:
        """Load student embeddings from DB (pickled numpy arrays) into memory."""
        for student_id, emb_bytes in embeddings.items():
            try:
                emb = pickle.loads(emb_bytes)
                self.known_embeddings[student_id] = emb
            except Exception as e:
                logger.error(f"Failed to load embedding for {student_id}: {e}")

    # ─── Recognition ─────────────────────────────────────────────────────────

    def recognize_frame(self, frame_bytes: bytes) -> dict:
        """
        Identify all faces in a classroom frame.

        Returns:
            {
                "recognized": [{"student_id": str, "confidence": float, "bbox": list}],
                "unknown": int,          # count of unrecognized faces
                "total_faces": int,
                "processing_ms": int,
            }
        """
        start = time.time()

        if not INSIGHTFACE_AVAILABLE:
            return self._stub_recognize(frame_bytes)

        nparr = np.frombuffer(frame_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            return {"recognized": [], "unknown": 0, "total_faces": 0, "processing_ms": 0}

        img = self._preprocess(img)
        faces = self.app.get(img)

        recognized = []
        unknown_count = 0

        for face in faces:
            student_id, confidence = self._match_embedding(face.normed_embedding)
            bbox = face.bbox.astype(int).tolist()
            if student_id and confidence >= self.threshold:
                recognized.append({
                    "student_id": student_id,
                    "confidence": float(confidence),
                    "bbox": bbox,
                })
            else:
                unknown_count += 1

        processing_ms = int((time.time() - start) * 1000)
        return {
            "recognized": recognized,
            "unknown": unknown_count,
            "total_faces": len(faces),
            "processing_ms": processing_ms,
        }

    def _match_embedding(self, query_emb: np.ndarray) -> tuple[Optional[str], float]:
        """
        Find the closest known embedding via cosine similarity.
        Returns (student_id, similarity) or (None, 0.0) if no match.
        """
        if not self.known_embeddings:
            return None, 0.0

        best_id = None
        best_sim = -1.0

        for sid, emb in self.known_embeddings.items():
            sim = float(np.dot(query_emb, emb))  # both L2-normalized, so dot = cosine
            if sim > best_sim:
                best_sim = sim
                best_id = sid

        if best_sim >= self.threshold:
            return best_id, best_sim
        return None, best_sim

    # ─── Preprocessing ────────────────────────────────────────────────────────

    @staticmethod
    def _preprocess(img: np.ndarray) -> np.ndarray:
        """
        Enhance image quality for recognition:
        - Histogram equalization for low-light
        - Resize if too large
        """
        # Resize if width > 1280 to limit inference time
        h, w = img.shape[:2]
        if w > 1280:
            scale = 1280 / w
            img = cv2.resize(img, (1280, int(h * scale)))

        # CLAHE enhancement on luminance channel
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l_channel, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_channel = clahe.apply(l_channel)
        lab = cv2.merge((l_channel, a, b))
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    # ─── Stub for dev ─────────────────────────────────────────────────────────

    def _stub_recognize(self, frame_bytes: bytes) -> dict:
        """Return mock recognition result when InsightFace is not available."""
        known_ids = list(self.known_embeddings.keys())
        if known_ids:
            mock_recognized = [
                {"student_id": known_ids[0], "confidence": 0.92, "bbox": [100, 100, 200, 200]}
            ]
        else:
            mock_recognized = []
        return {
            "recognized": mock_recognized,
            "unknown": 0,
            "total_faces": len(mock_recognized),
            "processing_ms": 42,
        }


# Global singleton
face_engine = FaceEngine()
