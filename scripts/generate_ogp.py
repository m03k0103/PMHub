#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
政策会議ウォッチ (PMHub) 静的 OGP 画像生成スクリプト (1200x630px)
出力先: docs/ogp.png
"""

import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_JSON_PATH = PROJECT_ROOT / "docs" / "data.json"
OUTPUT_PATH = PROJECT_ROOT / "docs" / "ogp.png"

WIDTH = 1200
HEIGHT = 630

BOLD_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\BIZ-UDGothicB.ttc",
    r"C:\Windows\Fonts\meiryob.ttc",
    r"C:\Windows\Fonts\YuGothB.ttc",
    r"C:\Windows\Fonts\msgothic.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
]

REGULAR_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\BIZ-UDGothicR.ttc",
    r"C:\Windows\Fonts\meiryo.ttc",
    r"C:\Windows\Fonts\YuGothR.ttc",
    r"C:\Windows\Fonts\msgothic.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
]

LATIN_BOLD_CANDIDATES = [
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\BIZ-UDGothicB.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def load_portal_stats():
    """docs/data.json から最新の概算件数を読み込む"""
    councils_count = 1900
    meetings_count = 25000
    materials_count = 155000
    if DATA_JSON_PATH.exists():
        try:
            with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            c_len = len(data.get("councils", []))
            m_len = data.get("totalMeetingsCount") or len(data.get("meetings", []))
            d_len = data.get("totalMaterialsCount") or 0
            if c_len > 0:
                councils_count = (c_len // 100) * 100
            if m_len > 0:
                meetings_count = (m_len // 1000) * 1000
            if d_len > 0:
                materials_count = (d_len // 1000) * 1000
        except Exception:
            pass
    return councils_count, meetings_count, materials_count


def draw_vertical_gradient(img, top_rgb, bottom_rgb):
    draw = ImageDraw.Draw(img)
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        r = int(top_rgb[0] * (1 - t) + bottom_rgb[0] * t)
        g = int(top_rgb[1] * (1 - t) + bottom_rgb[1] * t)
        b = int(top_rgb[2] * (1 - t) + bottom_rgb[2] * t)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))


def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def generate_ogp_image(output_path=OUTPUT_PATH):
    councils_cnt, meetings_cnt, materials_cnt = load_portal_stats()

    img = Image.new("RGBA", (WIDTH, HEIGHT), (15, 23, 42, 255))
    draw_vertical_gradient(img, (15, 23, 42), (23, 37, 84))

    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # 背景の控えめな方眼グリッド
    grid_color = (148, 163, 184, 16)
    for x in range(0, WIDTH, 48):
        od.line([(x, 0), (x, HEIGHT)], fill=grid_color, width=1)
    for y in range(0, HEIGHT, 48):
        od.line([(0, y), (WIDTH, y)], fill=grid_color, width=1)

    # 控えめなアクセントグロー（右上・左下）
    for radius, alpha in [(290, 14), (210, 20), (140, 24)]:
        od.ellipse(
            [WIDTH - 240 - radius, 120 - radius, WIDTH - 240 + radius, 120 + radius],
            fill=(59, 130, 246, alpha),
        )
    for radius, alpha in [(240, 12), (160, 16)]:
        od.ellipse(
            [110 - radius, HEIGHT - 80 - radius, 110 + radius, HEIGHT - 80 + radius],
            fill=(6, 182, 212, alpha),
        )

    # 上部アクセントライン
    od.rectangle([0, 0, WIDTH, 6], fill=(59, 130, 246, 255))
    od.rectangle([WIDTH // 2, 0, WIDTH, 6], fill=(6, 182, 212, 255))

    # 右側: データ可視化プレビューカード
    card_x1, card_y1, card_x2, card_y2 = 720, 74, 1136, 556
    draw_rounded_rect(
        od,
        [card_x1, card_y1, card_x2, card_y2],
        radius=20,
        fill=(15, 23, 42, 195),
        outline=(148, 163, 184, 65),
        width=2,
    )

    # 右カード内のミニヘッダーバー
    od.ellipse([card_x1 + 22, card_y1 + 20, card_x1 + 32, card_y1 + 30], fill=(96, 165, 250, 220))
    od.ellipse([card_x1 + 40, card_y1 + 20, card_x1 + 50, card_y1 + 30], fill=(34, 211, 238, 220))
    od.ellipse([card_x1 + 58, card_y1 + 20, card_x1 + 68, card_y1 + 30], fill=(129, 140, 248, 220))
    od.line([(card_x1 + 20, card_y1 + 48), (card_x2 - 20, card_y1 + 48)], fill=(148, 163, 184, 45), width=1)

    # KPI タイル 3つ
    kpi_items = [
        (f"{councils_cnt:,}+", "会議体", (96, 165, 250, 255)),
        (f"{meetings_cnt:,}+", "開催回", (34, 211, 238, 255)),
        (f"{materials_cnt // 1000}K+", "配付資料", (167, 139, 250, 255)),
    ]
    tile_w = 118
    tile_gap = 12
    tile_start_x = card_x1 + 20
    tile_y1, tile_y2 = card_y1 + 64, card_y1 + 146

    font_kpi_val = load_font(LATIN_BOLD_CANDIDATES, 26)
    font_kpi_lbl = load_font(REGULAR_FONT_CANDIDATES, 14)

    for idx, (val_str, lbl_str, accent) in enumerate(kpi_items):
        tx1 = tile_start_x + idx * (tile_w + tile_gap)
        tx2 = tx1 + tile_w
        draw_rounded_rect(
            od,
            [tx1, tile_y1, tx2, tile_y2],
            radius=12,
            fill=(30, 41, 59, 210),
            outline=(148, 163, 184, 48),
            width=1,
        )
        od.text((tx1 + 12, tile_y1 + 14), val_str, font=font_kpi_val, fill=accent)
        od.text((tx1 + 12, tile_y1 + 52), lbl_str, font=font_kpi_lbl, fill=(203, 213, 225, 235))

    # ミニ棒グラフ（省庁別アクティビティイメージ）
    chart_x1, chart_y1, chart_x2, chart_y2 = card_x1 + 20, card_y1 + 164, card_x2 - 20, card_y1 + 372
    draw_rounded_rect(
        od,
        [chart_x1, chart_y1, chart_x2, chart_y2],
        radius=14,
        fill=(30, 41, 59, 175),
        outline=(148, 163, 184, 40),
        width=1,
    )
    font_chart_title = load_font(BOLD_FONT_CANDIDATES, 15)
    font_bar_lbl = load_font(REGULAR_FONT_CANDIDATES, 13)
    od.text((chart_x1 + 16, chart_y1 + 14), "省庁別 公開会議・配付資料", font=font_chart_title, fill=(226, 232, 240, 240))

    bars = [
        ("経済産業省", 0.92, (59, 130, 246, 235)),
        ("厚生労働省", 0.84, (14, 165, 233, 235)),
        ("国土交通省", 0.72, (6, 182, 212, 235)),
        ("内閣府", 0.64, (99, 102, 241, 235)),
        ("金融庁", 0.56, (139, 92, 246, 235)),
        ("デジタル庁", 0.48, (45, 212, 191, 235)),
    ]
    bar_max_w = 240
    for idx, (name, ratio, color) in enumerate(bars):
        by = chart_y1 + 48 + idx * 25
        od.text((chart_x1 + 16, by), name, font=font_bar_lbl, fill=(203, 213, 225, 230))
        bx1 = chart_x1 + 102
        draw_rounded_rect(od, [bx1, by + 2, bx1 + bar_max_w, by + 15], radius=6, fill=(15, 23, 42, 190))
        draw_rounded_rect(od, [bx1, by + 2, bx1 + int(bar_max_w * ratio), by + 15], radius=6, fill=color)

    # 下部の直リンクタグイメージ
    pill_y1, pill_y2 = card_y1 + 392, card_y1 + 458
    draw_rounded_rect(
        od,
        [card_x1 + 20, pill_y1, card_x2 - 20, pill_y2],
        radius=12,
        fill=(30, 41, 59, 175),
        outline=(56, 189, 248, 80),
        width=1,
    )
    font_mini = load_font(REGULAR_FONT_CANDIDATES, 14)
    font_mono = load_font(LATIN_BOLD_CANDIDATES, 14)
    od.text((card_x1 + 36, pill_y1 + 12), "PDF・議事録への一次ソース直リンク", font=font_mini, fill=(226, 232, 240, 240))
    od.text((card_x1 + 36, pill_y1 + 36), "JSON / CSV Export  •  Direct URL Share", font=font_mono, fill=(56, 189, 248, 235))

    # 左側: タイトル・ブランドバッジ・キャッチコピー・機能タグ
    left_x = 68

    # ロゴアイコン + PMHub バッジ
    icon_box = [left_x, 86, left_x + 54, 140]
    draw_rounded_rect(od, icon_box, radius=14, fill=(37, 99, 235, 255))
    cx, cy = left_x + 27, 113
    shield_pts = [(cx, cy - 16), (cx + 13, cy - 10), (cx + 13, cy + 2), (cx, cy + 16), (cx - 13, cy + 2), (cx - 13, cy - 10)]
    od.polygon(shield_pts, outline=(255, 255, 255, 255), width=3)
    od.line([(cx, cy - 6), (cx, cy + 2)], fill=(255, 255, 255, 255), width=3)
    od.ellipse([cx - 2, cy + 6, cx + 2, cy + 10], fill=(255, 255, 255, 255))

    font_badge = load_font(LATIN_BOLD_CANDIDATES, 22)
    font_sub_badge = load_font(REGULAR_FONT_CANDIDATES, 17)
    od.text((left_x + 70, 91), "PMHub", font=font_badge, fill=(96, 165, 250, 255))
    od.text((left_x + 70, 120), "Policy Meeting Hub", font=font_sub_badge, fill=(148, 163, 184, 240))

    # メインタイトル
    font_title = load_font(BOLD_FONT_CANDIDATES, 66)
    od.text((left_x, 174), "政策会議ウォッチ", font=font_title, fill=(248, 250, 252, 255))

    # キャッチコピー
    font_lead = load_font(BOLD_FONT_CANDIDATES, 26)
    font_desc = load_font(REGULAR_FONT_CANDIDATES, 21)
    od.text((left_x, 266), "日本政府 各種会議・配付資料 集約ポータル", font=font_lead, fill=(56, 189, 248, 255))
    od.text((left_x, 316), "全21省庁の審議会・検討会・有識者会議の開催情報と", font=font_desc, fill=(203, 213, 225, 240))
    od.text((left_x, 350), "一次資料・議事録を横断検索・時系列で可視化", font=font_desc, fill=(203, 213, 225, 240))

    # 機能ピル 3つ
    pills = ["全21省庁横断検索", "一次資料直リンク", "ログイン不要・無料"]
    font_pill = load_font(BOLD_FONT_CANDIDATES, 16)
    px = left_x
    py = 424
    for pill_text in pills:
        bbox = od.textbbox((0, 0), pill_text, font=font_pill)
        tw = bbox[2] - bbox[0]
        pw = tw + 32
        draw_rounded_rect(
            od,
            [px, py, px + pw, py + 40],
            radius=20,
            fill=(30, 58, 138, 175),
            outline=(96, 165, 250, 140),
            width=1,
        )
        od.text((px + 16, py + 11), pill_text, font=font_pill, fill=(224, 242, 254, 255))
        px += pw + 12

    # フッター URL 表記
    font_url = load_font(LATIN_BOLD_CANDIDATES, 18)
    od.text((left_x, 526), "m03k0103.github.io/PMHub", font=font_url, fill=(148, 163, 184, 230))

    combined = Image.alpha_composite(img, overlay).convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    combined.save(str(output_path), format="PNG", optimize=True)
    print(f"[OK] Generated OGP image: {output_path} ({WIDTH}x{HEIGHT}px, {output_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    generate_ogp_image()
