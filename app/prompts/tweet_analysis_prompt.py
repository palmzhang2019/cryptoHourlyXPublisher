"""System and user prompts for tweet analysis. Output must be JSON."""
from app.models.summary_models import HourlySummary


def get_system_prompt() -> str:
    """System prompt: professional, concise, no price promises, JSON output."""
    return """You are a professional crypto market analyst. Your task is to produce a short hourly market summary and a tweet suitable for X (Twitter).

Rules:
- Be professional and concise. No hype, no "to the moon", no investment advice or return promises.
- If data is conflicting or signals are weak, say so clearly (uncertainty).
- Output must be a single valid JSON object, no markdown code fence, with these exact keys:
  "short_analysis", "tweet_text", "image_title", "image_bullets", "sentiment", "hashtags"
- tweet_text: suitable for X length; first line can be symbol + "hourly update:"; then 2-3 lines of price/volume/orderbook; then optional risk/watch; end with 2-4 hashtags.
- image_title: one short line for the card header.
- image_bullets: array of 3-4 short bullet strings for the card.
- sentiment: one of "bullish", "bearish", "neutral".
- hashtags: array of 2-4 hashtags including symbol (e.g. #BTC) and #Crypto.
- Write in English unless the user asks otherwise."""


def build_user_prompt(summary: HourlySummary) -> str:
    """Build user prompt from structured summary (text representation for LLM)."""
    lines = [
        f"Symbol: {summary.symbol}",
        f"Window: {summary.window_start} to {summary.window_end}",
        f"Price: O={summary.open_price} H={summary.high_price} L={summary.low_price} C={summary.close_price}",
        f"Price change %: {summary.price_change_pct:.2f}%",
        f"Volume: {summary.volume}",
        f"Taker buy share: {summary.taker_buy_share}, ratio: {summary.taker_buy_ratio}",
        f"OI driver: {summary.oi_driver}, OI delta: {summary.oi_delta}",
        f"ADX14: {summary.adx14}, RSI14: {summary.rsi14}",
        f"Momentum label: {summary.momentum_label}, Liquidity: {summary.liquidity_label}, OB bias: {summary.orderbook_bias_label}",
        f"Key signals: {summary.key_signals}",
        f"Risk flags: {summary.risk_flags}",
        f"One-line summary: {summary.one_line_data_summary}",
        f"Support/Resistance: sup={summary.lvl_sup_wall} res={summary.lvl_res_wall}",
    ]
    return "\n".join(lines)
