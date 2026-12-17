import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

# 자동 조회할 종목 리스트 (원하시면 여기에 티커를 추가하세요)
TICKERS = ["GOOG", "SOXX", "QQQ", "TQQQ"]

def main():
    # 원/달러 환율 조회
    fx_data = yf.Ticker("USDKRW=X").history(period="5d")
    fx = float(fx_data["Close"].dropna().iloc[-1]) if not fx_data.empty else 1350.0

    # 종목별 최근 종가/현재가 조회
    prices = {}
    for t in TICKERS:
        hist = yf.Ticker(t).history(period="5d")
        if not hist.empty:
            prices[t] = round(float(hist["Close"].dropna().iloc[-1]), 2)

    # 한국 시간(KST) 기준 업데이트 시각
    kst = timezone(timedelta(hours=9))
    now_str = datetime.now(kst).strftime("%Y-%m-%d %H:%M KST")

    out = {
        "updated_at": now_str,
        "fx": round(fx, 2),
        "prices": prices
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
