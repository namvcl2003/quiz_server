# quiz_server/routers/analytics.py

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging

from models.analytics_models import (
    AnalyticsRequest,
    PredictionRequest,
    ComparisonRequest,
    StudentOverview,
    SubjectPerformance,
    TopicPerformance,
    StrengthWeakness,
    ScorePrediction,
    PeerComparison,
    StudyRecommendation,
    ProgressReport,
    DashboardResponse,
    ClassAnalytics,
    ErrorResponse
)
from services.analytics_service import analytics_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["Analytics"])

# ========================================
# 1. STUDENT OVERVIEW
# ========================================

@router.get("/student/{user_id}/overview", response_model=StudentOverview)
async def get_student_overview(user_id: int):
    """
    Lấy thông tin tổng quan của học sinh
    """
    try:
        result = await analytics_service.get_student_overview(user_id)
        if "message" in result:
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except Exception as e:
        logger.error(f"Error in get_student_overview: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 2. SUBJECT & TOPIC ANALYSIS
# ========================================

@router.get("/student/{user_id}/subjects")
async def analyze_by_subject(user_id: int):
    """
    Phân tích hiệu suất theo từng môn học
    """
    try:
        result = await analytics_service.analyze_by_subject(user_id)
        return {"subjects": result}
    except Exception as e:
        logger.error(f"Error in analyze_by_subject: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/student/{user_id}/topics")
async def analyze_by_topic(user_id: int):
    """
    Phân tích hiệu suất theo từng chủ đề
    """
    try:
        result = await analytics_service.analyze_by_topic(user_id)
        return {"topics": result}
    except Exception as e:
        logger.error(f"Error in analyze_by_topic: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 3. STRENGTHS & WEAKNESSES
# ========================================

@router.get("/student/{user_id}/strengths-weaknesses")
async def get_strengths_weaknesses(user_id: int):
    """
    Xác định điểm mạnh và điểm yếu của học sinh
    """
    try:
        result = await analytics_service.identify_strengths_weaknesses(user_id)
        if "message" in result:
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except Exception as e:
        logger.error(f"Error in get_strengths_weaknesses: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 4. SCORE PREDICTION
# ========================================

@router.post("/predict-score", response_model=ScorePrediction)
async def predict_score(request: PredictionRequest):
    """
    Dự đoán điểm số tiếp theo dựa trên lịch sử
    """
    try:
        result = await analytics_service.predict_next_score(
            request.user_id, 
            request.subject
        )
        if "message" in result:
            raise HTTPException(status_code=400, detail=result["message"])
        return result
    except Exception as e:
        logger.error(f"Error in predict_score: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/student/{user_id}/predict")
async def predict_next_score(
    user_id: int,
    subject: Optional[str] = Query(None, description="Filter by subject")
):
    """
    Dự đoán điểm số tiếp theo (GET method)
    """
    try:
        result = await analytics_service.predict_next_score(user_id, subject)
        if "message" in result:
            raise HTTPException(status_code=400, detail=result["message"])
        return result
    except Exception as e:
        logger.error(f"Error in predict_next_score: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 5. PEER COMPARISON
# ========================================

@router.post("/compare-peers", response_model=PeerComparison)
async def compare_with_peers(request: ComparisonRequest):
    """
    So sánh với các bạn trong lớp
    """
    try:
        result = await analytics_service.compare_with_peers(
            request.user_id,
            request.class_id
        )
        if "message" in result:
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except Exception as e:
        logger.error(f"Error in compare_with_peers: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/student/{user_id}/comparison")
async def get_peer_comparison(
    user_id: int,
    class_id: Optional[int] = Query(None, description="Class ID for comparison")
):
    """
    So sánh với peers (GET method)
    """
    try:
        result = await analytics_service.compare_with_peers(user_id, class_id)
        if "message" in result:
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except Exception as e:
        logger.error(f"Error in get_peer_comparison: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 6. STUDY RECOMMENDATIONS
# ========================================

@router.get("/student/{user_id}/recommendations", response_model=StudyRecommendation)
async def get_recommendations(user_id: int):
    """
    Nhận gợi ý học tập cá nhân hóa
    """
    try:
        result = await analytics_service.generate_recommendations(user_id)
        return result
    except Exception as e:
        logger.error(f"Error in get_recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 7. PROGRESS REPORT
# ========================================

@router.get("/student/{user_id}/progress", response_model=ProgressReport)
async def get_progress_report(
    user_id: int,
    days: int = Query(30, description="Number of days to analyze")
):
    """
    Báo cáo tiến độ học tập trong khoảng thời gian
    """
    try:
        result = await analytics_service.generate_progress_report(user_id, days)
        return result
    except Exception as e:
        logger.error(f"Error in get_progress_report: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 8. FULL DASHBOARD
# ========================================

@router.get("/student/{user_id}/dashboard")
async def get_student_dashboard(user_id: int):
    """
    Lấy dashboard đầy đủ cho học sinh
    Bao gồm tất cả phân tích và insights
    """
    try:
        result = await analytics_service.get_student_dashboard(user_id)
        return result
    except Exception as e:
        logger.error(f"Error in get_student_dashboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 9. CLASS ANALYTICS (For Teachers)
# ========================================

@router.get("/class/{class_id}/analytics", response_model=ClassAnalytics)
async def get_class_analytics(class_id: int):
    """
    Phân tích tổng quan lớp học (dành cho giáo viên)
    """
    try:
        result = await analytics_service.get_class_analytics(class_id)
        if "message" in result:
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except Exception as e:
        logger.error(f"Error in get_class_analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 10. CUSTOM ANALYTICS
# ========================================

@router.post("/custom-analysis")
async def custom_analysis(request: AnalyticsRequest):
    """
    Phân tích tùy chỉnh theo yêu cầu
    """
    try:
        # You can implement custom analysis logic here
        # based on specific requirements
        
        results = {}
        
        # Get overview
        overview = await analytics_service.get_student_overview(request.user_id)
        results["overview"] = overview
        
        # Filter by subject if provided
        if request.subject:
            prediction = await analytics_service.predict_next_score(
                request.user_id, 
                request.subject
            )
            results["subject_prediction"] = prediction
        
        # Get recent progress for specified period
        progress = await analytics_service.generate_progress_report(
            request.user_id,
            request.period_days
        )
        results["progress"] = progress
        
        return results
    except Exception as e:
        logger.error(f"Error in custom_analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# 11. HEALTH CHECK
# ========================================

@router.get("/health")
async def health_check():
    """
    Kiểm tra kết nối database và service status
    """
    try:
        # Test database connection
        analytics_service.connect()
        analytics_service.disconnect()
        
        return {
            "status": "healthy",
            "service": "Analytics API",
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "service": "Analytics API",
            "database": "disconnected",
            "error": str(e)
        }

# ========================================
# 12. STATISTICS ENDPOINTS
# ========================================

@router.get("/stats/top-students")
async def get_top_students(
    limit: int = Query(10, description="Number of top students to return"),
    class_id: Optional[int] = Query(None, description="Filter by class")
):
    """
    Lấy danh sách học sinh xuất sắc nhất
    """
    try:
        # Implementation for getting top students
        # You would need to add this method to analytics_service
        pass
    except Exception as e:
        logger.error(f"Error in get_top_students: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats/subject-performance")
async def get_subject_statistics(
    subject: str = Query(..., description="Subject to analyze")
):
    """
    Thống kê hiệu suất theo môn học
    """
    try:
        # Implementation for subject statistics
        # You would need to add this method to analytics_service
        pass
    except Exception as e:
        logger.error(f"Error in get_subject_statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========================================
# STARTUP EVENT
# ========================================

@router.on_event("startup")
async def startup_event():
    """
    Initialize analytics service on startup
    """
    try:
        analytics_service.connect()
        logger.info("Analytics service initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize analytics service: {e}")

@router.on_event("shutdown")
async def shutdown_event():
    """
    Cleanup on shutdown
    """
    try:
        analytics_service.disconnect()
        logger.info("Analytics service shutdown successfully")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")