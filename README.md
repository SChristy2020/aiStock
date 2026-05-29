# 台股 AI 網站

這個專案分成前端與後端：

- `frontend`: Vue 3 + Vite 首頁與 AI 對話入口
- `backend`: Python FastAPI mock API

## 前端啟動

```powershell
cd frontend
npm install
npm run dev
```

## 後端啟動

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

目前首頁先使用靜態高擬真資料，之後可以把 `backend /api/home` 接到真實行情、新聞、財報與技術指標資料源。
