import streamlit as st
import yfinance as yf
import pandas as pd
from streamlit_lightweight_charts import renderLightweightCharts

# --- Sayfa Yapılandırması ---
st.set_page_config(page_title="Yahoo Finance + Lightweight Charts", layout="wide")
st.title("📈 BTC-USD Canlı Mum Grafiği")
st.caption("Veri kaynağı: Yahoo Finance | Grafik: TradingView Lightweight Charts")

# --- Veri Çekme Fonksiyonu ---
@st.cache_data(ttl=60)  # Veriyi 60 saniye önbelleğe al
def fetch_ohlcv(symbol="BTC-USD", interval="1h", period="1mo"):
    # Yahoo Finance'den veri çek (coğrafi kısıtlama yok)
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, interval=interval)
    
    if df.empty:
        return pd.DataFrame()
    
    # Sütun isimlerini standartlaştır
    df = df.reset_index()
    df.rename(columns={
        'Datetime': 'time',
        'Date': 'time',
        'Open': 'open',
        'High': 'high',
        'Low': 'low',
        'Close': 'close',
        'Volume': 'volume'
    }, inplace=True)
    
    # Zaman damgasını saniye cinsine çevir (Lightweight Charts saniye bekler)
    df['time'] = df['time'].astype('int64') // 10**9
    
    return df

# --- Grafik Çizim Fonksiyonu ---
def draw_chart(df):
    candles = []
    volumes = []
    
    for _, row in df.iterrows():
        candles.append({
            "time": int(row["time"]),
            "open": float(row["open"]),
            "high": float(row["high"]),
            "low": float(row["low"]),
            "close": float(row["close"]),
        })
        volumes.append({
            "time": int(row["time"]),
            "value": float(row["volume"]),
            "color": '#26a69a' if row['close'] >= row['open'] else '#ef5350'
        })

    chart_options = {
        "height": 500,
        "layout": {
            "background": {"type": 'solid', "color": '#131722'},
            "textColor": '#d1d4dc',
        },
        "grid": {
            "vertLines": {"color": 'rgba(42, 46, 57, 0)'},
            "horzLines": {"color": 'rgba(42, 46, 57, 0.6)'},
        },
        "crosshair": {"mode": 1},
        "priceScale": {
            "borderColor": 'rgba(197, 203, 206, 0.8)',
        },
        "timeScale": {
            "borderColor": 'rgba(197, 203, 206, 0.8)',
            "timeVisible": True,
            "secondsVisible": False,
        },
    }

    series = [
        {
            "type": 'Candlestick',
            "data": candles,
            "options": {
                "upColor": '#26a69a',
                "downColor": '#ef5350',
                "borderVisible": False,
                "wickUpColor": '#26a69a',
                "wickDownColor": '#ef5350',
            }
        },
        {
            "type": 'Histogram',
            "data": volumes,
            "options": {
                "priceFormat": {"type": 'volume'},
                "priceScaleId": "",
            },
            "priceScale": {
                "scaleMargins": {"top": 0.8, "bottom": 0},
            }
        }
    ]

    renderLightweightCharts([
        {
            "chart": chart_options,
            "series": series
        }
    ], 'btc_chart')

# --- Ana Uygulama Mantığı ---
try:
    with st.spinner("Yahoo Finance'den veri çekiliyor..."):
        df = fetch_ohlcv()

    if not df.empty:
        last_update = pd.to_datetime(df['time'].iloc[-1], unit='s').strftime('%Y-%m-%d %H:%M:%S')
        st.write(f"Son güncelleme: **{last_update}** | Toplam mum: **{len(df)}**")
        draw_chart(df)
    else:
        st.warning("Veri alınamadı. Lütfen daha sonra tekrar deneyin.")

except Exception as e:
    st.error(f"Veri çekilirken bir hata oluştu: {e}")
