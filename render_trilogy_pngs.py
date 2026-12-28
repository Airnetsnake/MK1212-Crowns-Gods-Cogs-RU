#!/usr/bin/env python3
"""
Programmatically localize all baked-in English UI PNG textures for:
  - Cogs & Caravans (146 PNGs: ledger/help backgrounds, tabs, map modes,
    4 map legends, 3 section overlays, and all 50 crimson drop-cap market headers)
  - Gods & Laws (93 PNGs: all 31 heraldic status plaques x 3 resolutions)

Uses 2x supersampled Palatino Linotype (pala.ttf / palab.ttf) Cyrillic rendering
with LANCZOS downsampling and pixel-exact cropped original icons so the result
matches the original author's medieval ledger aesthetic seamlessly.
"""
import io
import os
import re
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = r"C:\Windows\Fonts"
FONT_REG = os.path.join(FONT_DIR, "pala.ttf")
FONT_BOLD = os.path.join(FONT_DIR, "palab.ttf")
FONT_ITAL = os.path.join(FONT_DIR, "palai.ttf")

# Exact color palette sampled from Cogs & Caravans and Gods & Laws PNGs
COL_GOLD_HDR = (233, 214, 162, 255)      # MERCHANTS' LEDGER gold text
COL_CRIMSON = (138, 36, 30, 255)         # Drop-cap initial & section headers
COL_INK_DARK = (56, 36, 24, 255)         # Primary dark brown serif ink
COL_INK_MID = (92, 66, 44, 255)          # Secondary / caption brown ink
COL_CREAM_TXT = (245, 236, 212, 255)     # Cream text on crimson tabs/modes
COL_RULE_GOLD = (182, 152, 98, 255)      # Thin horizontal gold rule lines
COL_PLAQUE_TXT = (238, 224, 188, 255)    # Cream/gold text on Gods & Laws plaques
COL_PLAQUE_SHD = (16, 10, 8, 200)        # Subtle 1px drop shadow on dark plaques

# Exact 50 markets in COG_DATA.markets order (1-indexed -> cog_ledger_hd_01..50)
MARKETS_RU = [
    "Лондон", "Бордо", "Турнэ", "Париж", "Антверпен",
    "Гамбург", "Штральзунд", "Гданьск", "Рига", "Краков",
    "Прага", "Вена", "Эстергом", "Венеция", "Генуя",
    "Пиза", "Милан", "Неаполь", "Сиракузы", "Сплит",
    "Барселона", "Севилья", "Лиссабон", "Тунис", "Фес",
    "Константинополь", "Фессалоники", "Кафа", "Трапезунд", "Иконий",
    "Сис", "Фамагуста", "Акра", "Алеппо", "Дамаск",
    "Александрия", "Каир", "Мекка", "Аден", "Багдад",
    "Басра", "Ормуз", "Тебриз", "Тбилиси", "Исфахан",
    "Ургенч", "Мерв", "Саксин", "Биляр", "Киев",
]

TABS_RU = {
    "1": "РЫНОК",
    "2": "ТОРГОВЛЯ",
    "3": "ТОВАРЫ",
}

MODES_RU = {
    "1": "Рынки",
    "2": "Мощь",
    "3": "Цены",
    "4": "Доход",
}

GODS_PLAQUES_RU = {
    "abuna_plaque_present.png": "АБУНА С НАМИ",
    "abuna_plaque_vacant.png": "КАФЕДРА ПУСТА",
    "heresy_plaque_crusade.png": "КРЕСТОВЫЙ ПОХОД",
    "heresy_plaque_own.png": "НАША ВЕРА",
    "heresy_plaque_persecute.png": "ГОНЕНИЯ",
    "heresy_plaque_preach.png": "ПРОПОВЕДЬ ПРОТИВ",
    "heresy_plaque_tolerate.png": "ТЕРПИМОСТЬ",
    "inv_plaque_free.png": "СВОБОДНЫЕ ВЫБОРЫ",
    "inv_plaque_interdict.png": "ОТЛУЧЁН ОТ ЦЕРКВИ",
    "inv_plaque_royal.png": "СТАВЛЕННИКИ КОРОЛЯ",
    "orth_plaque_grace_0.png": "ПОД ПРЕЩЕНИЕМ",
    "orth_plaque_grace_1.png": "ХОЛОДНАЯ МИЛОСТЬ",
    "orth_plaque_grace_2.png": "В ОБЩЕНИИ",
    "orth_plaque_grace_3.png": "БЛАГОСЛОВЕН",
    "orth_plaque_grace_4.png": "ЛЮБИМЫЙ СЫН ЦЕРКВИ",
    "orth_plaque_grace_5.png": "ВОЗЛЮБЛЕННЫЙ ПАТРИАРХА",
    "orth_plaque_own.png": "СВОЯ ЦЕРКОВЬ",
    "orth_plaque_throne_city.png": "ВСЕЛЕНСКИЙ ПРЕСТОЛ",
    "orth_plaque_throne_exile.png": "ПРЕСТОЛ В ИЗГНАНИИ",
    "orth_plaque_union.png": "УНИЯ С РИМОМ",
    "romuva_plaque_baptized_catholic.png": "КРЕЩЕНЫ РИМОМ",
    "romuva_plaque_baptized_orthodox.png": "КРЕЩЕНЫ РУСЬЮ",
    "romuva_plaque_tier_1.png": "БОГИ БЕЗМОЛВСТВУЮТ",
    "romuva_plaque_tier_2.png": "УГЛИ В РОЩЕ",
    "romuva_plaque_tier_3.png": "СТАРЫЕ ПУТИ",
    "romuva_plaque_tier_4.png": "РОЩИ КРЕПКИ",
    "romuva_plaque_tier_5.png": "БОГИ С НАМИ",
    "tengri_plaque_alone.png": "ОДНИ ЛИШЬ КАМЫ",
    "tengri_plaque_angry.png": "КАМЫ РАЗГНЕВАНЫ",
    "tengri_plaque_chosen.png": "ХАН СДЕЛАЛ ВЫБОР",
    "tengri_plaque_court.png": "ДРЕВО ИЗЛИВАЕТСЯ",
}


