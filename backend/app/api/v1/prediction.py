"""
Student Performance Prediction API.
"""
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_teacher_or_admin

router = APIRouter(prefix="/predictions", tags=["AI Performance Prediction"])


class PredictionInput(BaseModel):
    student_id: uuid.UUID
    semester: int = Field(ge=1, le=10)
    attendance_pct: float = Field(ge=0, le=100)
    internal_avg: float = Field(ge=0, le=100)
    assignment_avg: float = Field(ge=0, le=100)
    quiz_avg: float = Field(ge=0, le=100)
    prev_gpa: float = Field(ge=0, le=10)
    participation: float = Field(ge=0, le=10)


class BatchPredictionRequest(BaseModel):
    batch_id: uuid.UUID
    semester: int


@router.post("/predict")
async def predict_performance(
    body: PredictionInput,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(get_current_user),
):
    """
    Run AI prediction for a single student.
    Returns grade, risk level, failure probability, and improvement suggestions.
    """
    from app.ai.prediction.performance_predictor import predictor
    from app.services.prediction_service import save_prediction

    features = {
        "attendance_pct": body.attendance_pct,
        "internal_avg": body.internal_avg,
        "assignment_avg": body.assignment_avg,
        "quiz_avg": body.quiz_avg,
        "prev_gpa": body.prev_gpa,
        "participation": body.participation,
    }

    result = predictor.predict(features)
    result["student_id"] = str(body.student_id)
    result["semester"] = body.semester

    # Persist prediction to DB
    saved = await save_prediction(db, student_id=body.student_id, semester=body.semester, data=result)
    result["prediction_id"] = str(saved.id)
    result["predicted_at"] = saved.predicted_at.isoformat()

    return result


@router.post("/batch-predict")
async def batch_predict(
    body: BatchPredictionRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_teacher_or_admin),
):
    """
    Run predictions for all students in a batch.
    Aggregates data from attendance, marks, and assignments automatically.
    """
    from app.services.prediction_service import run_batch_prediction
    results = await run_batch_prediction(db, batch_id=body.batch_id, semester=body.semester)
    return {"batch_id": str(body.batch_id), "predictions": results, "count": len(results)}


@router.get("/students/{student_id}")
async def get_student_predictions(
    student_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Get all historical predictions for a student."""
    from app.services.prediction_service import get_student_predictions
    return await get_student_predictions(db, student_id)


@router.get("/models/compare")
async def compare_models(current_user=Depends(require_teacher_or_admin)):
    """
    Compare all trained ML model accuracies.
    Returns metrics for all 5 models.
    """
    from app.ai.prediction.performance_predictor import predictor
    if not predictor.model_metrics:
        # Train on synthetic data
        df = predictor._generate_synthetic_data(1000)
        metrics = predictor.train(df)
    else:
        metrics = predictor.model_metrics

    return {
        "models": metrics,
        "best_model": predictor.best_model_name,
        "feature_importance": _get_feature_importance(predictor),
    }


@router.post("/models/retrain")
async def retrain_models(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_teacher_or_admin),
):
    """Retrain all models on latest historical data from DB."""
    from app.services.prediction_service import build_training_dataframe
    from app.ai.prediction.performance_predictor import predictor

    df = await build_training_dataframe(db)
    if len(df) < 50:
        # Use synthetic data if insufficient real data
        df = predictor._generate_synthetic_data(1000)

    metrics = predictor.train(df)
    return {
        "message": "Models retrained successfully.",
        "training_samples": len(df),
        "metrics": metrics,
        "best_model": predictor.best_model_name,
    }


@router.get("/batch/{batch_id}/risk-report")
async def get_batch_risk_report(
    batch_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(get_db),
    current_user=Depends(require_teacher_or_admin),
):
    """Get risk distribution and high-risk students for a batch."""
    from app.services.prediction_service import get_batch_risk_report
    return await get_batch_risk_report(db, batch_id)


def _get_feature_importance(predictor) -> dict:
    """Extract feature importance from the best model (if supported)."""
    model = predictor.models.get(predictor.best_model_name)
    if model and hasattr(model, "feature_importances_"):
        importances = model.feature_importances_
        return {
            feat: round(float(imp), 4)
            for feat, imp in zip(predictor.FEATURE_COLS, importances)
        }
    return {}
