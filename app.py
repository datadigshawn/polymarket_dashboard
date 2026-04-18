"""
🎯 Polymarket Dashboard — Streamlit Cloud
=========================================
資料來源：GitHub Release `data-latest` 的 polymarket_snapshot.json
（Mac mini 每小時自動更新並上傳）
"""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Polymarket Dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

TZ_TW = timezone(timedelta(hours=8))


# ── CSS ────────────────────────────────────────────────
st.markdown("""
<style>
  .stApp { background: #0a1020; color: #e8f1ff; }
  h1 { color: #a855f7 !important; font-size: 32px !important; font-weight: 900 !important; letter-spacing: 1px; }
  h2, h3 { color: #c084fc !important; font-weight: 800 !important; }
  p, div, span, label { color: #e8f1ff; }

  [data-testid="stMetric"] {
    background: linear-gradient(135deg, #1a1a3e 0%, #0d0d28 100%);
    border: 2px solid #3a3a6a;
    border-radius: 12px;
    padding: 14px;
  }
  [data-testid="stMetricValue"] {
    font-family: monospace !important;
    font-size: 28px !important;
    font-weight: 900 !important;
    color: #ffffff !important;
  }
  [data-testid="stMetricLabel"] {
    font-size: 13px !important;
    font-weight: 700 !important;
    color: #c084fc !important;
  }

  .bigcard {
    background: linear-gradient(135deg, #1a1a3e 0%, #0d0d28 100%);
    border: 2px solid #3a3a6a;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
  }

  .signal-bull { color: #10b981 !important; }
  .signal-bear { color: #ef4444 !important; }
  .signal-neutral { color: #f59e0b !important; }

  .badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
  }
  .badge-crypto { background: rgba(251,146,60,0.2); color: #fb923c; border: 1px solid #fb923c; }
  .badge-politics { background: rgba(168,85,247,0.2); color: #a855f7; border: 1px solid #a855f7; }
  .badge-sports { background: rgba(34,197,94,0.2); color: #22c55e; border: 1px solid #22c55e; }
  .badge-macro { background: rgba(96,165,250,0.2); color: #60a5fa; border: 1px solid #60a5fa; }
  .badge-other { background: rgba(100,116,139,0.2); color: #94a3b8; border: 1px solid #64748b; }
  .badge-geopolitics { background: rgba(239,68,68,0.2); color: #ef4444; border: 1px solid #ef4444; }
  .badge-commodity { background: rgba(234,179,8,0.2); color: #eab308; border: 1px solid #eab308; }
  .badge-tech { background: rgba(14,165,233,0.2); color: #0ea5e9; border: 1px solid #0ea5e9; }
</style>
""", unsafe_allow_html=True)


# ── Config ─────────────────────────────────────────────
def _secret(key, default=""):
    try:
        v = st.secrets.get(key)
        if v:
            return v
    except Exception:
        pass
    return os.environ.get(key, default)

DATA_REPO = _secret("DATA_REPO", "datadigshawn/polymarket_dashboard")
DATA_TAG = _secret("DATA_TAG", "data-latest")
DATA_ASSET = "polymarket_snapshot.json"


# ── Data loading ───────────────────────────────────────
@st.cache_data(ttl=300, show_spinner=False)
def load_snapshot() -> dict:
    """Load polymarket snapshot from GitHub Release."""
    url = f"https://github.com/{DATA_REPO}/releases/download/{DATA_TAG}/{DATA_ASSET}"
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Streamlit Polymarket)",
            "Accept": "application/json",
        })
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read())
        return data
    except Exception as e:
        return {"_error": f"direct download failed: {e}"}


# ── Helpers ────────────────────────────────────────────
def _badge(category: str) -> str:
    cat = (category or "other").lower()
    if cat not in ("crypto", "politics", "sports", "macro", "geopolitics", "commodity", "tech"):
        cat = "other"
    label = {
        "crypto": "💰 CRYPTO", "politics": "🏛 POLITICS", "sports": "🏆 SPORTS",
        "macro": "📊 MACRO", "geopolitics": "🌍 GEO", "commodity": "🛢 OIL/GOLD",
        "tech": "🔧 TECH", "other": "OTHER",
    }.get(cat, "OTHER")
    return f'<span class="badge badge-{cat}">{label}</span>'


def _signal_color(composite: float) -> str:
    if composite > 0.15:
        return "signal-bull"
    if composite < -0.15:
        return "signal-bear"
    return "signal-neutral"


