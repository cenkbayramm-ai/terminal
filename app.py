import streamlit as st
import ccxt
import pandas as pd
from streamlit_lightweight_charts import renderLightweightCharts

# --- Sayfa Yapılandırması ---
st.set_page_config(page_title="CCXT + Lightweight Charts", layout="wide")
st.title("📈 BTC/USDT Canlı Mum Grafiği")
st.caption("Veri kaynağı: Binance (CCXT) | Grafik: TradingView Lightweight Charts")

# --- Veri Çekme Fonksiyonu ---
@st.cache_data(ttl=60)  # Veriyi 60 saniye önbelleğe al
def fetch_ohlcv(symbol="BTC/USDT", timeframe="1h", limit=500):
    exchange = ccxt.binance()
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    # CCXT'den gelen veriyi Pandas DataFrame'e dönüştür
    df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
    # Zaman damgasını milisaniyeden okunabilir formata çevir
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    return df

# --- Grafik Çizim Fonksiyonu ---
def draw_chart(df):
    # Lightweight Charts'ın beklediği veri formatına dönüştür
    # Zaman formatı: "YYYY-MM-DD" veya Unix timestamp (saniye)
    candles = []
    volumes = []
    for index, row in df.iterrows():
        # Mum verisi
        candles.append({
            "time": row["timestamp"].strftime('%Y-%m-%d %H:%M:%S'),
            "open": row["open"],
            "high": row["high"],
            "low": row["low"],
            "close": row["close"],
        })
        # Hacim verisi (Histogram)
        volumes.append({
            "time": row["timestamp"].strftime('%Y-%m-%d %H:%M:%S'),
            "value": row["volume"],
            "color": '#26a69a' if row['close'] >= row['open'] else '#ef5350'
        })

    # Grafik seçenekleri (Koyu tema)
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
        },
    }

    # Seri tanımlamaları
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
                "priceScaleId": "",  # Fiyat ölçeğinden bağımsız hale getir
            },
            "priceScale": {  # Hacmi grafiğin alt kısmına yerleştir
                "scaleMargins": {"top": 0.8, "bottom": 0},
            }
        }
    ]

    # Grafiği çiz
    renderLightweightCharts([
        {
            "chart": chart_options,
            "series": series
        }
    ], 'btc_chart')

# --- Ana Uygulama Mantığı ---
try:
    with st.spinner("Binance'ten veri çekiliyor..."):
        df = fetch_ohlcv()

    if not df.empty:
        st.write(f"Son güncelleme: **{df['timestamp'].iloc[-1].strftime('%Y-%m-%d %H:%M:%S')}** | Toplam mum: **{len(df)}**")
        draw_chart(df)
    else:
        st.warning("Veri alınamadı.")

except Exception as e:
    st.error(f"Veri çekilirken bir hata oluştu: {e}")
