# quiz_server/services/analytics_service.py

import pyodbc
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AnalyticsService:
    """
    Service xử lý tất cả logic phân tích học tập
    """
    
    def __init__(self):
        # Connection string cho SQL Server
        self.connection_string = (
            "Driver={ODBC Driver 17 for SQL Server};"
            "Server=localhost;"
            "Database=QuizApp2;"
            "UID=sa;"
            "PWD=Password.1;"
            "TrustServerCertificate=yes;"
        )
        self.conn = None
        
    def connect(self):
        """Kết nối database"""
        try:
            if not self.conn:
                self.conn = pyodbc.connect(self.connection_string)
                logger.info("Connected to SQL Server successfully")
            return True
        except pyodbc.Error as e:
            # Thử với SQL Server driver nếu Driver 17 không có
            try:
                alt_conn_str = self.connection_string.replace(
                    "ODBC Driver 17 for SQL Server", "SQL Server"
                )
                self.conn = pyodbc.connect(alt_conn_str)
                logger.info("Connected with SQL Server driver")
                return True
            except:
                logger.error(f"Database connection failed: {e}")
                return False
    
    def disconnect(self):
        """Ngắt kết nối"""
        if self.conn:
            self.conn.close()
            self.conn = None
            
    def __enter__(self):
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
    
    # ========================================
    # 1. STUDENT OVERVIEW
    # ========================================
    
    async def get_student_overview(self, user_id: int) -> Dict:
        """Lấy thông tin tổng quan của học sinh"""
        if not self.connect():
            raise Exception("Cannot connect to database")
            
        query = """
        SELECT 
            u.FullName,
            COUNT(DISTINCT er.ExamId) as TotalExams,
            AVG(er.Score) as AvgScore,
            MAX(er.Score) as MaxScore,
            MIN(er.Score) as MinScore,
            STDEV(er.Score) as ScoreStdev,
            MAX(er.CompletedDate) as LastExamDate
        FROM Users u
        LEFT JOIN ExamResults er ON u.UserId = er.UserId
        WHERE u.UserId = ?
        GROUP BY u.UserId, u.FullName
        """
        
        cursor = self.conn.cursor()
        cursor.execute(query, user_id)
        row = cursor.fetchone()
        
        if not row:
            return {"message": "User not found"}
            
        # Get recent scores
        recent_query = """
        SELECT TOP 5 er.Score 
        FROM ExamResults er 
        WHERE er.UserId = ? 
        ORDER BY er.CompletedDate DESC
        """
        cursor.execute(recent_query, user_id)
        recent_scores = [r[0] for r in cursor.fetchall()]
        
        # Get subjects and topics
        subject_query = """
        SELECT DISTINCT e.Subject, e.Topic
        FROM ExamResults er
        JOIN Exams e ON er.ExamId = e.ExamId
        WHERE er.UserId = ? 
        AND (e.Subject IS NOT NULL OR e.Topic IS NOT NULL)
        """
        cursor.execute(subject_query, user_id)
        subjects_topics = cursor.fetchall()
        
        subjects = list(set([s[0] for s in subjects_topics if s[0]]))
        topics = list(set([s[1] for s in subjects_topics if s[1]]))
        
        avg_score = row[2] or 0
        
        result = {
            "student_name": row[0],
            "total_exams": row[1] or 0,
            "average_score": round(avg_score, 2),
            "highest_score": row[3] or 0,
            "lowest_score": row[4] or 0,
            "recent_scores": recent_scores,
            "score_stability": round(row[5] or 0, 2),
            "last_exam_date": row[6].strftime('%Y-%m-%d') if row[6] else None,
            "subjects_studied": subjects,
            "topics_covered": topics,
            "grade": self._calculate_grade(avg_score),
            "trend": self._calculate_trend(recent_scores)
        }
        
        cursor.close()
        return result
    
    # ========================================
    # 2. SUBJECT & TOPIC ANALYSIS
    # ========================================
    
    async def analyze_by_subject(self, user_id: int) -> List[Dict]:
        """Phân tích theo môn học"""
        if not self.connect():
            raise Exception("Cannot connect to database")
            
        query = """
        SELECT 
            e.Subject,
            COUNT(er.ExamResultId) as ExamCount,
            AVG(er.Score) as AvgScore,
            MAX(er.Score) as MaxScore,
            MIN(er.Score) as MinScore
        FROM ExamResults er
        JOIN Exams e ON er.ExamId = e.ExamId
        WHERE er.UserId = ? AND e.Subject IS NOT NULL
        GROUP BY e.Subject
        ORDER BY AVG(er.Score) DESC
        """
        
        df = pd.read_sql(query, self.conn, params=[user_id])
        
        results = []
        for _, row in df.iterrows():
            results.append({
                "subject": row['Subject'],
                "exam_count": int(row['ExamCount']),
                "average_score": round(row['AvgScore'], 2),
                "max_score": row['MaxScore'],
                "min_score": row['MinScore'],
                "performance_level": self._get_performance_level(row['AvgScore'])
            })
            
        return results
    
    async def analyze_by_topic(self, user_id: int) -> List[Dict]:
        """Phân tích theo chủ đề"""
        if not self.connect():
            raise Exception("Cannot connect to database")
            
        query = """
        SELECT 
            e.Topic,
            e.Subject,
            COUNT(er.ExamResultId) as Attempts,
            AVG(er.Score) as AvgScore,
            MAX(er.CompletedDate) as LastAttempt
        FROM ExamResults er
        JOIN Exams e ON er.ExamId = e.ExamId
        WHERE er.UserId = ? AND e.Topic IS NOT NULL
        GROUP BY e.Topic, e.Subject
        ORDER BY AVG(er.Score) DESC
        """
        
        df = pd.read_sql(query, self.conn, params=[user_id])
        
        results = []
        for _, row in df.iterrows():
            accuracy = row['AvgScore']
            results.append({
                "topic": row['Topic'],
                "subject": row['Subject'],
                "accuracy_rate": round(accuracy, 2),
                "total_attempts": int(row['Attempts']),
                "mastery_status": self._get_mastery_status(accuracy, row['Attempts'])
            })
            
        return results
    
    # ========================================
    # 3. STRENGTHS & WEAKNESSES
    # ========================================
    
    async def identify_strengths_weaknesses(self, user_id: int) -> Dict:
        """Xác định điểm mạnh và điểm yếu"""
        if not self.connect():
            raise Exception("Cannot connect to database")
            
        query = """
        SELECT 
            COALESCE(e.Subject, 'General') + ' - ' + COALESCE(e.Topic, 'All') as Area,
            AVG(er.Score) as AvgScore,
            COUNT(*) as Attempts,
            MAX(er.Score) as BestScore,
            MIN(er.Score) as WorstScore,
            MAX(er.CompletedDate) as LastAttempt
        FROM ExamResults er
        JOIN Exams e ON er.ExamId = e.ExamId
        WHERE er.UserId = ?
        GROUP BY e.Subject, e.Topic
        """
        
        df = pd.read_sql(query, self.conn, params=[user_id])
        
        if df.empty:
            return {"message": "No data available"}
        
        strengths = []
        weaknesses = []
        needs_improvement = []
        
        for _, row in df.iterrows():
            score = row['AvgScore']
            days_since = (datetime.now() - row['LastAttempt']).days if row['LastAttempt'] else 0
            
            item = {
                "area": row['Area'],
                "score": round(score, 2),
                "attempts": int(row['Attempts']),
                "assessment": self._get_assessment(score)
            }
            
            if score >= 75:
                item["best_score"] = row['BestScore']
                strengths.append(item)
            elif score < 60:
                item["priority"] = "High" if days_since > 14 else "Medium"
                item["suggestion"] = self._get_improvement_suggestion(score, row['Attempts'])
                weaknesses.append(item)
            else:
                needs_improvement.append(item)
        
        return {
            "strengths": strengths[:5],
            "weaknesses": weaknesses[:5],
            "needs_improvement": needs_improvement[:3]
        }
    
    # ========================================
    # 4. SCORE PREDICTION
    # ========================================
    
    async def predict_next_score(self, user_id: int, subject: Optional[str] = None) -> Dict:
        """Dự đoán điểm số tiếp theo"""
        if not self.connect():
            raise Exception("Cannot connect to database")
            
        query = """
        SELECT er.Score, er.CompletedDate
        FROM ExamResults er
        JOIN Exams e ON er.ExamId = e.ExamId
        WHERE er.UserId = ?
        """
        params = [user_id]
        
        if subject:
            query += " AND e.Subject = ?"
            params.append(subject)
            
        query += " ORDER BY er.CompletedDate DESC"
        
        df = pd.read_sql(query, self.conn, params=params)
        
        if len(df) < 2:
            return {"message": "Need at least 2 exams for prediction"}
        
        scores = df['Score'].values
        
        # Weighted Moving Average
        weights = np.array([0.4, 0.3, 0.2, 0.1])[:len(scores[:4])]
        weights = weights / weights.sum()
        
        recent_scores = scores[:len(weights)]
        predicted_score = np.sum(recent_scores * weights)
        
        # Trend adjustment
        if len(scores) >= 3:
            recent_avg = scores[:3].mean()
            older_avg = scores[3:6].mean() if len(scores) >= 6 else scores[3:].mean()
            if older_avg > 0:
                trend_factor = (recent_avg - older_avg) / older_avg * 0.1
                predicted_score *= (1 + trend_factor)
        
        predicted_score = max(0, min(100, predicted_score))
        
        # Calculate confidence
        stability = df['Score'].std()
        confidence = max(40, min(90, 100 - stability))
        
        return {
            "predicted_score": round(predicted_score, 1),
            "confidence": round(confidence, 0),
            "trend": self._calculate_trend(scores[:5].tolist()),
            "based_on_exams": len(df),
            "advice": self._get_prediction_advice(predicted_score, scores.mean()),
            "current_average": round(scores.mean(), 2)
        }
    
    # ========================================
    # 5. PEER COMPARISON
    # ========================================
    
    async def compare_with_peers(self, user_id: int, class_id: Optional[int] = None) -> Dict:
        """So sánh với các bạn trong lớp"""
        if not self.connect():
            raise Exception("Cannot connect to database")
            
        if class_id:
            query = """
            SELECT 
                u.UserId, u.FullName,
                COUNT(DISTINCT er.ExamId) as TotalExams,
                AVG(er.Score) as AvgScore,
                STDEV(er.Score) as ScoreStd
            FROM ClassMembers cm
            JOIN Users u ON cm.UserId = u.UserId
            LEFT JOIN ExamResults er ON u.UserId = er.UserId
            WHERE cm.ClassId = ?
            GROUP BY u.UserId, u.FullName
            HAVING COUNT(er.ExamId) > 0
            """
            params = [class_id]
        else:
            query = """
            SELECT 
                u.UserId, u.FullName,
                COUNT(DISTINCT er.ExamId) as TotalExams,
                AVG(er.Score) as AvgScore,
                STDEV(er.Score) as ScoreStd
            FROM Users u
            LEFT JOIN ExamResults er ON u.UserId = er.UserId
            GROUP BY u.UserId, u.FullName
            HAVING COUNT(er.ExamId) > 0
            """
            params = []
        
        df = pd.read_sql(query, self.conn, params=params)
        
        if df.empty or len(df) < 2:
            return {"message": "Not enough data for comparison"}
        
        # Calculate rankings
        df['Rank'] = df['AvgScore'].rank(ascending=False, method='min')
        df['Percentile'] = df['AvgScore'].rank(pct=True) * 100
        
        user_data = df[df['UserId'] == user_id]
        if user_data.empty:
            return {"message": "User data not found"}
        
        user_row = user_data.iloc[0]
        class_avg = df['AvgScore'].mean()
        
        # Get top performers
        top_performers = []
        for _, row in df.nlargest(5, 'AvgScore').iterrows():
            top_performers.append({
                "name": row['FullName'] + (" (You)" if row['UserId'] == user_id else ""),
                "score": round(row['AvgScore'], 1)
            })
        
        return {
            "student_name": user_row['FullName'],
            "rank": f"{int(user_row['Rank'])}/{len(df)}",
            "percentile": round(user_row['Percentile'], 1),
            "classification": self._get_classification(user_row['Percentile']),
            "your_average": round(user_row['AvgScore'], 1),
            "class_average": round(class_avg, 1),
            "difference_from_avg": round(user_row['AvgScore'] - class_avg, 1),
            "total_exams": int(user_row['TotalExams']),
            "consistency": "Stable" if user_row['ScoreStd'] < 15 else "Variable",
            "top_performers": top_performers
        }
    
    # ========================================
    # 6. STUDY RECOMMENDATIONS
    # ========================================
    
    async def generate_recommendations(self, user_id: int) -> Dict:
        """Tạo gợi ý học tập"""
        overview = await self.get_student_overview(user_id)
        sw = await self.identify_strengths_weaknesses(user_id)
        
        recommendations = {
            "immediate_actions": [],
            "weekly_goals": [],
            "monthly_targets": [],
            "study_tips": [],
            "priority_topics": []
        }
        
        # Immediate actions based on weaknesses
        if sw.get('weaknesses'):
            for w in sw['weaknesses'][:3]:
                recommendations['immediate_actions'].append({
                    "action": f"Review {w['area']}",
                    "reason": f"Current score: {w['score']}%",
                    "target": "Improve to 65%+ in 2 weeks"
                })
        
        # Weekly goals based on performance
        avg_score = overview.get('average_score', 0)
        if avg_score < 60:
            recommendations['weekly_goals'] = [
                "Complete at least 3 practice exams",
                "Study 2 hours daily",
                "Review incorrect answers"
            ]
        elif avg_score < 75:
            recommendations['weekly_goals'] = [
                "Complete 2 challenging exams",
                "Focus on weak topics",
                "Maintain 70%+ scores"
            ]
        else:
            recommendations['weekly_goals'] = [
                "Try advanced questions",
                "Help peers with studies",
                "Maintain excellence"
            ]
        
        # Monthly targets
        recommendations['monthly_targets'] = [
            f"Raise average from {avg_score}% to {min(avg_score + 10, 90)}%",
            "Master all weak topics",
            "Achieve consistency < 10%"
        ]
        
        # Study tips
        tips = [
            "Use Pomodoro technique: 25min study, 5min break",
            "Create summary notes for each topic",
            "Practice daily for consistency"
        ]
        
        if overview.get('score_stability', 0) > 15:
            tips.append("Focus on consistent study routine")
        
        if overview.get('trend') == 'declining':
            tips.append("Review study methods - scores trending down")
        
        recommendations['study_tips'] = tips
        
        # Priority topics from weaknesses
        if sw.get('weaknesses'):
            recommendations['priority_topics'] = [
                {"topic": w['area'], "current_score": w['score'], "priority": w.get('priority', 'Medium')}
                for w in sw['weaknesses'][:3]
            ]
        
        return recommendations
    
    # ========================================
    # 7. PROGRESS REPORT
    # ========================================
    
    async def generate_progress_report(self, user_id: int, period_days: int = 30) -> Dict:
        """Tạo báo cáo tiến độ"""
        if not self.connect():
            raise Exception("Cannot connect to database")
            
        cutoff_date = datetime.now() - timedelta(days=period_days)
        
        query = """
        SELECT er.Score, er.CompletedDate, e.ExamName
        FROM ExamResults er
        JOIN Exams e ON er.ExamId = e.ExamId
        WHERE er.UserId = ? AND er.CompletedDate >= ?
        ORDER BY er.CompletedDate DESC
        """
        
        df_recent = pd.read_sql(query, self.conn, params=[user_id, cutoff_date])
        
        # Get previous period data
        prev_cutoff = cutoff_date - timedelta(days=period_days)
        df_previous = pd.read_sql(query, self.conn, params=[user_id, prev_cutoff])
        df_previous = df_previous[df_previous['CompletedDate'] < cutoff_date]
        
        report = {
            "period": f"Last {period_days} days",
            "report_date": datetime.now().strftime('%Y-%m-%d'),
            "summary": {},
            "improvements": [],
            "concerns": [],
            "achievements": []
        }
        
        if not df_recent.empty:
            current_avg = df_recent['Score'].mean()
            
            report['summary'] = {
                "exams_completed": len(df_recent),
                "average_score": round(current_avg, 1),
                "best_score": df_recent['Score'].max(),
                "worst_score": df_recent['Score'].min()
            }
            
            # Compare with previous period
            if not df_previous.empty:
                prev_avg = df_previous['Score'].mean()
                score_change = current_avg - prev_avg
                
                if score_change > 5:
                    report['improvements'].append(f"Score improved by {score_change:.1f}%")
                elif score_change < -5:
                    report['concerns'].append(f"Score declined by {abs(score_change):.1f}%")
            
            # Achievements
            if df_recent['Score'].max() >= 90:
                report['achievements'].append("Achieved excellent score (90%+)")
            
            if len(df_recent) >= 5:
                report['achievements'].append(f"Completed {len(df_recent)} exams")
            
            # Concerns
            if df_recent['Score'].min() < 50:
                report['concerns'].append("Some scores below 50%")
            
            # Visual trend
            if len(df_recent) >= 3:
                scores = df_recent['Score'].values
                report['trend_visual'] = self._create_trend_visual(scores)
        
        return report
    
    # ========================================
    # 8. FULL DASHBOARD
    # ========================================
    
    async def get_student_dashboard(self, user_id: int) -> Dict:
        """Lấy dashboard đầy đủ cho học sinh"""
        try:
            dashboard = {
                "overview": await self.get_student_overview(user_id),
                "subject_analysis": await self.analyze_by_subject(user_id),
                "topic_analysis": await self.analyze_by_topic(user_id),
                "strengths_weaknesses": await self.identify_strengths_weaknesses(user_id),
                "prediction": await self.predict_next_score(user_id),
                "peer_comparison": None,  # Optional - call separately if needed
                "recommendations": await self.generate_recommendations(user_id),
                "recent_progress": await self.generate_progress_report(user_id)
            }
            
            return dashboard
        except Exception as e:
            logger.error(f"Error generating dashboard: {e}")
            raise
    
    # ========================================
    # 9. CLASS ANALYTICS (For Teachers)
    # ========================================
    
    async def get_class_analytics(self, class_id: int) -> Dict:
        """Phân tích cho giáo viên về cả lớp"""
        if not self.connect():
            raise Exception("Cannot connect to database")
            
        # Get class info
        class_query = """
        SELECT c.ClassName
        FROM Classes c
        WHERE c.ClassId = ?
        """
        cursor = self.conn.cursor()
        cursor.execute(class_query, class_id)
        class_info = cursor.fetchone()
        
        if not class_info:
            return {"message": "Class not found"}
        
        # Get students performance
        query = """
        SELECT 
            u.UserId, u.FullName,
            COUNT(DISTINCT er.ExamId) as TotalExams,
            AVG(er.Score) as AvgScore,
            MAX(er.Score) as MaxScore,
            MIN(er.Score) as MinScore
        FROM ClassMembers cm
        JOIN Users u ON cm.UserId = u.UserId
        LEFT JOIN ExamResults er ON u.UserId = er.UserId
        WHERE cm.ClassId = ?
        GROUP BY u.UserId, u.FullName
        """
        
        df = pd.read_sql(query, self.conn, params=[class_id])
        
        if df.empty:
            return {"message": "No student data available"}
        
        # Calculate statistics
        scores = df['AvgScore'].dropna()
        
        # Get top performers and struggling students
        top_performers = []
        needs_attention = []
        
        for _, row in df.nlargest(5, 'AvgScore').iterrows():
            if not pd.isna(row['AvgScore']):
                top_performers.append({
                    "name": row['FullName'],
                    "average": round(row['AvgScore'], 1),
                    "exams": int(row['TotalExams'])
                })
        
        for _, row in df.iterrows():
            if not pd.isna(row['AvgScore']) and row['AvgScore'] < 60:
                needs_attention.append({
                    "name": row['FullName'],
                    "average": round(row['AvgScore'], 1),
                    "exams": int(row['TotalExams'])
                })
        
        # Score distribution
        distribution = {
            "excellent": len(df[df['AvgScore'] >= 80]),
            "good": len(df[(df['AvgScore'] >= 65) & (df['AvgScore'] < 80)]),
            "average": len(df[(df['AvgScore'] >= 50) & (df['AvgScore'] < 65)]),
            "needs_improvement": len(df[df['AvgScore'] < 50])
        }
        
        return {
            "class_id": class_id,
            "class_name": class_info[0],
            "total_students": len(df),
            "class_average": round(scores.mean(), 1) if not scores.empty else 0,
            "class_median": round(scores.median(), 1) if not scores.empty else 0,
            "std_deviation": round(scores.std(), 1) if not scores.empty else 0,
            "top_performers": top_performers,
            "needs_attention": needs_attention,
            "distribution": distribution
        }
    
    # ========================================
    # HELPER METHODS
    # ========================================
    
    def _calculate_grade(self, score: float) -> str:
        if score >= 90: return "A"
        elif score >= 80: return "B"
        elif score >= 70: return "C"
        elif score >= 60: return "D"
        else: return "F"
    
    def _get_performance_level(self, score: float) -> str:
        if score >= 80: return "Excellent"
        elif score >= 65: return "Good"
        elif score >= 50: return "Average"
        else: return "Needs Improvement"
    
    def _get_mastery_status(self, score: float, attempts: int) -> str:
        if attempts >= 3 and score >= 70:
            return "Mastered"
        elif attempts >= 2 and score >= 50:
            return "Progressing"
        else:
            return "Needs Practice"
    
    def _get_assessment(self, score: float) -> str:
        if score >= 75: return "Strong ✓"
        elif score >= 60: return "Average"
        else: return "Weak ⚠"
    
    def _get_improvement_suggestion(self, score: float, attempts: int) -> str:
        if attempts < 3:
            return f"Practice {3 - attempts} more exams"
        elif score < 40:
            return "Review fundamentals"
        else:
            return "Focus on weak areas"
    
    def _calculate_trend(self, scores: List[float]) -> str:
        if len(scores) < 3:
            return "insufficient_data"
        
        recent = np.mean(scores[:3]) if len(scores) >= 3 else np.mean(scores)
        older = np.mean(scores[3:6]) if len(scores) >= 6 else np.mean(scores[-3:])
        
        diff = recent - older
        if diff > 5: return "improving"
        elif diff < -5: return "declining"
        else: return "stable"
    
    def _get_prediction_advice(self, predicted: float, current: float) -> str:
        if predicted > current + 5:
            return "Great trend! Keep up the good work"
        elif predicted < current - 5:
            return "Need to adjust study methods"
        else:
            return "Stable performance. Focus on weak areas"
    
    def _get_classification(self, percentile: float) -> str:
        if percentile >= 90: return "Outstanding (Top 10%) 🏆"
        elif percentile >= 75: return "Excellent (Top 25%) ⭐"
        elif percentile >= 50: return "Above Average 👍"
        else: return "Keep Improving 💪"
    
    def _create_trend_visual(self, scores: np.array) -> str:
        # Create text-based visualization
        normalized = (scores / 10).astype(int)
        visual = "Trend: "
        for i, score in enumerate(normalized[:10]):  # Max 10 points
            visual += "▁▂▃▄▅▆▇█"[min(score, 7)]
            if i < len(normalized) - 1:
                visual += "→"
        return visual

# Create singleton instance
analytics_service = AnalyticsService()