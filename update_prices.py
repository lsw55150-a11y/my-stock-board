import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

TICKERS = ["GOOG", "SOXX", "QQQ", "TQQQ"]

def main():
    fx_data = yf.Ticker("USDKRW=X").history(period="5d")
    fx = float(fx_data["Close"].dropna().iloc[-1]) if not fx_data.empty else 1350.0

    prices = {}
    for t in TICKERS:
        # prepost=True로 프리마켓·애프터마켓 포함 1분봉 최신 체결가 조회
        hist = yf.Ticker(t).history(period="1d", interval="1m", prepost=True)
        if not hist.empty:
            prices[t] = round(float(hist["Close"].dropna().iloc[-1]), 2)
        else:
            # 1분봉이 비어 있을 경우 최근 5일 종가로 대체
            hist_d = yf.Ticker(t).history(period="5d")
            if not hist_d.empty:
                prices[t] = round(float(hist_d["Close"].dropna().iloc[-1]), 2)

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