def _font(path, size):
    return ImageFont.truetype(path, max(6, int(round(size))))


def _to_png_bytes(im):
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def _from_png_bytes(raw):
    return Image.open(io.BytesIO(raw)).convert("RGBA")


def _draw_tracked_text(draw, xy, text, font, fill, tracking=0.0, shadow=None, anchor="lm"):
    """Draw text with optional letter-spacing (tracking) and drop shadow."""
    if tracking == 0.0:
        if shadow:
            sh_off, sh_col = shadow
            draw.text((xy[0] + sh_off[0], xy[1] + sh_off[1]), text, font=font, fill=sh_col, anchor=anchor)
        draw.text(xy, text, font=font, fill=fill, anchor=anchor)
        return
    # Measure total width
    widths = [draw.textlength(ch, font=font) for ch in text]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    x = xy[0]
    if anchor.startswith("m"):
        x -= total_w / 2.0
    elif anchor.startswith("r"):
        x -= total_w
    y = xy[1]
    a = "l" + anchor[1]
    for ch, w in zip(text, widths):
        if shadow:
            sh_off, sh_col = shadow
            draw.text((x + sh_off[0], y + sh_off[1]), ch, font=font, fill=sh_col, anchor=a)
        draw.text((x, y), ch, font=font, fill=fill, anchor=a)
        x += w + tracking


def _tracked_width(draw, text, font, tracking=0.0):
    if tracking == 0.0:
        return draw.textlength(text, font=font)
    return sum(draw.textlength(ch, font=font) for ch in text) + tracking * max(0, len(text) - 1)


def _erase_horizontal_band(im, x0, x1, y0, y1, sample_x):
    """Fill [x0..x1, y0..y1] by tiling the vertical column at sample_x (preserves vertical gradient)."""
    strip = im.crop((sample_x, y0, sample_x + 1, y1 + 1))
    for x in range(x0, x1 + 1):
        im.paste(strip, (x, y0))


def _render_centered_pill(orig_im, label, is_sel, font_path, font_ratio, tracking=0.0, pad_x=10, pad_y=4):
    """Erase interior of a tab/mode/plaque pill using vertical column fill and draw 2x supersampled Russian text."""
    w, h = orig_im.size
    out = orig_im.copy()
    # Erase interior text region safely inside the border
    _erase_horizontal_band(out, pad_x, w - pad_x - 1, pad_y, h - pad_y - 1, pad_x)

    # Render text on 2x transparent overlay for razor-sharp antialiasing
    S = 2
    ov = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)

    avail_w = (w - pad_x * 2 - 4) * S
    fsize = h * font_ratio * S
    tr = tracking * S
    while fsize > 10:
        f = _font(font_path, fsize)
        if _tracked_width(draw, label, f, tr) <= avail_w:
            break
        fsize -= 1.0
        tr = max(0.0, tr * 0.9)

    fill = COL_CREAM_TXT if is_sel else COL_INK_DARK
    shadow = ((1, 2), (32, 10, 8, 170)) if is_sel else None
    _draw_tracked_text(draw, (w * S / 2.0, h * S / 2.0 - 1), label, f, fill, tracking=tr, shadow=shadow, anchor="mm")

    ov_small = ov.resize((w, h), Image.Resampling.LANCZOS)
    out.alpha_composite(ov_small)
    return out


