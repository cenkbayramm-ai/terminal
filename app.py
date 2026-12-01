import streamlit as st
import yfinance as yf
import pandas as pd
from streamlit_lightweight_charts import renderLightweightCharts

st.set_page_config(page_title="BIST & Kripto Canlı Grafik", layout="wide")
st.title("📈 Canlı Mum Grafiği")

# BIST hisse listesi
BIST_HISSELERI = {
    "THYAO.IS": "Türk Hava Yolları",
    "TUPRS.IS": "Tüpraş",
    "ASELS.IS": "Aselsan",
    "SISE.IS": "Şişe Cam",
    "EREGL.IS": "Ereğli Demir Çelik",
    "GARAN.IS": "Garanti BBVA",
    "AKBNK.IS": "Akbank",
    "YKBNK.IS": "Yapı Kredi",
    "ISCTR.IS": "İş Bankası (C)",
    "BIMAS.IS": "BİM Birleşik Mağazalar",
    "SASA.IS": "Sasa Polyester",
    "HEKTS.IS": "Hektaş",
    "PETKM.IS": "Petkim",
    "PGSUS.IS": "Pegasus",
    "TAVHL.IS": "TAV Havalimanları",
    "TCELL.IS": "Turkcell",
    "TTKOM.IS": "Türk Telekom",
    "KOZAL.IS": "Koza Altın",
    "KOZAA.IS": "Koza Anadolu Metal",
    "BTC-USD": "Bitcoin (USD)",
}

# Seçim kutusunu ana ekrana taşıdık (Mobilde görünmesi için)
secili_sembol = st.selectbox(
    "Hisse / Varlık Seçin",
    options=list(BIST_HISSELERI.keys()),
    format_func=lambda x: f"{BIST_HISSELERI[x]} ({x})"
)

@st.cache_data(ttl=60)
def fetch_ohlcv(symbol, interval="1h", period="1mo"):
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, interval=interval)
    
    if df.empty:
        return pd.DataFrame()
        
    df = df.reset_index()
    
    # Tarih sütununun adını bul (Yahoo bazen 'Date' bazen 'Datetime' döner)
    date_col = df.columns[0] 
    
    # Tarihi kesin olarak datetime formatına çevir ve saat dilimini (timezone) kaldır
    df[date_col] = pd.to_datetime(df[date_col]).dt.tz_localize(None)
    
    # Lightweight Charts için Unix zaman damgasını (saniye) oluştur
    df['time'] = df[date_col].astype('int64') // 10**9
    
    # Sütun isimlerini standartlaştır
    df.rename(columns={
        'Open': 'open',
        'High': 'high',
        'Low': 'low',
        'Close': 'close',
        'Volume': 'volume'
    }, inplace=True)
    
    return df

def draw_chart(df):
    candles, volumes = [], []
    for _, r in df.iterrows():
        candles.append({
            "time": int(r["time"]), 
            "open": float(r["open"]), 
            "high": float(r["high"]), 
            "low": float(r["low"]), 
            "close": float(r["close"])
        })
        volumes.append({
            "time": int(r["time"]), 
            "value": float(r["volume"]), 
            "color": '#26a69a' if r['close'] >= r['open'] else '#ef5350'
        })
        
    chart_options = {
        "height": 500,
        "layout": {"background": {"type": 'solid', "color": '#131722'}, "textColor": '#d1d4dc'},
        "grid": {"vertLines": {"color": 'rgba(42, 46, 57, 0)'}, "horzLines": {"color": 'rgba(42, 46, 57, 0.6)'}},
        "crosshair": {"mode": 1},
        "priceScale": {"borderColor": 'rgba(197, 203, 206, 0.8)'},
        "timeScale": {"borderColor": 'rgba(197, 203, 206, 0.8)', "timeVisible": True, "secondsVisible": False},
    }
    
    series = [
        {
            "type": 'Candlestick', 
            "data": candles, 
            "options": {"upColor": '#26a69a', "downColor": '#ef5350', "borderVisible": False, "wickUpColor": '#26a69a', "wickDownColor": '#ef5350'}
        },
        {
            "type": 'Histogram', 
            "data": volumes, 
            "options": {"priceFormat": {"type": 'volume'}, "priceScaleId": ""}, 
            "priceScale": {"scaleMargins": {"top": 0.8, "bottom": 0}}
        }
    ]
    
    renderLightweightCharts([{"chart": chart_options, "series": series}], 'chart')

try:
    with st.spinner(f"{secili_sembol} verisi çekiliyor..."):
        df = fetch_ohlcv(secili_sembol)
        
    if not df.empty:
        # Ekranda gösterilecek tarihi de düzgün formata çevirelim
        last_update = pd.to_datetime(df['time'].iloc[-1], unit='s').strftime('%Y-%m-%d %H:%M:%S')
        st.write(f"**{BIST_HISSELERI[secili_sembol]}** | Son güncelleme: **{last_update}** | Toplam mum: **{len(df)}**")
        draw_chart(df)
    else:
        st.warning("Veri alınamadı. Lütfen farklı bir sembol deneyin.")
except Exception as e:
    st.error(f"Veri çekilirken hata: {e}")
