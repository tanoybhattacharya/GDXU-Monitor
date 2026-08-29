from . import config


def score_recommendation(snapshot: dict) -> tuple[str, float, list[str]]:
    """Rule-based, auditable scorer: each signal votes, weighted sum -> verdict."""
    score = 0.0
    reasons: list[str] = []

    crossover = snapshot.get("crossover_state")
    if crossover == "golden_cross":
        score += 1
        reasons.append("Golden cross confirmed (SMA50 crossed above SMA200) (+1)")
    elif crossover == "death_cross":
        score -= 1
        reasons.append("Death cross confirmed (SMA50 crossed below SMA200) (-1)")
    elif crossover == "above":
        score += 0.5
        reasons.append("Price trend above both moving averages (+0.5)")
    elif crossover == "below":
        score -= 0.5
        reasons.append("Price trend below both moving averages (-0.5)")

    rsi = snapshot.get("rsi_14")
    if rsi is not None:
        if rsi > config.RSI_OVERBOUGHT:
            score -= 1
            reasons.append(f"RSI {rsi:.1f} - overbought (-1)")
        elif rsi < config.RSI_OVERSOLD:
            score += 1
            reasons.append(f"RSI {rsi:.1f} - oversold (+1)")

    macd = snapshot.get("macd")
    macd_signal = snapshot.get("macd_signal")
    if macd is not None and macd_signal is not None:
        if macd > macd_signal:
            score += 1
            reasons.append("MACD above signal line - bullish (+1)")
        else:
            score -= 1
            reasons.append("MACD below signal line - bearish (-1)")

    if score >= config.BUY_THRESHOLD:
        verdict = "BUY"
    elif score <= config.SELL_THRESHOLD:
        verdict = "SELL"
    else:
        verdict = "HOLD"

    if not reasons:
        reasons.append("Insufficient indicator data for a confident signal")

    return verdict, score, reasons