def render_gods_plaque(orig_im, label_ru):
    """Localize a Gods & Laws 230x29 / 270x33 / 346x43 heraldic plaque."""
    w, h = orig_im.size
    out = orig_im.copy()
    pad_x = max(22, int(round(w * 0.115)))
    pad_y = max(5, int(round(h * 0.19)))
    _erase_horizontal_band(out, pad_x, w - pad_x - 1, pad_y, h - pad_y - 1, pad_x)

    S = 2
    ov = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    avail_w = (w - pad_x * 2 - 4) * S
    fsize = h * 0.43 * S
    tr = 1.4 * (w / 230.0) * S
    while fsize > 10:
        f = _font(FONT_BOLD, fsize)
        if _tracked_width(draw, label_ru, f, tr) <= avail_w:
            break
        fsize -= 1.0
        tr = max(0.0, tr * 0.88)

    _draw_tracked_text(
        draw,
        (w * S / 2.0, h * S / 2.0 - 1),
        label_ru,
        f,
        COL_PLAQUE_TXT,
        tracking=tr,
        shadow=((1, 2), COL_PLAQUE_SHD),
        anchor="mm",
    )
    out.alpha_composite(ov.resize((w, h), Image.Resampling.LANCZOS))
    return out


def render_market_header(name_ru, size):
    """Render cog_ledger_hd_XX[_l].png with crimson drop-cap initial + dark brown small-caps."""
    w, h = size
    S = 2
    ov = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)

    first = name_ru[0].upper()
    rest = name_ru[1:].upper()
    cap_size = h * 0.78 * S
    rest_size = h * 0.48 * S
    tr = 1.2 * (w / 340.0) * S
    avail_w = (w - 8) * S

    while rest_size > 14:
        f_cap = _font(FONT_BOLD, cap_size)
        f_rest = _font(FONT_BOLD, rest_size)
        w_cap = draw.textlength(first, font=f_cap)
        w_rest = _tracked_width(draw, rest, f_rest, tr)
        if w_cap + 2 * S + w_rest <= avail_w:
            break
        rest_size -= 1.5
        cap_size -= 1.8
        tr = max(0.0, tr * 0.85)

    base_y = h * 0.82 * S
    x0 = 2 * S
    draw.text((x0, base_y), first, font=f_cap, fill=COL_CRIMSON, anchor="ls")
    w_cap = draw.textlength(first, font=f_cap)
    _draw_tracked_text(draw, (x0 + w_cap + 2 * S, base_y - 1 * S), rest, f_rest, COL_INK_DARK, tracking=tr, anchor="ls")
    return ov.resize((w, h), Image.Resampling.LANCZOS)


def _erase_smooth_rect(im, x0, y0, x1, y1):
    """Fill [x0..x1, y0..y1] by bilinearly interpolating the 1px border around it (seamless on gradients!)."""
    w, h = im.size
    px = im.load()
    lx = max(0, x0 - 1)
    rx = min(w - 1, x1 + 1)
    ty = max(0, y0 - 1)
    by = min(h - 1, y1 + 1)
    span_x = max(1, rx - lx)
    span_y = max(1, by - ty)
    for y in range(y0, y1 + 1):
        cl = px[lx, y]
        cr = px[rx, y]
        fy = (y - ty) / span_y
        for x in range(x0, x1 + 1):
            fx = (x - lx) / span_x
            # Horizontal interpolation preserves vertical gradients cleanly; blend subtly with top/bottom
            ct = px[x, ty]
            cb = px[x, by]
            hx = tuple(cl[c] * (1.0 - fx) + cr[c] * fx for c in range(4))
            vy = tuple(ct[c] * (1.0 - fy) + cb[c] * fy for c in range(4))
            # Weight horizontal 75% (since banners/margins vary mostly vertically)
            px[x, y] = tuple(int(round(hx[c] * 0.75 + vy[c] * 0.25)) for c in range(4))


