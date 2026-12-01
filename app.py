import streamlit as st
import ccxt
import pandas as pd
from streamlit_lightweight_charts_pro import PriceVolumeChart

st.set_page_config(page_title="CCXT + Lightweight Charts", layout="wide")
st.title("📈 BTC/USDT Canlı Mum Grafiği")
st.caption("Veri kaynağı: Binance (CCXT) | Grafik: TradingView Lightweight Charts")

@st.cache_data(ttl=60)
def fetch_ohlcv(symbol="BTC/USDT", timeframe="1h", limit=500):
    exchange = ccxt.binance()
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df.set_index("timestamp", inplace=True)
    return df

try:
    with st.spinner("Binance'ten veri çekiliyor..."):
        df = fetch_ohlcv()

    st.write(f"Son güncelleme: **{df.index[-1].strftime('%Y-%m-%d %H:%M:%S')}** | Toplam mum: **{len(df)}**")

    chart = PriceVolumeChart(
        df=df,
        price_type="candlestick",
        price_height=450,
        volume_height=120,
    )
    chart.render(key="btc_candle_chart")

except Exception as e:
    st.error(f"Veri çekilirken bir hata oluştu: {e}")