def _signal_icon(label: str) -> str:
    return {
        "STRONG BULL": "🚀", "BULL": "📈", "NEUTRAL": "➖",
        "BEAR": "📉", "STRONG BEAR": "💥",
    }.get(label, "—")


# ── Main ───────────────────────────────────────────────
st.title("🎯 Polymarket Dashboard")
st.caption(f"預測市場情報 · 每小時自動更新 · {datetime.now(TZ_TW).strftime('%Y-%m-%d %H:%M')} 台北")

snap = load_snapshot()
if snap.get("_error"):
    st.error(f"⚠️ 資料載入失敗：{snap['_error']}")
    st.info(f"請確認 Mac mini 端已跑過 `sync_data.py` 推送到 `{DATA_REPO}:{DATA_TAG}`")
    st.stop()

gen = snap.get("generated_at", "?")
summary = snap.get("summary", {})

st.success(f"✅ Synced {gen}  ·  快照 {summary.get('snapshots', '?')} 次  ·  市場列數 {summary.get('market_rows', '?')}")

# ─── 頂部：幣種訊號 ───
st.markdown("## 💎 加密貨幣綜合訊號")

latest_sigs = snap.get("latest_signals", [])
if latest_sigs:
    cols = st.columns(len(latest_sigs))
    for col, sig in zip(cols, latest_sigs):
        coin = sig["coin"].upper()
        composite = sig.get("composite", 0)
        label = sig.get("label", "NEUTRAL")
        icon = _signal_icon(label)
        color = _signal_color(composite)
        with col:
            st.markdown(f"""
            <div class="bigcard" style="text-align:center">
              <div style="color:#c084fc;font-size:12px;letter-spacing:2px;">{coin}</div>
              <div style="font-size:40px;margin:8px 0">{icon}</div>
              <div class="{color}" style="font-family:monospace;font-size:24px;font-weight:900">
                {composite:+.3f}
              </div>
              <div class="{color}" style="font-size:14px;font-weight:700;margin-top:4px">{label}</div>
              <div style="color:#88a8c8;font-size:11px;margin-top:8px;font-family:monospace">
                strength {sig.get('strength', 0)*100:.0f}%  ·  {sig.get('market_count', 0)} markets
              </div>
              <div style="color:#88a8c8;font-size:10px;font-family:monospace;margin-top:4px">
                dir {sig.get('dir_bias', 0):+.2f} · range {sig.get('range_bias', 0):+.2f} · a/b {sig.get('ab_bias', 0):+.2f}
              </div>
            </div>""", unsafe_allow_html=True)
else:
    st.info("尚未有訊號資料（等下一輪 snapshot）")