def render_ledger_bg(orig_im, is_help=False):
    """Localize cog_ledger_bg[_l].png and cog_help_bg[_l].png."""
    w, h = orig_im.size
    sc = w / 1125.0  # 1.0 for large, 0.8 for small
    out = orig_im.copy()

    # 1. Top leather header bar: seamless gradient erase of MERCHANTS' LEDGER + flanking diamonds
    hx0, hx1 = int(round(310 * sc)), int(round(815 * sc))
    hy0, hy1 = int(round(12 * sc)), int(round(43 * sc))
    _erase_smooth_rect(out, hx0, hy0, hx1, hy1)

    S = 2
    ov = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)

    title = "КУПЕЧЕСКАЯ КНИГА"
    f_title = _font(FONT_BOLD, 22 * sc * S)
    tr_title = 3.2 * sc * S
    tw = _tracked_width(draw, title, f_title, tr_title)
    mid_x = w * S / 2.0
    mid_y = 28 * sc * S
    _draw_tracked_text(
        draw, (mid_x, mid_y), title, f_title, COL_GOLD_HDR,
        tracking=tr_title, shadow=((1, 2), (18, 6, 4, 210)), anchor="mm"
    )
    # Draw matching flanking gold lines + diamonds
    line_gap = 16 * sc * S
    line_len = 62 * sc * S
    diam = 4.5 * sc * S
    for side in (-1, 1):
        x_in = mid_x + side * (tw / 2.0 + line_gap)
        x_out = x_in + side * line_len
        draw.line([(x_in, mid_y), (x_out, mid_y)], fill=COL_GOLD_HDR, width=max(2, int(round(1.4 * sc * S))))
        pts = [(x_out, mid_y - diam), (x_out + diam * 1.2, mid_y), (x_out, mid_y + diam), (x_out - diam * 1.2, mid_y)]
        draw.polygon(pts, fill=COL_GOLD_HDR)

    if not is_help:
        # 2. Bottom-left 'THIS TURN' header on cream box border (large: x=42..127, y=586..603)
        tx0, tx1 = int(round(40 * sc)), int(round(150 * sc))
        ty0, ty1 = int(round(586 * sc)), int(round(603 * sc))
        btile_x0, btile_w = int(round(160 * sc)), int(round(120 * sc))
        btile = orig_im.crop((btile_x0, ty0, btile_x0 + btile_w, ty1 + 1))
        out.paste(btile.crop((0, 0, tx1 - tx0 + 1, ty1 - ty0 + 1)), (tx0, ty0))

        # Open a clean seamless break in ONLY the horizontal border line behind 'ЗА ЭТОТ ХОД'
        f_sub = _font(FONT_BOLD, 11.5 * sc * S)
        sub_txt = "ЗА ЭТОТ ХОД"
        sub_tr = 1.2 * sc * S
        sub_w = _tracked_width(draw, sub_txt, f_sub, sub_tr)
        sx0 = 42 * sc * S
        sy_mid = 594.5 * sc * S
        # Erase border line smoothly (top half uses outer parchment, bottom half uses inner cream)
        gx0 = int(round((sx0 - 5 * sc * S) / S))
        gx1 = int(round((sx0 + sub_w + 6 * sc * S) / S))
        gy_mid = int(round(594.5 * sc))
        outer_col = orig_im.getpixel((int(round(200 * sc)), int(round(585 * sc))))
        inner_col = orig_im.getpixel((int(round(200 * sc)), int(round(605 * sc))))
        od = ImageDraw.Draw(out)
        od.rectangle([gx0, int(round(591 * sc)), gx1, gy_mid], fill=outer_col)
        od.rectangle([gx0, gy_mid + 1, gx1, int(round(598 * sc))], fill=inner_col)
        _draw_tracked_text(draw, (sx0, sy_mid), sub_txt, f_sub, COL_CRIMSON, tracking=sub_tr, anchor="lm")

        # 3. Bottom-right chart captions '10 turns ago' and 'now' (large: y=668..684, x=524..700)
        cx0, cx1 = int(round(522 * sc)), int(round(702 * sc))
        cy0, cy1 = int(round(667 * sc)), int(round(685 * sc))
        _erase_smooth_rect(out, cx0, cy0, cx1, cy1)
        f_ch = _font(FONT_REG, 11.0 * sc * S)
        draw.text((525 * sc * S, 675 * sc * S), "10 ходов назад", font=f_ch, fill=COL_INK_MID, anchor="lm")
        draw.text((697 * sc * S, 675 * sc * S), "сейчас", font=_font(FONT_BOLD, 11.0 * sc * S), fill=COL_CRIMSON, anchor="rm")

        # 4. Map edge labels sitting on clean margin backgrounds (seamless gradient erase!)
        for bx0, by0, bx1, by1, ru_lbl, align_xy, anc in [
            (468, 82, 574, 100, "северные леса", (570, 91), "rm"),
            (620, 476, 692, 495, "в Индию", (655, 485), "mm"),
        ]:
            _erase_smooth_rect(out, int(round(bx0 * sc)), int(round(by0 * sc)), int(round(bx1 * sc)), int(round(by1 * sc)))
            draw.text((align_xy[0] * sc * S, align_xy[1] * sc * S), ru_lbl, font=_font(FONT_REG, 11.5 * sc * S), fill=(88, 72, 56, 255), anchor=anc)

    out.alpha_composite(ov.resize((w, h), Image.Resampling.LANCZOS))
    return out


