import requests
from datetime import datetime, timedelta
from models.quiz_models import ExamRequest
from fastapi import HTTPException

API_BASE_URL = "http://localhost:5011/api"

class QuizAPIClient:
    def __init__(self):
        self.h = {"Content-Type": "application/json"}

    def create_exam(self, req: ExamRequest):
        payload = {
            "examName": req.exam_name,
            "description": req.description,
            "duration": req.duration,
            "createdDate": datetime.utcnow().isoformat(),
            "userCreate": req.user_create,
            "passExam": req.pass_exam,
            "startTime": datetime.utcnow().isoformat(),
            "endTime": (datetime.utcnow() + timedelta(minutes=req.duration)).isoformat(),
        }
        r = requests.post(f"{API_BASE_URL}/Exam/createExam", headers=self.h, json=payload)
        if r.status_code in [200, 201]:
            return r.json().get("examId")
        raise HTTPException(500, f"Lỗi tạo Exam: {r.text}")

    def add_question(self, exam_id, content, answers):
        d = {"examId": exam_id, "content": content, "questionType": "SingleChoice", "answers": answers}
        r = requests.post(f"{API_BASE_URL}/Question/addQuestion", headers=self.h, json=d)
        return r.status_code in [200, 201]