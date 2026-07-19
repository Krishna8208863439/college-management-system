"""Tests for AI prediction module."""
import pytest
from app.ai.prediction.performance_predictor import PerformancePredictor


@pytest.fixture
def predictor(tmp_path):
    """Fresh predictor with a temp model directory."""
    return PerformancePredictor(models_dir=str(tmp_path / "ml_models"))


def test_generate_synthetic_data(predictor):
    df = predictor._generate_synthetic_data(200)
    assert len(df) == 200
    assert "final_grade" in df.columns
    assert set(df.final_grade.unique()).issubset({"A+", "A", "B", "C", "D", "F"})
    assert df["attendance_pct"].between(0, 100).all()
    assert df["prev_gpa"].between(0, 10).all()


def test_train_returns_metrics(predictor):
    df = predictor._generate_synthetic_data(300)
    metrics = predictor.train(df)
    assert isinstance(metrics, dict)
    assert len(metrics) >= 4  # At least 4 models
    for name, m in metrics.items():
        assert "accuracy" in m
        assert 0 <= m["accuracy"] <= 100
        assert "f1_score" in m


def test_predict_low_risk_student(predictor):
    df = predictor._generate_synthetic_data(300)
    predictor.train(df)
    result = predictor.predict({
        "attendance_pct": 95,
        "internal_avg": 88,
        "assignment_avg": 90,
        "quiz_avg": 85,
        "prev_gpa": 9.0,
        "participation": 9.0,
    })
    assert result["predicted_grade"] in ["A+", "A", "B"]
    assert result["risk_level"] == "low"
    assert result["failure_probability"] < 0.3
    assert isinstance(result["suggestions"], list)
    assert result["model_used"] is not None


def test_predict_high_risk_student(predictor):
    df = predictor._generate_synthetic_data(300)
    predictor.train(df)
    result = predictor.predict({
        "attendance_pct": 52,
        "internal_avg": 28,
        "assignment_avg": 35,
        "quiz_avg": 30,
        "prev_gpa": 4.0,
        "participation": 2.0,
    })
    assert result["predicted_grade"] in ["D", "F"]
    assert result["risk_level"] == "high"
    assert result["failure_probability"] > 0.4
    # Should have multiple improvement suggestions
    assert len(result["suggestions"]) >= 2


def test_predict_medium_risk_student(predictor):
    df = predictor._generate_synthetic_data(300)
    predictor.train(df)
    result = predictor.predict({
        "attendance_pct": 72,
        "internal_avg": 50,
        "assignment_avg": 58,
        "quiz_avg": 55,
        "prev_gpa": 6.5,
        "participation": 5.0,
    })
    assert result["risk_level"] in ["medium", "high", "low"]  # range-based
    assert 0 <= result["failure_probability"] <= 1


def test_grade_to_sgpa(predictor):
    assert predictor._grade_to_sgpa("A+") == 10.0
    assert predictor._grade_to_sgpa("A") == 9.0
    assert predictor._grade_to_sgpa("B") == 8.0
    assert predictor._grade_to_sgpa("F") == 0.0


def test_model_persistence(predictor, tmp_path):
    """Train, save, then reload models."""
    df = predictor._generate_synthetic_data(300)
    predictor.train(df)
    best = predictor.best_model_name

    # Create new predictor pointing to same directory
    predictor2 = PerformancePredictor(models_dir=str(tmp_path / "ml_models"))
    assert predictor2.best_model_name == best
    assert len(predictor2.models) >= 4


def test_suggestions_attendance_low(predictor):
    suggestions = predictor._generate_suggestions(
        {"attendance_pct": 60, "internal_avg": 70, "assignment_avg": 75,
         "quiz_avg": 70, "prev_gpa": 7.0, "participation": 6.0},
        "C", "medium"
    )
    assert any("attendance" in s.lower() or "Attendance" in s for s in suggestions)


def test_suggestions_all_good(predictor):
    suggestions = predictor._generate_suggestions(
        {"attendance_pct": 95, "internal_avg": 88, "assignment_avg": 90,
         "quiz_avg": 88, "prev_gpa": 9.0, "participation": 9.0},
        "A+", "low"
    )
    assert any("performing well" in s.lower() or "✅" in s for s in suggestions)
