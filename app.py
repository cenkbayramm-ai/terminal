import streamlit as st
import ccxt
import pandas as pd
from streamlit_lightweight_charts import renderLightweightCharts

# --- Sayfa Yapılandırması ---
st.set_page_config(page_title="CCXT + Lightweight Charts", layout="wide")
st.title("📈 BTC/USDT Canlı Mum Grafiği")
st.caption("Veri kaynağı: Bybit (CCXT) | Grafik: TradingView Lightweight Charts")

# --- Veri Çekme Fonksiyonu ---
@st.cache_data(ttl=60)  # Veriyi 60 saniye önbelleğe al
def fetch_ohlcv(symbol="BTC/USDT", timeframe="1h", limit=500):
    # Binance yerine Bybit kullanıyoruz (Coğrafi kısıtlamaları aşmak için)
    exchange = ccxt.bybit({
        'enableRateLimit': True,
        'options': {'defaultType': 'spot'}
    })
    
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    
    # CCXT'den gelen veriyi Pandas DataFrame'e dönüştür
    df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
    
    # Zaman damgasını milisaniyeden saniyeye çevir (Lightweight Charts saniye bekler)
    df["time"] = df["timestamp"] // 1000
    
    return df

# --- Grafik Çizim Fonksiyonu ---
def draw_chart(df):
    # Lightweight Charts'ın beklediği veri formatına dönüştür
    candles = []
    volumes = []
    
    for index, row in df.iterrows():
        # Mum verisi
        candles.append({
            "time": int(row["time"]),
            "open": float(row["open"]),
            "high": float(row["high"]),
            "low": float(row["low"]),
            "close": float(row["close"]),
        })
        # Hacim verisi (Histogram)
        volumes.append({
            "time": int(row["time"]),
            "value": float(row["volume"]),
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
            "timeVisible": True, # Saatleri göster
            "secondsVisible": False,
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
    with st.spinner("Bybit'ten veri çekiliyor..."):
        df = fetch_ohlcv()

    if not df.empty:
        # Son güncelleme zamanını okunabilir formata çevir
        last_update = pd.to_datetime(df['timestamp'].iloc[-1], unit='ms').strftime('%Y-%m-%d %H:%M:%S')
        st.write(f"Son güncelleme: **{last_update}** | Toplam mum: **{len(df)}**")
        draw_chart(df)
    else:
        st.warning("Veri alınamadı. Lütfen daha sonra tekrar deneyin.")

except Exception as e:
    st.error(f"Veri çekilirken bir hata oluştu: {e}")