def render_legend(kind, orig_im):
    """Render cog_ledger_lg_{markets,power,prices,income}[_l].png preserving pixel-exact cropped icons."""
    w, h = orig_im.size
    sc = w / 680.0  # 1.0 for large, 0.8 for small
    S = 2
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ov = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    f = _font(FONT_REG, 13.0 * sc * S)
    cy = h * S / 2.0

    def crop_icon(x0_l, x1_l):
        return orig_im.crop((int(round(x0_l * sc)), 0, int(round(x1_l * sc)) + 1, h))

    if kind == "markets":
        items = [
            (crop_icon(5, 22), "ваш рынок"),
            (crop_icon(120, 136), "фактория"),
            (crop_icon(265, 275), "чужой рынок"),
            (crop_icon(379, 398), "выбран"),
            (crop_icon(464, 486), "дороги"),
        ]
        x = int(round(6 * sc))
        gap_ic = int(round(6 * sc))
        gap_item = int(round(18 * sc))
        for ic, lbl in items:
            out.alpha_composite(ic, (x, 0))
            tx = x + ic.width + gap_ic
            draw.text((tx * S, cy - 1), lbl, font=f, fill=COL_INK_DARK, anchor="lm")
            tw = int(round(draw.textlength(lbl, font=f) / S))
            x = tx + tw + gap_item

    elif kind == "power":
        prefix = "Ваша торговая мощь:"
        x = int(round(5 * sc))
        draw.text((x * S, cy - 1), prefix, font=f, fill=COL_INK_DARK, anchor="lm")
        x += int(round(draw.textlength(prefix, font=f) / S)) + int(round(14 * sc))
        items = [
            (crop_icon(155, 168), "нет"),
            (crop_icon(224, 239), "до 25%"),
            (crop_icon(353, 371), "до 50%"),
            (crop_icon(448, 469), "свыше 50%"),
        ]
        gap_ic = int(round(6 * sc))
        gap_item = int(round(16 * sc))
        for ic, lbl in items:
            out.alpha_composite(ic, (x, 0))
            tx = x + ic.width + gap_ic
            draw.text((tx * S, cy - 1), lbl, font=f, fill=COL_INK_DARK, anchor="lm")
            tw = int(round(draw.textlength(lbl, font=f) / S))
            x = tx + tw + gap_item

    elif kind == "prices":
        items = [
            (crop_icon(143, 156), "оч. дёшево"),
            (crop_icon(239, 253), "дёшево"),
            (crop_icon(311, 320), "норма"),
            (crop_icon(387, 400), "дорого"),
            (crop_icon(447, 461), "оч. дорого"),
        ]
        gap_ic = int(round(5 * sc))
        gap_item = int(round(15 * sc))
        total_w = sum(ic.width + gap_ic + int(round(draw.textlength(lbl, font=f) / S)) for ic, lbl in items) + gap_item * (len(items) - 1)
        x = max(int(round(4 * sc)), (w - total_w) // 2)
        for ic, lbl in items:
            out.alpha_composite(ic, (x, 0))
            tx = x + ic.width + gap_ic
            draw.text((tx * S, cy - 1), lbl, font=f, fill=COL_INK_DARK, anchor="lm")
            tw = int(round(draw.textlength(lbl, font=f) / S))
            x = tx + tw + gap_item

    elif kind == "income":
        ic = crop_icon(4, 60)
        x = int(round(5 * sc))
        out.alpha_composite(ic, (x, 0))
        tx = x + ic.width + int(round(10 * sc))
        lbl = "доход за ход с каждого рынка (города, области, фактории, флоты)"
        f_inc = _font(FONT_REG, 12.8 * sc * S)
        draw.text((tx * S, cy - 1), lbl, font=f_inc, fill=COL_INK_DARK, anchor="lm")

    out.alpha_composite(ov.resize((w, h), Image.Resampling.LANCZOS))
    return out


def _draw_section_rule(draw, w_s, y_s, text, sc, S):
    """Draw '——— SECTION HEADER ———' centered with crimson small-caps and thin gold lines."""
    f = _font(FONT_BOLD, 11.5 * sc * S)
    tr = 1.4 * sc * S
    tw = _tracked_width(draw, text, f, tr)
    mid = w_s / 2.0
    margin = 14 * sc * S
    gap = 10 * sc * S
    lw = max(2, int(round(1.2 * sc * S)))
    if mid - tw / 2.0 - gap > margin:
        draw.line([(margin, y_s), (mid - tw / 2.0 - gap, y_s)], fill=COL_RULE_GOLD, width=lw)
        draw.line([(mid + tw / 2.0 + gap, y_s), (w_s - margin, y_s)], fill=COL_RULE_GOLD, width=lw)
    _draw_tracked_text(draw, (mid, y_s), text, f, COL_CRIMSON, tracking=tr, anchor="mm")


def _draw_dropcap_heading(draw, x_s, y_base_s, text, sc, S):
    first = text[0].upper()
    rest = text[1:].upper()
    f_cap = _font(FONT_BOLD, 34 * sc * S)
    f_rest = _font(FONT_BOLD, 21 * sc * S)
    draw.text((x_s, y_base_s), first, font=f_cap, fill=COL_CRIMSON, anchor="ls")
    w_cap = draw.textlength(first, font=f_cap)
    _draw_tracked_text(draw, (x_s + w_cap + 2 * sc * S, y_base_s - 1 * sc * S), rest, f_rest, COL_INK_DARK, tracking=1.3 * sc * S, anchor="ls")


def render_section(kind, orig_im):
    """Render cog_ledger_sec_{market,mine,goods}[_l].png."""
    w, h = orig_im.size
    sc = w / 367.0  # 1.0 for large, 0.8 for small
    S = 2
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ov = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)

    if kind == "market":
        _draw_section_rule(draw, w * S, 145 * sc * S, "ТОВАРЫ ЭТОГО РЫНКА", sc, S)
        f_note = _font(FONT_REG, 11.5 * sc * S)
        draw.text((w * S / 2.0, 333 * sc * S), "сплошное кольцо: своё  ·  пунктир: привозное", font=f_note, fill=COL_INK_MID, anchor="mm")
        _draw_section_rule(draw, w * S, 351.5 * sc * S, "ДОРОГИ И ИХ СИЛА", sc, S)
        _draw_section_rule(draw, w * S, 509.5 * sc * S, "ТОРГОВАЯ МОЩЬ ЗДЕСЬ", sc, S)

    elif kind == "mine":
        _draw_dropcap_heading(draw, 14 * sc * S, 78 * sc * S, "Ваши рынки", sc, S)
        _draw_section_rule(draw, w * S, 124.5 * sc * S, "ОТКУДА ИДЁТ ТОРГОВЛЯ", sc, S)
        f_col = _font(FONT_REG, 12.5 * sc * S)
        draw.text((45 * sc * S, 144 * sc * S), "Рынок", font=f_col, fill=COL_INK_MID, anchor="lm")
        draw.text((226 * sc * S, 144 * sc * S), "Ваша доля", font=f_col, fill=COL_INK_MID, anchor="mm")
        draw.text((352 * sc * S, 144 * sc * S), "За ход", font=f_col, fill=COL_INK_MID, anchor="rm")
        draw.line([(14 * sc * S, 156 * sc * S), (353 * sc * S, 156 * sc * S)], fill=COL_RULE_GOLD, width=max(2, int(round(1.2 * sc * S))))

        # Preserve original bottom parchment box + 4 crisp icons (y=510..h-1), erase only English text inside!
        box_y0 = int(round(510 * sc))
        box = orig_im.crop((0, box_y0, w, h))
        out.alpha_composite(box, (0, box_y0))
        # Sample clean cream interior of bottom box
        cream = orig_im.getpixel((int(round(340 * sc)), int(round(522 * sc))))
        od = ImageDraw.Draw(out)
        # Erase right of the 4 icons (x=44..351, y=516..623) AND bottom footer text (x=19..351, y=623..671)
        od.rectangle([int(round(44 * sc)), int(round(516 * sc)), int(round(351 * sc)), int(round(623 * sc))], fill=cream)
        od.rectangle([int(round(19 * sc)), int(round(623 * sc)), int(round(351 * sc)), int(round(671 * sc))], fill=cream)

        f_b = _font(FONT_BOLD, 11.8 * sc * S)
        f_r = _font(FONT_REG, 11.8 * sc * S)
        tx = 47 * sc * S

        def draw_labeled(y_s, bold_part, reg_part, line2=None):
            draw.text((tx, y_s), bold_part, font=f_b, fill=COL_INK_DARK, anchor="lm")
            bw = draw.textlength(bold_part, font=f_b)
            draw.text((tx + bw + 3 * sc * S, y_s), reg_part, font=f_r, fill=COL_INK_DARK, anchor="lm")
            if line2:
                draw.text((tx, y_s + 14.5 * sc * S), line2, font=f_r, fill=COL_INK_DARK, anchor="lm")

        draw_labeled(528 * sc * S, "Ваш город:", "вы владеете самим рыночным городом.")
        draw_labeled(549 * sc * S, "Фактория:", "фондуко за рубежом; берёт долю здесь", "или направляет её домой.")
        draw_labeled(586 * sc * S, "Ваши области:", "торгуют здесь, но город чужой.")
        draw_labeled(609 * sc * S, "Ваш флот:", "корабли в этих водах берут долю,", "если нет войны с владельцем города.")
        # Bottom summary line
        fx = 22 * sc * S
        fy = 651 * sc * S
        p1 = "Ваша доля"
        draw.text((fx, fy), p1, font=f_b, fill=COL_INK_DARK, anchor="lm")
        w1 = draw.textlength(p1, font=f_b)
        draw.text((fx + w1 + 3 * sc * S, fy), "торговой мощи — ваша доля оборота.", font=f_r, fill=COL_INK_DARK, anchor="lm")

    elif kind == "goods":
        _draw_dropcap_heading(draw, 14 * sc * S, 78 * sc * S, "Товары", sc, S)
        f_col = _font(FONT_REG, 12.5 * sc * S)
        draw.text((18 * sc * S, 126 * sc * S), "Товар", font=f_col, fill=COL_INK_MID, anchor="lm")
        draw.text((110 * sc * S, 126 * sc * S), "Дешевле", font=f_col, fill=COL_INK_MID, anchor="lm")
        draw.text((233 * sc * S, 126 * sc * S), "Дороже", font=f_col, fill=COL_INK_MID, anchor="lm")
        draw.line([(14 * sc * S, 136 * sc * S), (353 * sc * S, 136 * sc * S)], fill=COL_RULE_GOLD, width=max(2, int(round(1.2 * sc * S))))
        _draw_section_rule(draw, w * S, 661.5 * sc * S, "НАЖМИТЕ НА ТОВАР ДЛЯ ЦЕН", sc, S)

    out.alpha_composite(ov.resize((w, h), Image.Resampling.LANCZOS))
    return out


