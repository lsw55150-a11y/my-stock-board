import json
from datetime import datetime, timezone, timedelta
import yfinance as yf
import pandas as pd

TICKERS = ["GOOG", "SOXX", "QQQ", "TQQQ"]
V3_TICKERS = ["QQQ", "SOXX", "TQQQ"]

def calc_rsi(close, period=14):
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    rs = gain / loss
    return float((100 - (100 / (1 + rs))).iloc[-1])

def main():
    fx_data = yf.Ticker("USDKRW=X").history(period="5d")
    fx = float(fx_data["Close"].dropna().iloc[-1]) if not fx_data.empty else 1350.0

    prices = {}
    signals = {}

    for t in TICKERS:
        hist = yf.Ticker(t).history(period="1y", interval="1d", auto_adjust=True)
        if hist.empty:
            continue
        close = hist["Close"].dropna()
        px = float(close.iloc[-1])
        prices[t] = round(px, 2)

        if t in V3_TICKERS and len(close) >= 200:
            s200 = float(close.rolling(200).mean().iloc[-1])
            s50 = float(close.rolling(50).mean().iloc[-1])
            rsi = calc_rsi(close, 14)

            is_t = (t == "TQQQ")
            status = "관망 / 대기"
            level = "neutral"

            if rsi <= 30:
                status, level = "본대 매수 (RSI ≤ 30 공포 과매도)", "buy"
            elif rsi <= 40 and px < s200:
                status, level = "정찰병 매수 (RSI ≤ 40 · 20~30% 선진입)", "buy"
            elif px < s200 * 0.98:
                status, level = "전량 철수 (200일선 -2% 이탈)", "sell"
            elif is_t and rsi >= 70:
                status, level = "절반 익절 (RSI 70+ 과열)", "sell"
            elif is_t and s50 > s200 and rsi <= 45:
                status, level = "TQQQ 불장 눌림목 (RSI ≤ 45)", "buy"
            elif s200 <= px <= s200 * 1.015 and rsi <= 45:
                status, level = "200일선 눌림목 (RSI ≤ 45)", "buy"
            elif px > s200 * 1.02:
                status, level = "200일선 +2% 돌파 안착", "buy"

            # 예상 타점 계산 (버핏 v3 기준)
            signals[t] = {
                "px": round(px, 2),
                "s200": round(s200, 2),
                "s50": round(s50, 2),
                "rsi": round(rsi, 1),
                "status": status,
                "level": level,
                "target_buy_breakout": round(s200 * 1.02, 2),
                "target_buy_pullback": round(s200 * 1.015, 2),
                "target_stop": round(s200 * 0.98, 2)
            }

    kst = timezone(timedelta(hours=9))
    now_str = datetime.now(kst).strftime("%Y-%m-%d %H:%M KST")

    out = {
        "updated_at": now_str,
        "fx": round(fx, 2),
        "prices": prices,
        "signals": signals
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
