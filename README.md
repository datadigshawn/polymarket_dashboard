# Polymarket Streamlit Cloud Deployment

## 部署步驟

### 1. 建 GitHub repo

```bash
# 在 GitHub 建新 public repo: polymarket_dashboard
# 然後在本地建對應 git（只放 streamlit_app 資料夾）
mkdir ~/tmp/polymarket_dashboard
cd ~/tmp/polymarket_dashboard
git init
cp -r /Users/shawnclaw/autobot/polymarket/streamlit_app/* .
git add .
git commit -m "Initial Polymarket dashboard"
git remote add origin https://github.com/datadigshawn/polymarket_dashboard.git
git branch -M main
git push -u origin main
```

### 2. 首次推送資料

```bash
cd /Users/shawnclaw/autobot/polymarket
python3 streamlit_app/sync_data.py
# → 會建立 release `data-latest` 並上傳 polymarket_snapshot.json
```

### 3. Streamlit Cloud 部署

- 到 https://share.streamlit.io/ 連 GitHub
- New app → select `datadigshawn/polymarket_dashboard`
- Main file path: `app.py`
- 部署 → 獲得 URL 如 `https://polymarket-dashboard.streamlit.app`

### 4. 自動化推送（launchd）

```bash
# 已由 com.polymarket.snapshot 每小時執行 snapshot.py
# 再加一個 plist 讓 sync_data.py 也每小時推送，或在 snapshot.py 結尾自動呼叫
```

## 資料流

```
Mac mini
  ├── com.polymarket.snapshot (每小時 :05)
  │     └── snapshot.py → polymarket.db
  └── sync_data.py (每小時推一次)
        └── polymarket_snapshot.json → GitHub Release

Streamlit Cloud (datadigshawn/polymarket_dashboard)
  └── app.py 每 5 分鐘從 GitHub Release 讀 JSON（st.cache_data TTL=300）
```

## 本地測試

```bash
cd /Users/shawnclaw/autobot/polymarket/streamlit_app
pip install -r requirements.txt
streamlit run app.py
# → http://localhost:8501
```

## 環境變數（Streamlit Cloud Secrets）

在 Streamlit Cloud 的 app settings → Secrets 貼：

```toml
DATA_REPO = "datadigshawn/polymarket_dashboard"
DATA_TAG = "data-latest"
```

（非必需，上述是預設值）

## UI 結構

- **頂部**：BTC / ETH / SOL 三個綜合訊號卡 + 7 天時序圖
- **Top Movers**：過去 7 天機率變動超過 5% 的市場
- **5 個 Tabs**：熱門 / 加密 / 政治 / 運動 / 白名單
