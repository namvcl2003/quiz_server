# quiz_server/models/analytics_models.py

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# ========================================
# REQUEST MODELS
# ========================================

class AnalyticsRequest(BaseModel):
    user_id: int = Field(..., description="User ID để phân tích")
    subject: Optional[str] = None
    topic: Optional[str] = None
    period_days: int = Field(30, description="Số ngày phân tích")

class PredictionRequest(BaseModel):
    user_id: int
    subject: Optional[str] = None
    exam_id: Optional[int] = None

class ComparisonRequest(BaseModel):
    user_id: int
    class_id: Optional[int] = None

# ========================================
# RESPONSE MODELS  
# ========================================

class StudentOverview(BaseModel):
    student_name: str
    total_exams: int
    average_score: float
    highest_score: float
    lowest_score: float
    recent_scores: List[float]
    score_stability: float
    last_exam_date: Optional[str]
    subjects_studied: List[str]
    topics_covered: List[str]
    grade: str
    trend: str

class SubjectPerformance(BaseModel):
    subject: str
    exam_count: int
    average_score: float
    max_score: float
    min_score: float
    performance_level: str

class TopicPerformance(BaseModel):
    topic: str
    subject: Optional[str]
    accuracy_rate: float
    total_attempts: int
    mastery_status: str

class StrengthWeakness(BaseModel):
    area: str
    score: float
    attempts: int
    assessment: str
    priority: Optional[str]
    suggestion: Optional[str]

class ScorePrediction(BaseModel):
    predicted_score: float
    confidence: float
    trend: str
    based_on_exams: int
    advice: str
    current_average: float

class PeerComparison(BaseModel):
    student_name: str
    rank: str
    percentile: float
    classification: str
    your_average: float
    class_average: float
    difference_from_avg: float
    total_exams: int
    consistency: str
    top_performers: List[Dict[str, Any]]

class StudyRecommendation(BaseModel):
    immediate_actions: List[Dict[str, str]]
    weekly_goals: List[str]
    monthly_targets: List[str]
    study_tips: List[str]
    priority_topics: List[Dict[str, Any]]

class ProgressReport(BaseModel):
    period: str
    report_date: str
    summary: Dict[str, Any]
    improvements: List[str]
    concerns: List[str]
    achievements: List[str]
    trend_visual: Optional[str]

class DashboardResponse(BaseModel):
    overview: StudentOverview
    subject_analysis: List[SubjectPerformance]
    topic_analysis: List[TopicPerformance]
    strengths_weaknesses: Dict[str, List[StrengthWeakness]]
    prediction: ScorePrediction
    peer_comparison: Optional[PeerComparison]
    recommendations: StudyRecommendation
    recent_progress: ProgressReport

class ClassAnalytics(BaseModel):
    class_id: int
    class_name: Optional[str]
    total_students: int
    class_average: float
    class_median: float
    std_deviation: float
    top_performers: List[Dict[str, Any]]
    needs_attention: List[Dict[str, Any]]
    distribution: Dict[str, int]

# ========================================
# ERROR RESPONSES
# ========================================

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    status_code: int = 500