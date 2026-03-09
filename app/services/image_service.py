"""Generate 1600x900 dark data card PNG with Pillow."""
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from PIL import Image, ImageDraw, ImageFont

from app.config import OUTPUT_DIR
from app.logger import get_logger
from app.models.summary_models import HourlySummary
from app.models.tweet_models import LLMAnalysisResult

logger = get_logger(__name__)

CARD_WIDTH = 1600
CARD_HEIGHT = 900
BG_COLOR = (18, 18, 24)
TEXT_COLOR = (230, 230, 240)
ACCENT_COLOR = (100, 180, 255)
FONT_SIZE_TITLE = 42
FONT_SIZE_HEADER = 32
FONT_SIZE_BODY = 24
FONT_SIZE_SMALL = 20
MARGIN = 60
LINE_HEIGHT = 36


def _get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size)
    except Exception:
        try:
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
        except Exception:
            return ImageFont.load_default()


def _format_ts(dt: Optional[datetime]) -> str:
    if dt is None:
        return "—"
    return dt.strftime("%Y-%m-%d %H:%M UTC+9")


class ImageService:
    """Create analysis card image and save to OUTPUT_DIR."""

    def __init__(self, output_dir: str | None = None):
        self.output_dir = Path(output_dir or OUTPUT_DIR)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        summary: HourlySummary,
        analysis: LLMAnalysisResult,
        output_path: str | Path | None = None,
    ) -> Path:
        """
        Draw symbol, window, price change, volume, taker/oi/ob, support/resistance,
        image_title and image_bullets. Return path to saved PNG.
        """
        img = Image.new("RGB", (CARD_WIDTH, CARD_HEIGHT), BG_COLOR)
        draw = ImageDraw.Draw(img)
        font_title = _get_font(FONT_SIZE_TITLE)
        font_header = _get_font(FONT_SIZE_HEADER)
        font_body = _get_font(FONT_SIZE_BODY)
        font_small = _get_font(FONT_SIZE_SMALL)

        y = MARGIN

        # Title: symbol + analysis image_title
        title = f"{summary.symbol}  |  {analysis.image_title}"
        draw.text((MARGIN, y), title, fill=ACCENT_COLOR, font=font_title)
        y += LINE_HEIGHT + 12

        # Window
        window_str = f"{_format_ts(summary.window_start)}  →  {_format_ts(summary.window_end)}"
        draw.text((MARGIN, y), window_str, fill=TEXT_COLOR, font=font_small)
        y += LINE_HEIGHT + 20

        # Metrics row
        metrics = [
            f"Δ {summary.price_change_pct:+.2f}%",
            f"Vol {summary.volume:.0f}",
            f"Taker ratio {summary.taker_buy_ratio or 0:.2f}",
            f"OI driver {summary.oi_driver or '—'}",
            f"OB bias {summary.orderbook_bias_label}",
        ]
        draw.text((MARGIN, y), "  |  ".join(metrics), fill=TEXT_COLOR, font=font_body)
        y += LINE_HEIGHT + 12

        # Support / Resistance
        sup_res = f"Sup {summary.lvl_sup_wall or 0:.0f}  |  Res {summary.lvl_res_wall or 0:.0f}"
        draw.text((MARGIN, y), sup_res, fill=TEXT_COLOR, font=font_small)
        y += LINE_HEIGHT + 24

        # Bullets
        for bullet in (analysis.image_bullets or [])[:4]:
            draw.text((MARGIN + 20, y), f"• {bullet}", fill=TEXT_COLOR, font=font_body)
            y += LINE_HEIGHT
        y += 16

        # One-line summary
        one_line = (summary.one_line_data_summary or analysis.short_analysis or "")[:180]
        draw.text((MARGIN, y), one_line, fill=TEXT_COLOR, font=font_small)

        ts_str = summary.window_start.strftime("%Y%m%d%H") if summary.window_start else "na"
        out = output_path or self.output_dir / f"card_{summary.symbol}_{ts_str}.png"
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out, "PNG")
        logger.info("Saved image {}", out)
        return out
