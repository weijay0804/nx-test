from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
import httpx
import os
from typing import Optional
import asyncio

app = FastAPI(title="NX Stream Service")

# NX VMS 配置 - 這些將由用戶提供
NX_SERVER_URL = ""  # 用戶需要提供
NX_TOKEN = ""       # 用戶需要提供

class NXVMSClient:
    def __init__(self, server_url: str, token: str):
        self.server_url = server_url.rstrip('/')
        self.token = token
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_device_media(self, device_id: str):
        """獲取設備媒體資訊"""
        url = f"{self.server_url}/rest/v3/devices/{device_id}/media"
        headers = {"Authorization": f"Bearer {self.token}"}
        
        try:
            response = await self.client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"NX VMS API error: {str(e)}")
    
    async def get_device_media_format(self, device_id: str):
        """獲取設備媒體格式"""
        url = f"{self.server_url}/rest/v3/devices/{device_id}/mediaformat"
        headers = {"Authorization": f"Bearer {self.token}"}
        
        try:
            response = await self.client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"NX VMS API error: {str(e)}")
    
    async def get_webrtc_info(self, device_id: str):
        """獲取WebRTC連線資訊"""
        url = f"{self.server_url}/rest/v3/devices/{device_id}/webrtc"
        headers = {"Authorization": f"Bearer {self.token}"}
        
        try:
            response = await self.client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"NX VMS API error: {str(e)}")
    
    async def stream_device_media(self, device_id: str):
        """串流設備媒體"""
        url = f"{self.server_url}/rest/v3/devices/{device_id}/media"
        headers = {"Authorization": f"Bearer {self.token}"}
        
        try:
            async with self.client.stream("GET", url, headers=headers) as response:
                response.raise_for_status()
                async for chunk in response.aiter_bytes():
                    yield chunk
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"Stream error: {str(e)}")

# 全域NX客戶端實例
nx_client: Optional[NXVMSClient] = None

@app.on_event("startup")
async def startup_event():
    """應用程式啟動時初始化"""
    global nx_client
    # 這裡可以從環境變數或配置檔讀取
    server_url = os.getenv("NX_SERVER_URL", "")
    token = os.getenv("NX_TOKEN", "")
    
    if server_url and token:
        nx_client = NXVMSClient(server_url, token)