def generate_all_localized_pngs(cogs_pack, gods_pack):
    """Return dict[pack_entry_path -> png_bytes] for all localized Cogs & Gods PNGs."""
    out = {}

    # 1. Cogs & Caravans PNGs (146 textures)
    for k, raw in sorted(cogs_pack.items()):
        if not k.endswith(".png"):
            continue
        bn = os.path.basename(k)

        if bn in ("cog_ledger_bg.png", "cog_ledger_bg_l.png"):
            im = render_ledger_bg(_from_png_bytes(raw), is_help=False)
            out[k] = _to_png_bytes(im)

        elif bn in ("cog_help_bg.png", "cog_help_bg_l.png"):
            im = render_ledger_bg(_from_png_bytes(raw), is_help=True)
            out[k] = _to_png_bytes(im)

        elif m := re.fullmatch(r"cog_ledger_tab_([123])_(on|sel)(_l)?\.png", bn):
            idx, st, _ = m.groups()
            im = _from_png_bytes(raw)
            sc = im.width / 110.0
            res = _render_centered_pill(
                im, TABS_RU[idx], is_sel=(st == "sel"),
                font_path=FONT_BOLD, font_ratio=0.38, tracking=1.0 * sc,
                pad_x=max(6, int(round(8 * sc))), pad_y=max(4, int(round(5 * sc)))
            )
            out[k] = _to_png_bytes(res)

        elif m := re.fullmatch(r"cog_ledger_mode_([1234])_(on|sel)(_l)?\.png", bn):
            idx, st, _ = m.groups()
            im = _from_png_bytes(raw)
            sc = im.width / 87.0
            res = _render_centered_pill(
                im, MODES_RU[idx], is_sel=(st == "sel"),
                font_path=FONT_BOLD, font_ratio=0.49, tracking=0.3 * sc,
                pad_x=max(10, int(round(13 * sc))), pad_y=max(3, int(round(4 * sc)))
            )
            out[k] = _to_png_bytes(res)

        elif m := re.fullmatch(r"cog_ledger_lg_(markets|power|prices|income)(_l)?\.png", bn):
            kind = m.group(1)
            res = render_legend(kind, _from_png_bytes(raw))
            out[k] = _to_png_bytes(res)

        elif m := re.fullmatch(r"cog_ledger_sec_(market|mine|goods)(_l)?\.png", bn):
            kind = m.group(1)
            res = render_section(kind, _from_png_bytes(raw))
            out[k] = _to_png_bytes(res)

        elif m := re.fullmatch(r"cog_ledger_hd_(\d{2})(_l)?\.png", bn):
            idx = int(m.group(1))
            if 1 <= idx <= len(MARKETS_RU):
                im = _from_png_bytes(raw)
                res = render_market_header(MARKETS_RU[idx - 1], im.size)
                out[k] = _to_png_bytes(res)

    # 2. Gods & Laws Plaques (93 textures)
    for k, raw in sorted(gods_pack.items()):
        if not k.endswith(".png") or "plaque" not in k.lower():
            continue
        bn = os.path.basename(k)
        norm = bn
        for pref in ("gl_kl_", "gl_k_", "gl_"):
            if norm.startswith(pref):
                norm = norm[len(pref):]
                break
        if norm in GODS_PLAQUES_RU:
            res = render_gods_plaque(_from_png_bytes(raw), GODS_PLAQUES_RU[norm])
            out[k] = _to_png_bytes(res)

    return out


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from build_trilogy_ru import read_pfh4, PACK_COGS, PACK_GODS

    cogs = read_pfh4(PACK_COGS)
    gods = read_pfh4(PACK_GODS)
    pngs = generate_all_localized_pngs(cogs, gods)
    print(f"Generated {len(pngs)} localized PNG textures!")

    # Compose visual preview screenshots to inspect with our own eyes!
    prev_dir = r"C:\Users\Ivan\.gemini\antigravity\brain\7647eb85-1d3e-441c-98ca-4acbaf3e15eb\scratch\png_preview"
    os.makedirs(prev_dir, exist_ok=True)

    # Preview 1: Full simulated Merchants' Ledger (Market tab composite!)
    def get_im(bn):
        for k, v in pngs.items():
            if os.path.basename(k) == bn:
                return _from_png_bytes(v)
        raise KeyError(bn)

    bg = get_im("cog_ledger_bg_l.png")
    # Composite tabs, modes, legend, section, and a long city header (Constantinople #26)
    bg.alpha_composite(get_im("cog_ledger_tab_1_sel_l.png"), (742, 56))
    bg.alpha_composite(get_im("cog_ledger_tab_2_on_l.png"), (856, 56))
    bg.alpha_composite(get_im("cog_ledger_tab_3_on_l.png"), (970, 56))
    bg.alpha_composite(get_im("cog_ledger_mode_1_sel_l.png"), (42, 514))
    bg.alpha_composite(get_im("cog_ledger_mode_2_on_l.png"), (134, 514))
    bg.alpha_composite(get_im("cog_ledger_mode_3_on_l.png"), (226, 514))
    bg.alpha_composite(get_im("cog_ledger_mode_4_on_l.png"), (318, 514))
    bg.alpha_composite(get_im("cog_ledger_lg_markets_l.png"), (28, 558))
    bg.alpha_composite(get_im("cog_ledger_sec_market_l.png"), (736, 56))
    bg.alpha_composite(get_im("cog_ledger_hd_26_l.png"), (750, 98))
    bg.save(os.path.join(prev_dir, "preview_ledger_market.png"))

    # Preview 2: All 3 section overlays + all 4 legends + sample market headers
    sec_sheet = Image.new("RGBA", (367 * 3 + 40, 860), (242, 232, 210, 255))
    for i, bn in enumerate(["cog_ledger_sec_market_l.png", "cog_ledger_sec_mine_l.png", "cog_ledger_sec_goods_l.png"]):
        sec_sheet.alpha_composite(get_im(bn), (10 + i * 377, 10))
    for i, bn in enumerate(["cog_ledger_lg_markets_l.png", "cog_ledger_lg_power_l.png", "cog_ledger_lg_prices_l.png", "cog_ledger_lg_income_l.png"]):
        sec_sheet.alpha_composite(get_im(bn), (10, 705 + i * 34))
    sec_sheet.alpha_composite(get_im("cog_ledger_hd_37_l.png"), (720, 705))  # Каир
    sec_sheet.alpha_composite(get_im("cog_ledger_hd_26_l.png"), (720, 755))  # Константинополь
    sec_sheet.alpha_composite(get_im("cog_ledger_hd_07_l.png"), (720, 805))  # Штральзунд
    sec_sheet.save(os.path.join(prev_dir, "preview_sections_and_legends.png"))

    # Preview 3: Sample localized Gods & Laws plaques
    p_sheet = Image.new("RGBA", (520, 360), (35, 35, 35, 255))
    sample_p = [
        "gl_k_inv_plaque_free.png", "gl_k_inv_plaque_royal.png", "gl_k_inv_plaque_interdict.png",
        "gl_k_abuna_plaque_present.png", "gl_k_heresy_plaque_preach.png", "gl_k_orth_plaque_throne_city.png",
        "gl_k_orth_plaque_grace_5.png", "gl_k_romuva_plaque_tier_1.png", "gl_k_tengri_plaque_angry.png",
        "gl_k_tengri_plaque_court.png",
    ]
    for idx, bn in enumerate(sample_p):
        r, c = divmod(idx, 2)
        p_sheet.alpha_composite(get_im(bn), (15 + c * 250, 15 + r * 42))
    p_sheet.save(os.path.join(prev_dir, "preview_gods_plaques.png"))
    print("Saved visual previews to", prev_dir)