# ─── 訊號時序 ───
signal_history = snap.get("signal_history", {})
if any(signal_history.get(c) for c in ("btc", "eth", "sol")):
    st.markdown("### 📈 訊號時序（過去 7 天）")
    fig = go.Figure()
    colors = {"btc": "#f59e0b", "eth": "#8b5cf6", "sol": "#22c55e"}
    for coin in ("btc", "eth", "sol"):
        hist = signal_history.get(coin, [])
        if not hist:
            continue
        # Sort chronologically
        hist = sorted(hist, key=lambda x: x["snapshot_at"])
        fig.add_trace(go.Scatter(
            x=[h["snapshot_at"] for h in hist],
            y=[h["composite"] for h in hist],
            mode="lines+markers",
            name=coin.upper(),
            line=dict(color=colors[coin], width=2),
            marker=dict(size=5),
        ))
    fig.add_hline(y=0.15, line_dash="dash", line_color="#10b981", annotation_text="BULL")
    fig.add_hline(y=-0.15, line_dash="dash", line_color="#ef4444", annotation_text="BEAR")
    fig.add_hline(y=0, line_color="#64748b")
    fig.update_layout(
        height=380,
        template="plotly_dark",
        paper_bgcolor="#0a1020",
        plot_bgcolor="#0a1020",
        yaxis=dict(title="Composite Score", gridcolor="#1a3450", range=[-1, 1]),
        xaxis=dict(title="", gridcolor="#1a3450"),
        margin=dict(l=0, r=0, t=20, b=0),
        legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

st.markdown("---")

# ─── Top Movers ───
movers = snap.get("top_movers", [])
if movers:
    st.markdown("## 🔥 過去 7 天 Top Movers")
    st.caption("機率波動超過 5% 的市場（依絕對值排序）")
    df_mov = pd.DataFrame([
        {
            "類別": m.get("category", ""),
            "問題": m["question"][:70],
            "起始": f"{m['yes_pct_start']:.0f}%",
            "現在": f"{m['yes_pct_now']:.0f}%",
            "變動": f"{m['delta_pct']:+.1f}%",
        }
        for m in movers[:15]
    ])
    st.dataframe(df_mov, use_container_width=True, hide_index=True)

st.markdown("---")

# ─── Tabs: Markets by category / Whitelist ───
tab_trend, tab_crypto, tab_politics, tab_sports, tab_whitelist = st.tabs([
    "🔥 熱門", "💰 加密", "🏛 政治", "🏆 運動", "⭐ 白名單",
])

all_markets = snap.get("latest_markets", [])


def render_markets(markets: list, limit: int = 30):
    if not markets:
        st.info("此類別尚無市場")
        return
    for m in markets[:limit]:
        yes = (m.get("yes_price") or 0) * 100
        no = (m.get("no_price") or 0) * 100
        vol24 = m.get("volume_24h") or 0
        liq = m.get("liquidity") or 0
        cat = m.get("category", "other")

        bar_color = "#10b981" if yes > 60 else ("#ef4444" if yes < 40 else "#f59e0b")
        st.markdown(f"""
        <div class="bigcard">
          <div style="display:flex;justify-content:space-between;align-items:start;gap:12px">
            <div style="flex:1">
              {_badge(cat)}
              <div style="font-size:14px;font-weight:700;color:#e8f1ff;margin-top:6px;line-height:1.3">
                {m.get('question', '?')}
              </div>
              <div style="font-size:11px;color:#88a8c8;margin-top:4px;font-family:monospace">
                slug: {m.get('slug', '?')}
              </div>
            </div>
            <div style="text-align:right;min-width:140px">
              <div style="color:{bar_color};font-family:monospace;font-size:28px;font-weight:900;line-height:1">
                {yes:.0f}%
              </div>
              <div style="color:#88a8c8;font-size:10px;font-family:monospace;margin-top:4px">
                YES / NO {no:.0f}%
              </div>
            </div>
          </div>
          <div style="margin-top:10px;display:flex;gap:16px;font-size:11px;color:#88a8c8;font-family:monospace">
            <span>vol24: <span style="color:#f59e0b">${vol24:,.0f}</span></span>
            <span>liquidity: <span style="color:#60a5fa">${liq:,.0f}</span></span>
            <span>source: <span style="color:#a855f7">{m.get('source', '?')}</span></span>
          </div>
        </div>""", unsafe_allow_html=True)


with tab_trend:
    st.caption(f"當前快照 top 市場（依 24h 成交量排序），共 {len(all_markets)} 筆")
    render_markets(all_markets, limit=20)

with tab_crypto:
    crypto = [m for m in all_markets if m.get("category") == "crypto"]
    st.caption(f"加密貨幣相關 · {len(crypto)} 筆")
    render_markets(sorted(crypto, key=lambda x: -(x.get("volume_24h") or 0)), limit=20)

with tab_politics:
    pol = [m for m in all_markets if m.get("category") == "politics"]
    st.caption(f"政治議題 · {len(pol)} 筆")
    render_markets(sorted(pol, key=lambda x: -(x.get("volume_24h") or 0)), limit=20)

with tab_sports:
    sp = [m for m in all_markets if m.get("category") == "sports"]
    st.caption(f"運動賽事 · {len(sp)} 筆")
    render_markets(sorted(sp, key=lambda x: -(x.get("volume_24h") or 0)), limit=20)

with tab_whitelist:
    wl_markets = [m for m in all_markets if m.get("source") == "whitelist"]
    whitelist_cfg = snap.get("whitelist", [])

    st.markdown("#### 當前白名單設定")
    if whitelist_cfg:
        df_wl = pd.DataFrame([
            {
                "類型": w.get("type", "market"),
                "Slug": w.get("slug", ""),
                "類別": w.get("category", ""),
                "原因": w.get("reason", ""),
            }
            for w in whitelist_cfg
        ])
        st.dataframe(df_wl, use_container_width=True, hide_index=True)

    st.markdown(f"#### 白名單展開後的市場（{len(wl_markets)} 筆）")
    render_markets(sorted(wl_markets, key=lambda x: -(x.get("volume_24h") or 0)), limit=30)


st.markdown("---")
st.caption(f"📦 Data: GitHub Release `{DATA_REPO}:{DATA_TAG}` · Updated hourly by `snapshot.py` on Mac mini")
st.caption("🎯 Polymarket 預測市場僅供情報分析，不構成投資建議。")