@app.get("/", response_class=HTMLResponse)
async def get_index():
    """提供前端HTML頁面"""
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-TW">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>NX Stream Viewer</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f0f0f0;
            }
            .container {
                background: white;
                border-radius: 8px;
                padding: 20px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            .controls {
                margin-bottom: 20px;
                display: flex;
                gap: 10px;
                align-items: center;
                flex-wrap: wrap;
            }
            input[type="text"] {
                padding: 8px 12px;
                border: 1px solid #ddd;
                border-radius: 4px;
                font-size: 14px;
            }
            button {
                padding: 8px 16px;
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                font-size: 14px;
            }
            button:hover {
                background-color: #0056b3;
            }
            button:disabled {
                background-color: #6c757d;
                cursor: not-allowed;
            }
            .video-container {
                text-align: center;
                background: #000;
                border-radius: 4px;
                min-height: 400px;
                display: flex;
                align-items: center;
                justify-content: center;
                position: relative;
            }
            #videoPlayer {
                max-width: 100%;
                max-height: 600px;
            }
            .status {
                margin-top: 10px;
                padding: 10px;
                border-radius: 4px;
                font-size: 14px;
            }
            .status.info {
                background-color: #d1ecf1;
                color: #0c5460;
                border: 1px solid #bee5eb;
            }
            .status.error {
                background-color: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            .status.success {
                background-color: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            .config-section {
                margin-bottom: 20px;
                padding: 15px;
                background-color: #f8f9fa;
                border-radius: 4px;
            }
            .config-section h3 {
                margin-top: 0;
                color: #495057;
            }
            .config-row {
                display: flex;
                gap: 10px;
                margin-bottom: 10px;
                align-items: center;
                flex-wrap: wrap;
            }
            .config-row label {
                min-width: 120px;
                font-weight: bold;
            }
            .config-row input {
                flex: 1;
                min-width: 200px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>NX Stream Viewer</h1>
            
            <div class="config-section">
                <h3>伺服器配置</h3>
                <div class="config-row">
                    <label>伺服器URL:</label>
                    <input type="text" id="serverUrl" placeholder="https://your-nx-server.com">
                    <button onclick="updateConfig()">更新配置</button>
                </div>
                <div class="config-row">
                    <label>存取Token:</label>
                    <input type="password" id="token" placeholder="your-access-token">
                </div>
            </div>
            
            <div class="controls">
                <label>設備ID:</label>
                <input type="text" id="deviceId" placeholder="輸入設備ID">
                <button onclick="startStream()" id="startBtn">開始串流</button>
                <button onclick="stopStream()" id="stopBtn" disabled>停止串流</button>
                <button onclick="getDeviceInfo()" id="infoBtn">取得設備資訊</button>
            </div>
            
            <div class="video-container">
                <img id="videoPlayer" style="display: none;" alt="影像串流">
                <div id="placeholder">請配置伺服器並輸入設備ID開始串流</div>
            </div>
            
            <div id="status" class="status info">
                就緒 - 請先配置NX VMS伺服器資訊
            </div>
            
            <div id="deviceInfo" style="margin-top: 20px; display: none;">
                <h3>設備資訊</h3>
                <pre id="deviceDetails" style="background: #f8f9fa; padding: 15px; border-radius: 4px; overflow: auto;"></pre>
            </div>
        </div>

        <script>
            let isStreaming = false;
            let currentDeviceId = null;
            
            function updateStatus(message, type = 'info') {
                const statusDiv = document.getElementById('status');
                statusDiv.textContent = message;
                statusDiv.className = `status ${type}`;
            }
            
            function updateConfig() {
                const serverUrl = document.getElementById('serverUrl').value.trim();
                const token = document.getElementById('token').value.trim();
                
                if (!serverUrl || !token) {
                    updateStatus('請輸入完整的伺服器URL和Token', 'error');
                    return;
                }
                
                fetch('/config', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        server_url: serverUrl,
                        token: token
                    })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        updateStatus('配置更新成功', 'success');
                    } else {
                        updateStatus(`配置更新失敗: ${data.error}`, 'error');
                    }
                })
                .catch(error => {
                    updateStatus(`配置更新失敗: ${error.message}`, 'error');
                });
            }
            
            async function getDeviceInfo() {
                const deviceId = document.getElementById('deviceId').value.trim();
                if (!deviceId) {
                    updateStatus('請輸入設備ID', 'error');
                    return;
                }
                
                updateStatus('正在取得設備資訊...', 'info');
                
                try {
                    const response = await fetch(`/devices/${deviceId}/info`);
                    const data = await response.json();
                    
                    if (response.ok) {
                        document.getElementById('deviceDetails').textContent = JSON.stringify(data, null, 2);
                        document.getElementById('deviceInfo').style.display = 'block';
                        updateStatus('設備資訊取得成功', 'success');
                    } else {
                        updateStatus(`取得設備資訊失敗: ${data.detail}`, 'error');
                        document.getElementById('deviceInfo').style.display = 'none';
                    }
                } catch (error) {
                    updateStatus(`取得設備資訊失敗: ${error.message}`, 'error');
                    document.getElementById('deviceInfo').style.display = 'none';
                }
            }
            
            function startStream() {
                const deviceId = document.getElementById('deviceId').value.trim();
                if (!deviceId) {
                    updateStatus('請輸入設備ID', 'error');
                    return;
                }
                
                if (isStreaming) {
                    updateStatus('串流已在進行中', 'info');
                    return;
                }
                
                const videoPlayer = document.getElementById('videoPlayer');
                const placeholder = document.getElementById('placeholder');
                const startBtn = document.getElementById('startBtn');
                const stopBtn = document.getElementById('stopBtn');
                
                videoPlayer.src = `/stream/${deviceId}`;
                videoPlayer.style.display = 'block';
                placeholder.style.display = 'none';
                
                videoPlayer.onload = () => {
                    isStreaming = true;
                    currentDeviceId = deviceId;
                    updateStatus(`正在串流設備 ${deviceId}`, 'success');
                    startBtn.disabled = true;
                    stopBtn.disabled = false;
                };
                
                videoPlayer.onerror = () => {
                    updateStatus('串流載入失敗', 'error');
                    stopStream();
                };
                
                updateStatus('正在連接串流...', 'info');
            }
            
            function stopStream() {
                const videoPlayer = document.getElementById('videoPlayer');
                const placeholder = document.getElementById('placeholder');
                const startBtn = document.getElementById('startBtn');
                const stopBtn = document.getElementById('stopBtn');
                
                videoPlayer.src = '';
                videoPlayer.style.display = 'none';
                placeholder.style.display = 'block';
                placeholder.textContent = '請輸入設備ID開始串流';
                
                isStreaming = false;
                currentDeviceId = null;
                updateStatus('串流已停止', 'info');
                startBtn.disabled = false;
                stopBtn.disabled = true;
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.post("/config")
async def update_config(request: Request):
    """更新NX VMS配置"""
    global nx_client
    
    try:
        config = await request.json()
        server_url = config.get("server_url", "").strip()
        token = config.get("token", "").strip()
        
        if not server_url or not token:
            raise HTTPException(status_code=400, detail="伺服器URL和Token都是必需的")
        
        nx_client = NXVMSClient(server_url, token)
        return {"success": True, "message": "配置更新成功"}
        
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/devices/{device_id}/info")
async def get_device_info(device_id: str):
    """獲取設備完整資訊"""
    if not nx_client:
        raise HTTPException(status_code=400, detail="請先配置NX VMS伺服器")
    
    try:
        media_info = await nx_client.get_device_media(device_id)
        format_info = await nx_client.get_device_media_format(device_id)
        
        try:
            webrtc_info = await nx_client.get_webrtc_info(device_id)
        except:
            webrtc_info = {"error": "WebRTC not supported"}
        
        return {
            "device_id": device_id,
            "media": media_info,
            "format": format_info,
            "webrtc": webrtc_info
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"獲取設備資訊失敗: {str(e)}")

@app.get("/stream/{device_id}")
async def stream_device(device_id: str):
    """串流設備影像"""
    if not nx_client:
        raise HTTPException(status_code=400, detail="請先配置NX VMS伺服器")
    
    try:
        return StreamingResponse(
            nx_client.stream_device_media(device_id),
            media_type="multipart/x-mixed-replace; boundary=frame"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"串流失敗: {str(e)}")

@app.get("/health")
async def health_check():
    """健康檢查端點"""
    return {
        "status": "healthy",
        "nx_configured": nx_client is not None
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)