# routers/generator.py
from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
import requests

from models.quiz_models import ExamRequest
from services.groq_quiz import GroqQuizGenerator

API_BASE_URL = "http://localhost:5011/api"  # URL API ASP.NET
GROQ_API_KEY = "GROKKEY"

router = APIRouter(prefix="/quiz", tags=["Quiz Generator"])


# ==========================================================
# API Client tương tác với ASP.NET
# ==========================================================
class QuizAPIClient:
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url
        self.headers = {"Content-Type": "application/json"}

    def create_exam(self, name, description, duration, user_id, pass_exam=None):
        """
        Gọi API ASP.NET để tạo bài kiểm tra
        """
        payload = {
            "examName": name,
            "description": description,
            "duration": duration,
            "createdDate": datetime.utcnow().isoformat(),
            "userCreate": user_id,
            "passExam": pass_exam,
            "startTime": datetime.utcnow().isoformat(),
            "endTime": (datetime.utcnow() + timedelta(minutes=duration)).isoformat(),
        }
        r = requests.post(f"{self.base_url}/Exam/createExam",
                          headers=self.headers, json=payload)
        if r.status_code in [200, 201]:
            return r.json().get("examId")
        raise HTTPException(status_code=500, detail=f"Lỗi tạo Exam: {r.text}")

    def add_question(self, exam_id, content, answers):
        """
        Gọi API ASP.NET để thêm câu hỏi vào bài kiểm tra
        """
        data = {
            "examId": exam_id,
            "content": content,
            "questionType": "SingleChoice",
            "answers": answers,
        }
        r = requests.post(f"{self.base_url}/Question/addQuestion",
                          headers=self.headers, json=data)
        return r.status_code in [200, 201]


# ==========================================================
# Endpoint: Sinh đề thi và lưu vào hệ thống
# ==========================================================
@router.post("/generate")
def generate_exam(req: ExamRequest):
    # Validate số câu hỏi
    if not (1 <= req.num_questions <= 40):
        raise HTTPException(status_code=400, detail="Số câu hỏi phải nằm trong khoảng 1-40.")

    api = QuizAPIClient()
    ai = GroqQuizGenerator(api_key=GROQ_API_KEY)

    # 1️⃣ Tạo Exam trong hệ thống ASP.NET
    exam_id = api.create_exam(
        name=req.exam_name,
        description=req.description,
        duration=req.duration,
        user_id=req.user_create,
        pass_exam=req.pass_exam,
    )

    # 2️⃣ Gọi AI sinh danh sách câu hỏi
    questions = ai.generate_questions(req.subject, req.topic, req.num_questions)

    if not isinstance(questions, list):
        raise HTTPException(status_code=500, detail="AI trả về dữ liệu không hợp lệ.")

    # 3️⃣ Gửi từng câu hỏi về ASP.NET
    saved = 0
    for q in questions:
        if isinstance(q, dict):
            answers = q.get("answers", [])
            if len(answers) == 4:
                if api.add_question(exam_id, q.get("content", ""), answers):
                    saved += 1
        else:
            print("⚠️ Cảnh báo: item không phải dict:", q)

    return {
        "exam_id": exam_id,
        "requested_questions": req.num_questions,
        "saved_questions": saved,
    }