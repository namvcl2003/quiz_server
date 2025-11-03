import aiohttp, asyncio, datetime
from typing import Dict, List
from dataclasses import dataclass

GROQ_API_KEY = "GROKKEY"
BASE_URL = "https://api.groq.com/openai/v1/chat/completions"

API_KEY_GEMINI = "APIKEY" 
client = genai.Client(api_key=API_KEY_GEMINI) 

@dataclass
class Session:
    uid: str
    history: List[Dict]
    last: datetime.datetime

sessions: Dict[str, Session] = {}

class GroqBot:
    def __init__(self):
        self.model = None
        self.models = ["llama-3.1-70b-versatile", "llama-3.1-8b-instant"]
        self.prompt = "Bạn là trợ lý AI cho ứng dụng thi online."

    async def init(self):
        for m in self.models:
            if await self._test(m):
                self.model = m; break

    async def _test(self, model):
        h = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
        p = {"model": model, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 5}
        async with aiohttp.ClientSession() as s:
            async with s.post(BASE_URL, json=p, headers=h) as r:
                return r.status == 200

    async def chat(self, msg, uid, temp=0.7):
        s = sessions.get(uid) or Session(uid, [], datetime.datetime.now())
        sessions[uid] = s
        s.history.append({"role": "user", "content": msg})
        if not self.model:
            return {"response": "AI chưa sẵn sàng", "source": "rule"}
        h = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
        pl = {"model": self.model,
              "messages": [{"role": "system", "content": self.prompt}] + s.history[-5:],
              "max_tokens": 400, "temperature": temp}
        async with aiohttp.ClientSession() as c:
            async with c.post(BASE_URL, json=pl, headers=h) as r:
                if r.status != 200:
                    return {"response": "Lỗi AI", "source": "rule"}
                data = await r.json()
                ans = data["choices"][0]["message"]["content"]
                s.history.append({"role": "assistant", "content": ans})
                return {"response": ans, "source": "groq", "model": self.model}

bot = GroqBot()