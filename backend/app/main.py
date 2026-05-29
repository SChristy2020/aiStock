from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="AI Stock Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/home")
def home_snapshot():
    return {
        "marketSummary": "今日台股開高走低，電子權值股壓回，但 AI 伺服器、散熱與重電族群仍見資金輪動。",
        "indices": [
            {"label": "加權指數", "value": "22,184.12", "change": "+0.42%"},
            {"label": "櫃買指數", "value": "256.87", "change": "+0.31%"},
            {"label": "成交量", "value": "4,186 億", "change": "+8.4%"},
        ],
    }


@app.post("/api/chat")
def create_chat(request: ChatRequest):
    return {
        "question": request.question,
        "answer": "AI 分析服務已收到問題。後續可串接行情、新聞、財報、技術面與 LLM 回答流程。",
    }
