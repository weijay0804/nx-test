# NX Stream Service

基於FastAPI的NX VMS影像串流服務，提供簡單的Web介面來查看網路攝影機串流。

## 功能特色

- 🎥 即時影像串流
- 🌐 簡潔的Web介面
- 🔧 動態配置NX VMS伺服器
- 📱 響應式設計
- 🔍 設備資訊查詢
- ⚡ WebRTC支援（如果可用）

## 快速開始

### 安裝依賴

```bash
pdm install
```

### 啟動服務

```bash
pdm run python main.py
```

服務將在 `http://localhost:8000` 啟動

### 使用方法

1. 開啟瀏覽器訪問 `http://localhost:8000`
2. 在「伺服器配置」區域輸入：
   - **伺服器URL**: 你的NX VMS伺服器地址（例如：`https://your-nx-server.com`）
   - **存取Token**: 你的API存取token
3. 點擊「更新配置」
4. 在「設備ID」欄位輸入要查看的攝影機設備ID
5. 點擊「開始串流」開始觀看

## API端點

### 配置相關
- `POST /config` - 更新NX VMS伺服器配置
- `GET /health` - 健康檢查

### 設備相關
- `GET /devices/{device_id}/info` - 獲取設備完整資訊
- `GET /stream/{device_id}` - 串流設備影像

### 前端
- `GET /` - 主要Web界面

## NX VMS API 整合

此服務整合了以下NX VMS REST API：

1. **Media API** (`/rest/v3/devices/{id}/media`) - 獲取設備媒體串流
2. **Media Format API** (`/rest/v3/devices/{id}/mediaformat`) - 獲取媒體格式資訊  
3. **WebRTC API** (`/rest/v3/devices/{id}/webrtc`) - WebRTC連線資訊

## 環境變數（可選）

你也可以通過環境變數預先配置：

```bash
export NX_SERVER_URL="https://your-nx-server.com"
export NX_TOKEN="your-access-token"
```

## 系統需求

- Python 3.11
- FastAPI
- httpx
- websockets
- uvicorn

## 故障排除

### 常見問題

1. **串流無法載入**
   - 檢查NX VMS伺服器URL是否正確
   - 確認Token有效且有存取權限
   - 驗證設備ID是否存在且在線上

2. **配置更新失敗**
   - 確保伺服器URL格式正確（包含http://或https://）
   - 檢查網路連線
   - 驗證Token權限

3. **設備資訊無法獲取**
   - 確認設備ID正確
   - 檢查設備是否在線上
   - 驗證API權限

## 開發模式

以開發模式啟動（自動重載）：

```bash
pdm run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 安全注意事項

- 請確保Token安全，不要在前端暴露
- 建議在生產環境中使用HTTPS
- 考慮實施適當的認證和授權機制