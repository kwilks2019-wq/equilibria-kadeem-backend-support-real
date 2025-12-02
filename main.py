"""FastAPI backend for Equilibria prototype (Kadeem section)."""
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from recovery_engine import (
    RecoveryInputs,
    compute_recovery_score,
    recommend_activity,
    predict_today_1rm,
)


app = FastAPI(
    title="Equilibria Backend",
    description="Recovery-focused fitness backend (Kadeem fullstack support).",
    version="1.0.0",
)

# Allow local frontend / RN app to call API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static dashboard
app.mount("/static", StaticFiles(directory=".", html=True), name="static_root")


# --------- In-memory 'database' --------- #

class UserProfile(BaseModel):
    user_id: int
    name: str
    age: int = Field(..., ge=13, le=100)
    training_goal: Optional[str] = None


class UpdateUserProfile(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = Field(None, ge=13, le=100)
    training_goal: Optional[str] = None


class DailyInsight(BaseModel):
    date: date
    recovery_score: float
    recommendation: str


class WeeklyInsights(BaseModel):
    user_id: int
    insights: List[DailyInsight]
    average_recovery: float


class RecoveryRequest(BaseModel):
    sleep_hours: float
    soreness: float
    energy: float
    last_set_weight: float
    last_set_reps: int


class RecoveryResponse(BaseModel):
    recovery_score: float
    recommendation: str
    today_estimated_1rm: float


USER_PROFILES: Dict[int, UserProfile] = {}
USER_RECOVERY_HISTORY: Dict[int, List[DailyInsight]] = {}


def _seed_fake_insights(user_id: int) -> None:
    """Seed 7 days of demo insights for a new user."""
    if user_id in USER_RECOVERY_HISTORY:
        return
    today = date.today()
    history: List[DailyInsight] = []
    for i in range(7):
        d = today - timedelta(days=i)
        score = 5 + (i % 4)  # simple pattern 5-8
        rec = recommend_activity(score)
        history.append(DailyInsight(date=d, recovery_score=score, recommendation=rec))
    USER_RECOVERY_HISTORY[user_id] = list(reversed(history))


# --------- Endpoints --------- #

@app.get("/check-status")
async def check_status() -> dict:
    """Health-check endpoint for monitoring and admin dashboard."""
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat() + "Z"}


@app.post("/profile", response_model=UserProfile)
async def create_or_update_profile(profile: UserProfile) -> UserProfile:
    USER_PROFILES[profile.user_id] = profile
    _seed_fake_insights(profile.user_id)
    return profile


@app.get("/profile/{user_id}", response_model=UserProfile)
async def get_profile(user_id: int) -> UserProfile:
    profile = USER_PROFILES.get(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    return profile


@app.patch("/profile/{user_id}", response_model=UserProfile)
async def patch_profile(user_id: int, update: UpdateUserProfile) -> UserProfile:
    profile = USER_PROFILES.get(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    data = profile.dict()
    for field, value in update.dict(exclude_unset=True).items():
        data[field] = value
    new_profile = UserProfile(**data)
    USER_PROFILES[user_id] = new_profile
    return new_profile


@app.post("/recovery/evaluate", response_model=RecoveryResponse)
async def evaluate_recovery(payload: RecoveryRequest) -> RecoveryResponse:
    inputs = RecoveryInputs(
        sleep_hours=payload.sleep_hours,
        soreness=payload.soreness,
        energy=payload.energy,
    )
    score = compute_recovery_score(inputs)
    rec = recommend_activity(score)
    today_1rm = predict_today_1rm(payload.last_set_weight, payload.last_set_reps, inputs)
    return RecoveryResponse(
        recovery_score=score,
        recommendation=rec,
        today_estimated_1rm=today_1rm,
    )


@app.get("/insights/weekly/{user_id}", response_model=WeeklyInsights)
async def get_weekly_insights(user_id: int) -> WeeklyInsights:
    history = USER_RECOVERY_HISTORY.get(user_id)
    if not history:
        raise HTTPException(status_code=404, detail="No insights found for user")
    avg = sum(i.recovery_score for i in history) / len(history)
    return WeeklyInsights(
        user_id=user_id,
        insights=history,
        average_recovery=round(avg, 2),
    )


if __name__ == "__main__":  # simple dev runner
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
