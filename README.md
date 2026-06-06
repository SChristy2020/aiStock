# AI Stock

AI Stock 是一個台股資訊展示專案，包含：

- `frontend`: Vue 3 + Vite 前端介面
- `backend`: Python FastAPI 後端 API

## 專案結構

```text
aiStock/
├─ backend/
│  ├─ app/
│  │  └─ main.py
│  ├─ requirements.txt
│  └─ .venv/
├─ frontend/
│  ├─ src/
│  ├─ package.json
│  └─ vite.config.js
└─ README.md
```

## 環境需求

- Node.js
- npm
- Python 3.11 或相容版本

## 首次安裝

### 1. 安裝後端依賴

```powershell
cd C:\webprojects\aiStock\backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. 安裝前端依賴

```powershell
cd C:\webprojects\aiStock\frontend
npm install
```

## 手動啟動專案

請開兩個 PowerShell 終端機，分別啟動後端與前端。

### 終端機 1：啟動後端

```powershell
cd C:\webprojects\aiStock\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

後端啟動成功後，會看到類似：

```text
Uvicorn running on http://127.0.0.1:8000
```

可以用這個網址確認後端狀態：

```text
http://127.0.0.1:8000/health
```

正常會回傳：

```json
{"status":"ok"}
```

### 終端機 2：啟動前端

```powershell
cd C:\webprojects\aiStock\frontend
npm run dev -- --port 5173
```

前端啟動成功後，打開瀏覽器進入：

```text
http://127.0.0.1:5173/
```

前端已在 `frontend/vite.config.js` 設定 proxy，會把 `/api` 請求轉到後端：

```text
http://127.0.0.1:8000
```

## 停止服務

在各自啟動服務的終端機按：

```text
Ctrl + C
```

## 常見問題

### Port 已被占用

如果看到 `address already in use` 或類似訊息，代表服務可能已經在背景執行。

可以查詢 port 使用狀態：

```powershell
netstat -ano | findstr :8000
netstat -ano | findstr :5173
```

找到 PID 後可以停止指定程序：

```powershell
Stop-Process -Id <PID>
```

### 前端無法連到 API

請確認後端已啟動，並且以下網址可以正常回應：

```text
http://127.0.0.1:8000/health
```

### 即時行情顯示備援資料

後端會嘗試抓取 TWSE / Yahoo Finance 資料。如果外部資料源暫時無法連線，畫面可能會顯示備援資料；這不代表前後端服務啟動失敗。

## 建置前端

如果要確認前端是否可以正常打包：

```powershell
cd C:\webprojects\aiStock\frontend
npm run build
```
