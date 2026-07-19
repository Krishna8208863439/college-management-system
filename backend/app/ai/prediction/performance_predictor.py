"""
Student Performance Prediction Engine.

Trains and evaluates 5 ML models, selects the best one, and
generates predictions with risk levels and improvement suggestions.

Models:
  1. Random Forest
  2. XGBoost
  3. Decision Tree
  4. Logistic Regression
  5. Gradient Boosting

Input Features:
  - attendance_pct (0-100)
  - internal_avg   (0-100)
  - assignment_avg (0-100)
  - quiz_avg       (0-100)
  - prev_gpa       (0-10)
  - participation  (0-10)

Outputs:
  - predicted_grade: A+/A/B/C/D/F
  - failure_probability: 0.0-1.0
  - risk_level: low/medium/high
  - predicted_sgpa: 0.0-10.0
  - suggestions: list of personalized recommendations
  - model_comparison: accuracy metrics for all 5 models
"""
import logging
import os
import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, roc_auc_score)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

try:
    import xgboost as xgb
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False

logger = logging.getLogger(__name__)


class PerformancePredictor:
    """
    Multi-model performance prediction system.
    Trains on historical data; predicts grade, risk, and SGPA.
    """

    FEATURE_COLS = [
        "attendance_pct",
        "internal_avg",
        "assignment_avg",
        "quiz_avg",
        "prev_gpa",
        "participation",
    ]

    GRADE_MAP = {
        "A+": (9.0, 10.0),
        "A":  (8.0, 9.0),
        "B":  (7.0, 8.0),
        "C":  (6.0, 7.0),
        "D":  (5.0, 6.0),
        "F":  (0.0, 5.0),
    }

    def __init__(self, models_dir: str = "ai_models/ml"):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.models: dict[str, Any] = {}
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.best_model_name: str | None = None
        self.model_metrics: dict[str, dict] = {}
        self._load_or_create_models()

    # ─── Training ────────────────────────────────────────────────────────────

    def _build_models(self) -> dict[str, Any]:
        models = {
            "random_forest": RandomForestClassifier(
                n_estimators=200, max_depth=10, random_state=42, n_jobs=-1
            ),
            "decision_tree": DecisionTreeClassifier(max_depth=8, random_state=42),
            "logistic_regression": LogisticRegression(max_iter=500, random_state=42, C=1.0),
            "gradient_boosting": GradientBoostingClassifier(
                n_estimators=150, learning_rate=0.1, max_depth=5, random_state=42
            ),
        }
        if XGB_AVAILABLE:
            models["xgboost"] = xgb.XGBClassifier(
                n_estimators=200, learning_rate=0.1, max_depth=6,
                use_label_encoder=False, eval_metric="logloss", random_state=42
            )
        return models

    def train(self, df: pd.DataFrame) -> dict[str, dict]:
        """
        Train all models on the provided dataframe.
        Returns comparison metrics for all models.

        Expected columns: FEATURE_COLS + ['final_grade']
        """
        X = df[self.FEATURE_COLS].values
        y = df["final_grade"].values

        X = self.scaler.fit_transform(X)
        y_enc = self.label_encoder.fit_transform(y)

        X_train, X_test, y_train, y_test = train_test_split(
            X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
        )

        candidates = self._build_models()
        best_acc = 0.0

        for name, model in candidates.items():
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            acc = accuracy_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)
            cv_scores = cross_val_score(model, X, y_enc, cv=5, scoring="accuracy")

            self.model_metrics[name] = {
                "accuracy": round(acc * 100, 2),
                "f1_score": round(f1 * 100, 2),
                "cv_mean": round(cv_scores.mean() * 100, 2),
                "cv_std": round(cv_scores.std() * 100, 2),
            }
            self.models[name] = model

            if acc > best_acc:
                best_acc = acc
                self.best_model_name = name

        self._save_models()
        logger.info(f"Training complete. Best model: {self.best_model_name} ({best_acc*100:.1f}%)")
        return self.model_metrics

    # ─── Prediction ──────────────────────────────────────────────────────────

    def predict(self, features: dict[str, float]) -> dict:
        """
        Predict performance for a single student.

        Args:
            features: dict with keys matching FEATURE_COLS

        Returns:
            {
                "predicted_grade": str,
                "failure_probability": float,
                "risk_level": str,
                "predicted_sgpa": float,
                "confidence_score": float,
                "model_used": str,
                "model_accuracy": float,
                "suggestions": list[str],
                "model_comparison": dict,
            }
        """
        if not self.models or self.best_model_name not in self.models:
            # Generate synthetic training data and train if no model exists
            logger.warning("No trained model found. Generating synthetic data for training.")
            synthetic_df = self._generate_synthetic_data(500)
            self.train(synthetic_df)

        X = np.array([[features.get(col, 0.0) for col in self.FEATURE_COLS]])
        X_scaled = self.scaler.transform(X)

        best_model = self.models[self.best_model_name]
        grade_enc = best_model.predict(X_scaled)[0]
        predicted_grade = self.label_encoder.inverse_transform([grade_enc])[0]

        # Failure probability = probability of 'F' class
        if hasattr(best_model, "predict_proba"):
            proba = best_model.predict_proba(X_scaled)[0]
            f_idx = list(self.label_encoder.classes_).index("F") if "F" in self.label_encoder.classes_ else -1
            failure_prob = float(proba[f_idx]) if f_idx >= 0 else 0.0
            confidence = float(max(proba))
        else:
            failure_prob = 1.0 if predicted_grade == "F" else 0.0
            confidence = 0.75

        risk_level = self._calculate_risk(features, failure_prob)
        predicted_sgpa = self._grade_to_sgpa(predicted_grade)
        suggestions = self._generate_suggestions(features, predicted_grade, risk_level)
        model_acc = self.model_metrics.get(self.best_model_name, {}).get("accuracy", 0.0)

        return {
            "predicted_grade": predicted_grade,
            "failure_probability": round(failure_prob, 3),
            "risk_level": risk_level,
            "predicted_sgpa": round(predicted_sgpa, 2),
            "confidence_score": round(confidence, 3),
            "model_used": self.best_model_name,
            "model_accuracy": model_acc,
            "suggestions": suggestions,
            "model_comparison": self.model_metrics,
        }

    # ─── Helpers ─────────────────────────────────────────────────────────────

    def _calculate_risk(self, features: dict, failure_prob: float) -> str:
        """Determine risk level from features and failure probability."""
        attendance = features.get("attendance_pct", 100)
        internal = features.get("internal_avg", 100)

        if failure_prob > 0.6 or attendance < 60 or internal < 35:
            return "high"
        elif failure_prob > 0.3 or attendance < 75 or internal < 50:
            return "medium"
        return "low"

    def _grade_to_sgpa(self, grade: str) -> float:
        grade_sgpa = {"A+": 10.0, "A": 9.0, "B": 8.0, "C": 7.0, "D": 5.5, "F": 0.0}
        return grade_sgpa.get(grade, 6.0)

    def _generate_suggestions(
        self, features: dict, grade: str, risk: str
    ) -> list[str]:
        """Generate personalized improvement suggestions based on weak areas."""
        suggestions = []
        att = features.get("attendance_pct", 100)
        internal = features.get("internal_avg", 100)
        assignment = features.get("assignment_avg", 100)
        quiz = features.get("quiz_avg", 100)
        prev_gpa = features.get("prev_gpa", 10)
        participation = features.get("participation", 10)

        if att < 75:
            suggestions.append(
                f"⚠️ Attendance is critically low ({att:.1f}%). Improve to at least 75% "
                "to be eligible for examinations."
            )
        elif att < 85:
            suggestions.append(
                f"📅 Attendance ({att:.1f}%) needs improvement. Aim for 90%+ for better performance."
            )

        if internal < 50:
            suggestions.append(
                "📚 Internal marks are below average. Focus on class tests and seek "
                "teacher guidance for weak topics."
            )

        if assignment < 60:
            suggestions.append(
                "✏️ Submit all pending assignments on time. Assignments contribute "
                "significantly to internal assessment."
            )

        if quiz < 60:
            suggestions.append(
                "🧪 Quiz performance is low. Practice previous year questions and "
                "review fundamentals regularly."
            )

        if participation < 5:
            suggestions.append(
                "🙋 Increase classroom participation. Active engagement improves "
                "understanding and teacher assessment."
            )

        if grade == "F":
            suggestions.append(
                "🚨 High risk of failure. Strongly recommended to meet your academic "
                "advisor and create a study plan immediately."
            )
        elif grade in ("C", "D"):
            suggestions.append(
                "📈 Performance can improve. Consider forming study groups, using library "
                "resources, and attending extra tutorials."
            )

        if not suggestions:
            suggestions.append(
                "✅ You are performing well! Maintain consistency and aim for higher grades."
            )

        return suggestions

    def _generate_synthetic_data(self, n: int = 500) -> pd.DataFrame:
        """Generate synthetic training data for initial model training."""
        np.random.seed(42)
        df = pd.DataFrame({
            "attendance_pct": np.clip(np.random.normal(75, 15, n), 0, 100),
            "internal_avg": np.clip(np.random.normal(65, 18, n), 0, 100),
            "assignment_avg": np.clip(np.random.normal(70, 15, n), 0, 100),
            "quiz_avg": np.clip(np.random.normal(68, 16, n), 0, 100),
            "prev_gpa": np.clip(np.random.normal(7.0, 1.5, n), 0, 10),
            "participation": np.clip(np.random.normal(6.0, 2.0, n), 0, 10),
        })

        # Deterministic grade assignment based on weighted score
        score = (
            df.attendance_pct * 0.20
            + df.internal_avg * 0.30
            + df.assignment_avg * 0.15
            + df.quiz_avg * 0.15
            + df.prev_gpa * 8 * 0.15
            + df.participation * 5 * 0.05
        )

        def score_to_grade(s):
            if s >= 90: return "A+"
            if s >= 80: return "A"
            if s >= 70: return "B"
            if s >= 60: return "C"
            if s >= 50: return "D"
            return "F"

        df["final_grade"] = score.apply(score_to_grade)
        return df

    # ─── Persistence ─────────────────────────────────────────────────────────

    def _save_models(self) -> None:
        for name, model in self.models.items():
            path = self.models_dir / f"{name}.pkl"
            with open(path, "wb") as f:
                pickle.dump(model, f)
        with open(self.models_dir / "scaler.pkl", "wb") as f:
            pickle.dump(self.scaler, f)
        with open(self.models_dir / "label_encoder.pkl", "wb") as f:
            pickle.dump(self.label_encoder, f)
        with open(self.models_dir / "metrics.pkl", "wb") as f:
            pickle.dump({"metrics": self.model_metrics, "best": self.best_model_name}, f)
        logger.info(f"Saved {len(self.models)} models to {self.models_dir}")

    def _load_or_create_models(self) -> None:
        scaler_path = self.models_dir / "scaler.pkl"
        encoder_path = self.models_dir / "label_encoder.pkl"
        metrics_path = self.models_dir / "metrics.pkl"

        if scaler_path.exists() and encoder_path.exists():
            with open(scaler_path, "rb") as f:
                self.scaler = pickle.load(f)
            with open(encoder_path, "rb") as f:
                self.label_encoder = pickle.load(f)
            with open(metrics_path, "rb") as f:
                data = pickle.load(f)
                self.model_metrics = data["metrics"]
                self.best_model_name = data["best"]

            model_names = ["random_forest", "decision_tree", "logistic_regression", "gradient_boosting"]
            if XGB_AVAILABLE:
                model_names.append("xgboost")

            for name in model_names:
                path = self.models_dir / f"{name}.pkl"
                if path.exists():
                    with open(path, "rb") as f:
                        self.models[name] = pickle.load(f)

            logger.info(f"Loaded {len(self.models)} pre-trained models from {self.models_dir}")
        else:
            logger.info("No pre-trained models found. Will train on first prediction request.")


# Global singleton instance
predictor = PerformancePredictor()
