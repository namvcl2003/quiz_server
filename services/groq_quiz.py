# services/groq_quiz.py
import json
from fastapi import HTTPException
from groq import Groq


class GroqQuizGenerator:
    """
    Dịch vụ sinh câu hỏi trắc nghiệm từ Groq AI.
    """

    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)

    def generate_questions(self, subject: str, topic: str, n: int):
        """
        Sinh n câu hỏi trắc nghiệm về subject - topic.
        Trả về list[dict] gồm content và answers.
        """
        prompt = f"""
Tạo {n} câu hỏi trắc nghiệm về {subject} - {topic}.
Trả về JSON thuần:
[
  {{
    "content": "Câu hỏi?",
    "answers": [
      {{"content": "A", "isCorrect": false}},
      {{"content": "B", "isCorrect": true}},
      {{"content": "C", "isCorrect": false}},
      {{"content": "D", "isCorrect": false}}
    ]
  }}
]
"""

        try:
            res = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "Return only JSON"},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.6,
                max_tokens=5000,
            )
            text = res.choices[0].message.content.strip()

            # Bỏ khung code nếu có ```json ... ```
            if "```" in text:
                parts = text.split("```")
                text = parts[1] if len(parts) > 1 else text
                if text.lstrip().startswith("json"):
                    text = text.lstrip()[4:].strip()

            data = json.loads(text)
            if not isinstance(data, list):
                raise ValueError("Kết quả AI không phải là danh sách câu hỏi.")
            return data

        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Lỗi khi gọi Groq: {e}")