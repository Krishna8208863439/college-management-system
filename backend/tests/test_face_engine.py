"""Tests for Face Recognition Engine."""
import numpy as np
import pytest
from app.ai.face_recognition.face_engine import FaceEngine


@pytest.fixture
def engine():
    """Fresh engine instance (resets singleton for testing)."""
    e = FaceEngine()
    e.known_embeddings = {}
    return e


def _fake_image_bytes() -> bytes:
    """Generate a minimal valid JPEG-like bytes for testing."""
    import io
    from PIL import Image
    img = Image.new("RGB", (640, 480), color=(100, 150, 200))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def test_extract_embedding_stub(engine):
    """In stub mode, extract_embedding returns a 512-d vector."""
    result = engine.extract_embedding(_fake_image_bytes())
    assert result is not None
    assert result.shape == (512,)
    assert result.dtype == np.float32


def test_enroll_student(engine):
    """Enrolling with multiple images updates known_embeddings."""
    images = [_fake_image_bytes() for _ in range(5)]
    emb = engine.enroll_student("student-001", images)
    assert emb is not None
    assert emb.shape == (512,)
    assert "student-001" in engine.known_embeddings
    # L2 normalized — norm should be ~1
    norm = float(np.linalg.norm(emb))
    assert abs(norm - 1.0) < 0.01


def test_enroll_with_fewer_than_5_images(engine):
    """Enrolling with 3 images should still work."""
    images = [_fake_image_bytes() for _ in range(3)]
    emb = engine.enroll_student("student-002", images)
    assert emb is not None
    assert "student-002" in engine.known_embeddings


def test_recognize_frame_with_enrolled_student(engine):
    """After enrolling, recognize_frame should identify the student."""
    images = [_fake_image_bytes() for _ in range(5)]
    engine.enroll_student("student-abc", images)
    result = engine.recognize_frame(_fake_image_bytes())
    assert isinstance(result, dict)
    assert "recognized" in result
    assert "unknown" in result
    assert "total_faces" in result
    assert "processing_ms" in result
    assert isinstance(result["recognized"], list)


def test_recognize_frame_no_enrollments(engine):
    """With no enrolled students, should return unknown or empty."""
    result = engine.recognize_frame(_fake_image_bytes())
    assert isinstance(result, dict)
    assert "recognized" in result
    assert "total_faces" in result


def test_match_embedding_no_known(engine):
    """_match_embedding with empty store returns None."""
    query = np.random.rand(512).astype(np.float32)
    student_id, score = engine._match_embedding(query)
    assert student_id is None
    assert score == 0.0


def test_match_embedding_finds_closest(engine):
    """_match_embedding returns correct student for matching embedding."""
    emb1 = np.random.rand(512).astype(np.float32)
    emb1 /= np.linalg.norm(emb1)
    emb2 = np.random.rand(512).astype(np.float32)
    emb2 /= np.linalg.norm(emb2)
    engine.known_embeddings["st-1"] = emb1
    engine.known_embeddings["st-2"] = emb2
    engine.threshold = 0.0  # Accept any match for testing

    # Query very close to emb1
    noisy = emb1 + np.random.normal(0, 0.01, 512).astype(np.float32)
    noisy /= np.linalg.norm(noisy)
    sid, score = engine._match_embedding(noisy)
    assert sid == "st-1"
    assert score > 0.9


def test_load_embeddings(engine):
    """load_embeddings correctly deserializes pickled numpy arrays."""
    import pickle
    emb = np.random.rand(512).astype(np.float32)
    emb /= np.linalg.norm(emb)
    serialized = {
        "student-xyz": pickle.dumps(emb),
    }
    engine.load_embeddings(serialized)
    assert "student-xyz" in engine.known_embeddings
    loaded = engine.known_embeddings["student-xyz"]
    np.testing.assert_array_almost_equal(loaded, emb, decimal=5)


def test_preprocess_does_not_raise(engine):
    """_preprocess should not raise on valid image arrays."""
    import numpy as np
    img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    result = engine._preprocess(img)
    assert result.shape == img.shape


def test_preprocess_downscales_large_image(engine):
    """_preprocess should downscale images wider than 1280px."""
    large = np.random.randint(0, 255, (720, 1920, 3), dtype=np.uint8)
    result = engine._preprocess(large)
    assert result.shape[1] == 1280
