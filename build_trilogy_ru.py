#!/usr/bin/env python3
"""
Build !crowns_gods_cogs_rus.pack — Russian localization for the MK 1212 AD
campaign trilogy:
  - Crowns & Coffers (Workshop 3830713132)
  - Gods & Laws      (Workshop 3832978723)
  - Cogs & Caravans  (Workshop 3857726239)

Always reads the LATEST Workshop packs so Lua logic is 100% up to date,
translating all 3 .loc files and only player-facing string literals in Lua.
"""
import json
import os
import re
import struct
import sys

WS_ROOT = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\325610"
GAME_DATA = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"

PACK_CROWNS = os.path.join(WS_ROOT, "3830713132", "!crowns_and_coffers.pack")
PACK_GODS = os.path.join(WS_ROOT, "3832978723", "!gods_and_laws.pack")
PACK_COGS = os.path.join(WS_ROOT, "3857726239", "!cogs_and_caravans.pack")
PACK_OLD_RU = os.path.join(GAME_DATA, "!crowns_and_gods_rus.pack")

HERE = os.path.dirname(os.path.abspath(__file__))
DICT_DIR = os.path.join(HERE, "dicts")
OUT_PACK = os.path.join(HERE, "dist", "!crowns_gods_cogs_rus.pack")


def read_pfh4(path):
    entries = {}
    with open(path, "rb") as f:
        hdr = f.read(28)
        if len(hdr) < 28 or hdr[:4] != b"PFH4":
            raise ValueError(f"Not a PFH4 pack: {path}")
        _, ptype, idx_cnt, idx_sz, f_cnt, f_sz, _ = struct.unpack("<4sIIIIII", hdr)
        f.seek(28 + idx_sz)
        meta = []
        for _ in range(f_cnt):
            sz, = struct.unpack("<I", f.read(4))
            nm = bytearray()
            while True:
                b = f.read(1)
                if not b or b == b"\x00":
                    break
                nm.extend(b)
            meta.append((nm.decode("utf-8", "replace"), sz))
        for nm, sz in meta:
            entries[nm] = f.read(sz)
    return entries


def write_pfh4(path, entries_dict, pack_type=3):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    items = sorted(entries_dict.items(), key=lambda kv: kv[0].lower())
    file_index = bytearray()
    payload = bytearray()
    for name, data in items:
        name_b = name.replace("/", "\\").encode("utf-8") + b"\x00"
        file_index += struct.pack("<I", len(data)) + name_b
        payload += data
    header = struct.pack("<4sIIIIII", b"PFH4", pack_type, 0, 0, len(items), len(file_index), 0)
    with open(path, "wb") as f:
        f.write(header)
        f.write(file_index)
        f.write(payload)


def parse_loc(data):
    off = 10
    cnt, = struct.unpack_from("<I", data, off)
    off += 4
    out = []
    for _ in range(cnt):
        klen, = struct.unpack_from("<H", data, off); off += 2
        k = data[off:off + klen * 2].decode("utf-16-le"); off += klen * 2
        vlen, = struct.unpack_from("<H", data, off); off += 2
        v = data[off:off + vlen * 2].decode("utf-16-le"); off += vlen * 2
        flag = data[off]; off += 1
        out.append((k, v, flag))
    return out


def build_loc(rows):
    buf = bytearray(b"\xff\xfeLOC\x00\x01\x00\x00\x00")
    buf += struct.pack("<I", len(rows))
    for k, v, flag in rows:
        kb = k.encode("utf-16-le")
        vb = v.encode("utf-16-le")
        buf += struct.pack("<H", len(k)) + kb
        buf += struct.pack("<H", len(v)) + vb
        buf += bytes([flag])
    return bytes(buf)


# --- Complete .loc translations for new keys ---
GODS_LOC_NEW = {
    "effects_description_gl_effect_faith_diplomacy_christian": "Дипломатические отношения: %+n с христианскими фракциями",
    "dilemmas_localised_title_gl_dilemma_inv_see": "Вакантное епископство",
    "dilemmas_localised_description_gl_dilemma_inv_see": "Один из наших епископов скончался. Соборный капитул избрал одного из своих каноников, но у наших писцов есть собственный кандидат на кафедру.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_inv_seeFIRST": "Наш ставленник",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_inv_seeFIRST": "Поставить своего человека",
    "campaign_payload_ui_details_description_gl_payload_inv_see_first": "Доходы кафедры поступают в казну: 100 золота и по 20 за каждую нашу область. Благосклонность Папы: -1.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_inv_seeSECOND": "Выбор капитула",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_inv_seeSECOND": "Утвердить выбор капитула",
    "campaign_payload_ui_details_description_gl_payload_inv_see_second": "Рим утверждает кандидата капитула: благосклонность Папы +1 (до 7).",
    "dilemmas_localised_title_gl_dilemma_abuna_request": "Абуна",
    "dilemmas_localised_description_gl_dilemma_abuna_request": "Послы восточных христиан прибыли в Александрию с дарами. Они просят, чтобы коптский патриарх, живущий под нашей властью, рукоположил нового епископа для их церкви.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_abuna_requestFIRST": "Дозволить",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_abuna_requestFIRST": "Разрешить патриарху рукоположение",
    "campaign_payload_ui_details_description_gl_payload_abuna_request_first": "Мы оставляем себе половину их даров, а восточные христиане запомнят эту милость.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_abuna_requestSECOND": "Отказать",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_abuna_requestSECOND": "Отослать послов домой",
    "campaign_payload_ui_details_description_gl_payload_abuna_request_second": "Послы возвращаются домой со своими дарами.",
    "dilemmas_localised_title_gl_dilemma_abuna_nile": "Нил",
    "dilemmas_localised_description_gl_dilemma_abuna_nile": "Послы восточных христиан заявляют, что Нил берёт начало в горах их царя и тот может отвести его воды в сторону, если коптский патриарх под нашей властью не рукоположит для них епископа.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_abuna_nileFIRST": "Дозволить",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_abuna_nileFIRST": "Разрешить патриарху рукоположение",
    "campaign_payload_ui_details_description_gl_payload_abuna_nile_first": "Египет сохранит свои воды.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_abuna_nileSECOND": "Испытать угрозу",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_abuna_nileSECOND": "Посмеяться над угрозой",
    "campaign_payload_ui_details_description_gl_payload_abuna_nile_second": "Мы не поддаёмся угрозе: послы уходят ни с чем.",
    "dilemmas_localised_title_gl_dilemma_orth_church": "Собственная церковь",
    "dilemmas_localised_description_gl_dilemma_orth_church": "Послы православного государства принесли богатые дары и просят нашего патриарха возвысить их архиепископа, позволив ему самому рукополагать епископов.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_orth_churchFIRST": "Дозволить",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_orth_churchFIRST": "Возвысить их архиепископа",
    "campaign_payload_ui_details_description_gl_payload_orth_church_first": "Мы оставляем себе половину даров; их церковь больше не подчиняется нам.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_orth_churchSECOND": "Отказать",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_orth_churchSECOND": "Оставить их церковь под нашей властью",
    "campaign_payload_ui_details_description_gl_payload_orth_church_second": "Они в гневе увозят свои дары обратно.",
    "dilemmas_localised_title_gl_dilemma_tengri_islam": "Выбор хана",
    "dilemmas_localised_description_gl_dilemma_tengri_islam": "Мусульманские улемы просят хана принять ислам и позволить ему распространяться, как поступил Берке. Тенгрианство остаётся государственной верой (сменить её может лишь сам хан в окне фракции); через 20 лет древо вновь наполнится.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_tengri_islamFIRST": "Принять веру",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_tengri_islamFIRST": "Принять ислам",
    "campaign_payload_ui_details_description_gl_payload_tengri_islam_first": "На 20 лет: +15 к отношениям с мусульманскими фракциями, налоги +3%; шаманы сопротивляются (-2 к общественному порядку).",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_tengri_islamSECOND": "Отказать",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_tengri_islamSECOND": "Сохранить веру Неба",
    "campaign_payload_ui_details_description_gl_payload_tengri_islam_second": "На 5 лет шаманы ликуют (+2 к общественному порядку). Благосклонность этой веры падает до 60; она сможет просить снова через 10 лет.",
    "dilemmas_localised_title_gl_dilemma_tengri_nestorian": "Выбор хана",
    "dilemmas_localised_description_gl_dilemma_tengri_nestorian": "Несторианские священники просят хана принять восточное христианство и позволить ему распространяться, как поступил Берке. Тенгрианство остаётся государственной верой (сменить её может лишь сам хан в окне фракции); через 20 лет древо вновь наполнится.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_tengri_nestorianFIRST": "Принять веру",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_tengri_nestorianFIRST": "Принять восточное христианство",
    "campaign_payload_ui_details_description_gl_payload_tengri_nestorian_first": "На 20 лет: исследования +10%, торговля +15%, меньше религиозных волнений, +5 с христианами; шаманы сопротивляются (-2 к общественному порядку).",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_tengri_nestorianSECOND": "Отказать",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_tengri_nestorianSECOND": "Сохранить веру Неба",
    "campaign_payload_ui_details_description_gl_payload_tengri_nestorian_second": "На 5 лет шаманы ликуют (+2 к общественному порядку). Благосклонность этой веры падает до 60; она сможет просить снова через 10 лет.",
    "dilemmas_localised_title_gl_dilemma_tengri_orthodox": "Выбор хана",
    "dilemmas_localised_description_gl_dilemma_tengri_orthodox": "Православное духовенство просит хана принять православие и позволить ему распространяться, как поступил Берке. Тенгрианство остаётся государственной верой (сменить её может лишь сам хан в окне фракции); через 20 лет древо вновь наполнится.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_tengri_orthodoxFIRST": "Принять веру",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_tengri_orthodoxFIRST": "Принять православие",
    "campaign_payload_ui_details_description_gl_payload_tengri_orthodox_first": "На 20 лет: +15 к отношениям с православными фракциями, рост +1; шаманы сопротивляются (-2 к общественному порядку).",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_tengri_orthodoxSECOND": "Отказать",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_tengri_orthodoxSECOND": "Сохранить веру Неба",
    "campaign_payload_ui_details_description_gl_payload_tengri_orthodox_second": "На 5 лет шаманы ликуют (+2 к общественному порядку). Благосклонность этой веры падает до 60; она сможет просить снова через 10 лет.",
    "dilemmas_localised_title_gl_dilemma_tengri_catholic": "Выбор хана",
    "dilemmas_localised_description_gl_dilemma_tengri_catholic": "Латинские монахи просят хана принять католичество и позволить ему распространяться, как поступил Берке. Тенгрианство остаётся государственной верой (сменить её может лишь сам хан в окне фракции); через 20 лет древо вновь наполнится.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_tengri_catholicFIRST": "Принять веру",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_tengri_catholicFIRST": "Принять католичество",
    "campaign_payload_ui_details_description_gl_payload_tengri_catholic_first": "На 20 лет: +15 к отношениям с католическими фракциями, общественный порядок +1; шаманы сопротивляются (-2 к общественному порядку).",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_tengri_catholicSECOND": "Отказать",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_tengri_catholicSECOND": "Сохранить веру Неба",
    "campaign_payload_ui_details_description_gl_payload_tengri_catholic_second": "На 5 лет шаманы ликуют (+2 к общественному порядку). Благосклонность этой веры падает до 60; она сможет просить снова через 10 лет.",
    "dilemmas_localised_title_gl_dilemma_sword_call": "Зов халифа",
    "dilemmas_localised_description_gl_dilemma_sword_call": "Неверные объявили войну суннитскому государству. Халиф призывает свой Меч на защиту правоверных.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_sword_callFIRST": "Откликнуться на зов",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_sword_callFIRST": "Война с нападающими",
    "campaign_payload_ui_details_description_gl_payload_sword_call_first": "Война с нападающими и запрет на сепаратный мир с ними в течение года.",
    "cdir_events_dilemma_choice_details_localised_choice_title_gl_dilemma_sword_callSECOND": "Отказать",
    "cdir_events_dilemma_choice_details_localised_choice_label_gl_dilemma_sword_callSECOND": "Вернуть Меч халифу",
    "campaign_payload_ui_details_description_gl_payload_sword_call_second": "Мы отказываемся от зова, и Меч возвращается к халифу: 5 лет гнева улемов и запрет на получение Меча на 10 лет.",
}

COG_GOODS_RU = {
    "grain": ("Зерно", "Земледелие и скотоводство"),
    "wine": ("Вино", "Земледелие и скотоводство"),
    "oil": ("Оливковое масло", "Земледелие и скотоводство"),
    "salt": ("Соль", "Земледелие и скотоводство"),
    "wool": ("Шерсть", "Земледелие и скотоводство"),
    "timber": ("Лес", "Промышленность"),
    "iron": ("Железо", "Промышленность"),
    "lead": ("Свинец", "Промышленность"),
    "marble": ("Мрамор", "Промышленность"),
    "cloth": ("Сукно", "Промышленность"),
    "crafts": ("Ремесленные товары", "Промышленность"),
    "furs": ("Меха и кожа", "Торговля"),
    "dye": ("Красители и квасцы", "Торговля"),
    "silk": ("Шёлк", "Торговля"),
    "spice": ("Пряности", "Торговля"),
    "sugar": ("Сахар", "Торговля"),
    "gems": ("Драгоценные камни", "Торговля"),
    "gold": ("Золото", "Торговля"),
    "silver": ("Серебро", "Торговля"),
    "slaves": ("Рабы", "Торговля"),
}

COG_TIERS_RU = {
    "1": ("очень дёшево", "стоит крайне мало на местном рынке.", "приносит меньше дохода."),
    "2": ("дёшево", "стоит мало на местном рынке.", "приносит меньше дохода."),
    "4": ("дорого", "хорошо продаётся на местном рынке.", "приносит больше дохода."),
    "5": ("очень дорого", "отлично продаётся на местном рынке.", "приносит больше дохода."),
}

COG_LOC_EXTRA = {
    "message_event_text_text_mk_event_pope_favour_increase_primary_cog_ban_obey": "Послушание Святому Престолу",
    "message_event_text_text_mk_event_pope_favour_increase_secondary_cog_ban_obey": "Ваши купцы держатся подальше от портов сарацин, как повелел Святой Отец. Его благосклонность растёт.",
    "message_event_text_text_mk_event_pope_favour_decrease_primary_cog_ban_defy": "Торговля с сарацинами",
    "message_event_text_text_mk_event_pope_favour_decrease_secondary_cog_ban_defy": "Ваши купцы торгуют с сарацинами вопреки запрету Святого Отца. Его благосклонность падает.",
}


def translate_news_key(val, en_title, ru_title):
    if val.startswith(en_title):
        return ru_title + val[len(en_title):]
    return val


def translate_loc_pack(mod_name, raw_bytes, old_ru_map):
    rows = parse_loc(raw_bytes)
    out = []
    untranslated = 0
    for k, v, flag in rows:
        if k in old_ru_map:
            out.append((k, old_ru_map[k], flag))
            continue
        if mod_name == "crowns":
            nv = translate_news_key(v, "Crowns & Coffers", "Короны и казна")
            out.append((k, nv, flag))
            if nv == v and re.search(r"[A-Za-z]", v):
                untranslated += 1
        elif mod_name == "gods":
            if k in GODS_LOC_NEW:
                out.append((k, GODS_LOC_NEW[k], flag))
            else:
                nv = translate_news_key(v, "Gods & Laws", "Боги и законы")
                out.append((k, nv, flag))
                if nv == v and re.search(r"[A-Za-z]", v):
                    untranslated += 1
        elif mod_name == "cogs":
            if k in COG_LOC_EXTRA:
                out.append((k, COG_LOC_EXTRA[k], flag))
            elif k.startswith("effect_bundles_localised_title_cog_bundle_"):
                rest = k[len("effect_bundles_localised_title_cog_bundle_"):]
                gkey, tier = rest.rsplit("_", 1)
                g_ru, _ = COG_GOODS_RU[gkey]
                t_ru, _, _ = COG_TIERS_RU[tier]
                out.append((k, f"{g_ru}: {t_ru}", flag))
            elif k.startswith("effect_bundles_localised_description_cog_bundle_"):
                rest = k[len("effect_bundles_localised_description_cog_bundle_"):]
                gkey, tier = rest.rsplit("_", 1)
                g_ru, sector = COG_GOODS_RU[gkey]
                _, mkt_phrase, earn_phrase = COG_TIERS_RU[tier]
                out.append((k, f"{g_ru} из этой области {mkt_phrase} {sector} области {earn_phrase}", flag))
            else:
                nv = translate_news_key(v, "Cogs & Caravans", "Когги и караваны")
                out.append((k, nv, flag))
                if nv == v and re.search(r"[A-Za-z]", v):
                    untranslated += 1
    return build_loc(out), len(out), untranslated


# --- Safe token-level Lua string-literal replacer ---
STR_RE = re.compile(r'"((?:[^"\\]|\\.)*)"|\'((?:[^\'\\]|\\.)*)\'')


def is_log_line(code):
    s = code.strip()
    if re.search(r"\b(?:gl_log|fh2_log|cog_log|debug_log|log|trace|out|print)\s*\(", s, re.IGNORECASE):
        return True
    if any(tok in s for tok in ("find_uicomponent", "CreateComponent", "add_listener", "string.find", "string.match", "string.gsub", "apply_effect_bundle", "trigger_dilemma", "add_event_feed")):
        if "SetStateText" not in s and "SetTooltipText" not in s:
            return True
    return False


def escape_lua_string(s, quote):
    # s already preserves escape sequences like \n, \t from source if copied,
    # OR may contain raw newlines/quotes from JSON translation.
    # Normalize safely: convert raw \n -> \\n, raw \t -> \\t, escape unescaped quote.
    s = s.replace("\r\n", "\\n").replace("\n", "\\n").replace("\t", "\\t")
    # Escape unescaped quotes matching `quote`
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            out.append(c)
            out.append(s[i + 1])
            i += 2
            continue
        if c == quote:
            out.append("\\" + quote)
        else:
            out.append(c)
        i += 1
    return "".join(out)


def translate_lua_file(text, trans_map):
    out_lines = []
    replaced = 0
    for line in text.splitlines(keepends=True):
        # Find comment start outside strings
        in_q = None
        comment_pos = len(line)
        i = 0
        while i < len(line):
            c = line[i]
            if in_q:
                if c == "\\":
                    i += 2
                    continue
                if c == in_q:
                    in_q = None
            else:
                if c in ('"', "'"):
                    in_q = c
                elif c == "-" and i + 1 < len(line) and line[i + 1] == "-":
                    comment_pos = i
                    break
            i += 1
        code = line[:comment_pos]
        tail = line[comment_pos:]

        if is_log_line(code):
            out_lines.append(line)
            continue

        def _sub(m):
            nonlocal replaced
            if m.group(1) is not None:
                quote, raw = '"', m.group(1)
            else:
                quote, raw = "'", m.group(2)
            # Match either raw (with \n escapes) or unescaped
            tr = trans_map.get(raw)
            if tr is None:
                unesc = raw.replace("\\n", "\n").replace("\\t", "\t").replace('\\"', '"').replace("\\'", "'")
                tr = trans_map.get(unesc)
            if tr is None:
                return m.group(0)
            replaced += 1
            return quote + escape_lua_string(tr, quote) + quote

        new_code = STR_RE.sub(_sub, code)
        out_lines.append(new_code + tail)
    return "".join(out_lines), replaced


UTF8_LUA_HELPERS = """local function _ru_u8len(s)
\tlocal _, n = string.gsub(tostring(s or ""), "[^\\128-\\191]", "");
\treturn n;
end
local function _ru_u8sub(s, maxc)
\ts = tostring(s or "");
\tif maxc <= 0 then return "" end
\tlocal i, n, len = 1, 0, string.len(s);
\twhile i <= len do
\t\tlocal b = string.byte(s, i);
\t\tlocal step = (b < 128) and 1 or ((b < 224) and 2 or ((b < 240) and 3 or 4));
\t\tn = n + 1;
\t\tif n > maxc then return string.sub(s, 1, i - 1) end
\t\ti = i + step;
\tend
\treturn s;
end
local _RU_UP = {
\t["а"]="А",["б"]="Б",["в"]="В",["г"]="Г",["д"]="Д",["е"]="Е",["ё"]="Ё",["ж"]="Ж",
\t["з"]="З",["и"]="И",["й"]="Й",["к"]="К",["л"]="Л",["м"]="М",["н"]="Н",["о"]="О",
\t["п"]="П",["р"]="Р",["с"]="С",["т"]="Т",["у"]="У",["ф"]="Ф",["х"]="Х",["ц"]="Ц",
\t["ч"]="Ч",["ш"]="Ш",["щ"]="Щ",["ъ"]="Ъ",["ы"]="Ы",["ь"]="Ь",["э"]="Э",["ю"]="Ю",["я"]="Я"
};
local _RU_LO = {};
for lo, up in pairs(_RU_UP) do _RU_LO[up] = lo end
local function _ru_u8cap(s)
\ts = tostring(s or "");
\tif s == "" then return "" end
\tlocal b = string.byte(s, 1);
\tif b < 128 then return string.upper(string.sub(s, 1, 1))..string.sub(s, 2) end
\tlocal ch = string.sub(s, 1, 2);
\treturn (_RU_UP[ch] or ch)..string.sub(s, 3);
end
local function _ru_u8decap(s)
\ts = tostring(s or "");
\tif s == "" then return "" end
\tlocal b = string.byte(s, 1);
\tif b < 128 then return string.lower(string.sub(s, 1, 1))..string.sub(s, 2) end
\tlocal ch = string.sub(s, 1, 2);
\treturn (_RU_LO[ch] or ch)..string.sub(s, 3);
end
local function _ru_u8lower(s)
\ts = string.lower(tostring(s or ""));
\treturn (string.gsub(s, "[\\208\\209][\\128-\\191]", function(c) return _RU_LO[c] or c end));
end
local function _ru_u8upper(s)
\ts = string.upper(tostring(s or ""));
\treturn (string.gsub(s, "[\\208\\209][\\128-\\191]", function(c) return _RU_UP[c] or c end));
end
local function _ru_has_lower(s)
\ts = tostring(s or "");
\tif string.find(s, "%l") then return true end
\tfor c in string.gmatch(s, "[\\208\\209][\\128-\\191]") do if _RU_UP[c] then return true end end
\treturn false;
end
local function _ru_has_upper(s)
\ts = tostring(s or "");
\tif string.find(s, "%u") then return true end
\tfor c in string.gmatch(s, "[\\208\\209][\\128-\\191]") do if _RU_LO[c] then return true end end
\treturn false;
end
"""

# Keys that MUST NEVER be blindly replaced globally (internal enums, UI layout IDs, short prepositions)
FORBIDDEN_GLOBAL_KEYS = {
    "none", "now", "no", "free", "angry", "cross", " of ", " to ", "away",
    "\\n", ".\\n\\n", "\\n\\n", ".\\n", ",\\n", ")\\n", ").\\n",
}


def apply_utf8_lua_fixes(filename, text):
    """Patch byte-based string ops to UTF-8 Cyrillic-safe helpers + targeted per-file UI fixes."""
    base = filename.replace("/", "\\").lower()
    orig = text
    need_helpers = False

    if base.endswith("cog_ui.lua"):
        for old_expr, new_expr in [
            ('if string.len(text) <= n then return text end\n\n\treturn string.sub(text, 1, math.max(1, n - 2))..".."',
             'if _ru_u8len(text) <= n then return text end\n\n\treturn _ru_u8sub(text, math.max(1, n - 2))..".."'),
            ('if string.len(text) <= n then return text end\r\n\r\n\treturn string.sub(text, 1, math.max(1, n - 2))..".."',
             'if _ru_u8len(text) <= n then return text end\r\n\r\n\treturn _ru_u8sub(text, math.max(1, n - 2))..".."'),
            ("local n = math.floor(slot.w / G().char_w);", "local n = math.floor(slot.w / (G().char_w + 0.5));"),
            ("G().char_w * string.len(s)", "(G().char_w + 0.5) * _ru_u8len(s)"),
            ("g.char_w * string.len(item.words)", "(g.char_w + 0.5) * _ru_u8len(item.words)"),
            ("string.len(head) * g.char_w", "_ru_u8len(head) * (g.char_w + 0.5)"),
            ("string.len(line) * geo.char_w", "_ru_u8len(line) * (geo.char_w + 0.5)"),
            ("string.len(mine.head) * COG_LEDGER_GEOM.char_w", "_ru_u8len(mine.head) * (COG_LEDGER_GEOM.char_w + 0.5)"),
            ("g.char_w * string.len(it.words)", "(g.char_w + 0.5) * _ru_u8len(it.words)"),
            ("string.len(it.name) - math.ceil(over / g.char_w)", "_ru_u8len(it.name) - math.ceil(over / (g.char_w + 0.5))"),
            ("if string.len(name) > 14 and COG_MARKET_SHORT[m]", "if _ru_u8len(name) > 14 and COG_MARKET_SHORT[m]"),
            ("string.upper(string.sub(parts[1], 1, 1))..string.sub(parts[1], 2)", "_ru_u8cap(parts[1])"),
            ("string.lower(Cog_Good_Name(", "_ru_u8lower(Cog_Good_Name("),
            # Targeted Cogs UI display tables (safe: never touches internal enums)
            ('wp = "tolls",\n\traid = "raids", monopoly = "monopoly"}', 'wp = "пошлины",\n\traid = "набеги", monopoly = "монополия"}'),
            ('wp = "tolls",\r\n\traid = "raids", monopoly = "monopoly"}', 'wp = "пошлины",\r\n\traid = "набеги", monopoly = "монополия"}'),
            ('COG_KIND_SHORT = {market = "markets", region = "regions", priv = "posts", fleet = "fleets", wp = "tolls", raid = "raids",\n\tmonopoly = "monopoly"};',
             'COG_KIND_SHORT = {market = "рынки", region = "области", priv = "факт.", fleet = "флоты", wp = "пошлины", raid = "набеги",\n\tmonopoly = "монополия"};'),
            ('COG_KIND_SHORT = {market = "markets", region = "regions", priv = "posts", fleet = "fleets", wp = "tolls", raid = "raids",\r\n\tmonopoly = "monopoly"};',
             'COG_KIND_SHORT = {market = "рынки", region = "области", priv = "факт.", fleet = "флоты", wp = "пошлины", raid = "набеги",\r\n\tmonopoly = "монополия"};'),
            ('COG_LEVEL_WORDS = {"fondaco", "consulate", "quarter"};',
             'COG_LEVEL_WORDS = {"фондуко", "консульство", "квартал"};'),
            ('{kind = "rest", v = rest, name = "others", pct = pct(rest)}',
             '{kind = "rest", v = rest, name = "прочие", pct = pct(rest)}'),
            ('value = steers and "steers" or ', 'steers = steers, value = steers and "транз." or '),
            ('r.value == "steers"', 'r.steers'),
            ('{{"own", "town", "towns"}, {"post", "post", "posts"}, {"region", "region", "regions"}, {"fleet", "fleet", "fleets"}}',
             '{{"own", "город", "городов"}, {"post", "фактория", "факторий"}, {"region", "область", "областей"}, {"fleet", "флот", "флотов"}}'),
            ('#rows.." рынок"..((#rows == 1) and "" or "s")..": "',
             '"Рынки ("..#rows.."): "'),
            ('"Папский запрет на торговлю с сарацинами:"',
             '"Папский запрет торговли с сарацинами:"'),
            ('монет', 'золота'),
        ]:
            text = text.replace(old_expr, new_expr)
        need_helpers = (text != orig)

    elif base.endswith(("cog_message_box.lua", "fh2_message_box.lua", "gl_message_box.lua")):
        for old_expr, new_expr in [
            ("string.len(cur) + 1 + string.len(word)", "_ru_u8len(cur) + 1 + _ru_u8len(word)"),
            ("string.len(title)", "_ru_u8len(title)"),
            ("string.len(head)", "_ru_u8len(head)"),
            ("string.len(subtitle)", "_ru_u8len(subtitle)"),
            ("local w = string.len(word);", "local w = _ru_u8len(word);"),
            ("string.sub(title, 1, COG_MESSAGE_BOX_TITLE - 2)", "_ru_u8sub(title, COG_MESSAGE_BOX_TITLE - 2)"),
            ("string.sub(title, 1, GL_MESSAGE_BOX_TITLE - 2)", "_ru_u8sub(title, GL_MESSAGE_BOX_TITLE - 2)"),
            ("string.sub(title, 1, FH2_MESSAGE_BOX_TITLE - 2)", "_ru_u8sub(title, FH2_MESSAGE_BOX_TITLE - 2)"),
            ("string.upper(string.sub(word, 1, 1))..string.sub(word, 2)", "_ru_u8cap(word)"),
            ("string.lower(tostring(s or \"\"))", "_ru_u8lower(tostring(s or \"\"))"),
            ('string.find(head, "%l") == nil and string.find(head, "%u") ~= nil',
             'not _ru_has_lower(head) and _ru_has_upper(head)'),
            ('string.find(title, "%l") == nil', 'not _ru_has_lower(title)'),
            ("string.upper(title)", "_ru_u8upper(title)"),
        ]:
            text = text.replace(old_expr, new_expr)
        # Display dynamic News via the mod's own native paged dialogue box (ui/common ui/dialogue_box)
        # instead of emitting blank placeholder "Когги и караваны (1)\n.\n.\n." events that rely on
        # fragile GetStateText/events DOM scraping. Keeps all original listeners untouched (zero new hooks).
        if base.endswith("cog_message_box.lua"):
            P, U = "Cog", "COG"
        elif base.endswith("fh2_message_box.lua"):
            P, U = "Fh2", "FH2"
            # Crowns & Coffers ships only Fh2_Message_Box (no _Paged helper); inject UTF-8-aware
            # Fh2_Message_Box_Wrap / _Pages / _Paged mirroring Cog_Message_Box_Paged.
            fh2_paged = (
                "FH2_MESSAGE_BOX_WRAP = 36;\n"
                "FH2_MESSAGE_BOX_MAX_SINGLE = 7;\n"
                "FH2_MESSAGE_BOX_BODY_LINES = 5;\n"
                "FH2_MESSAGE_BOX_TITLE = 26;\n\n"
                "function Fh2_Message_Box_Wrap(text)\n"
                "\tlocal lines = {};\n"
                "\tfor para in string.gmatch(text..\"\\n\", \"([^\\n]*)\\n\") do\n"
                "\t\tlocal lead = string.match(para, \"^(%s*)\") or \"\";\n"
                "\t\tlocal cur = \"\";\n"
                "\t\tfor word in string.gmatch(para, \"%S+\") do\n"
                "\t\t\tif cur == \"\" then\n"
                "\t\t\t\tcur = lead..word;\n"
                "\t\t\telseif _ru_u8len(cur) + 1 + _ru_u8len(word) <= FH2_MESSAGE_BOX_WRAP then\n"
                "\t\t\t\tcur = cur..\" \"..word;\n"
                "\t\t\telse\n"
                "\t\t\t\ttable.insert(lines, cur);\n"
                "\t\t\t\tcur = word;\n"
                "\t\t\tend\n"
                "\t\tend\n"
                "\t\ttable.insert(lines, cur);\n"
                "\tend\n"
                "\treturn lines;\n"
                "end\n\n"
                "function Fh2_Message_Box_Pages(body)\n"
                "\tlocal pages = {};\n"
                "\tlocal i = 1;\n"
                "\tlocal size = FH2_MESSAGE_BOX_BODY_LINES;\n"
                "\twhile i <= #body do\n"
                "\t\twhile i <= #body and body[i] == \"\" do i = i + 1; end\n"
                "\t\tif i > #body then break; end\n"
                "\t\tlocal j = math.min(i + size - 1, #body);\n"
                "\t\tif j < #body and body[j + 1] ~= \"\" then\n"
                "\t\t\tfor k = j, math.max(i + 3, j - 2), -1 do\n"
                "\t\t\t\tif body[k + 1] == \"\" then j = k; break; end\n"
                "\t\t\tend\n"
                "\t\tend\n"
                "\t\tlocal page = {};\n"
                "\t\tfor k = i, j do table.insert(page, body[k]); end\n"
                "\t\twhile #page > 0 and page[#page] == \"\" do table.remove(page); end\n"
                "\t\ttable.insert(pages, page);\n"
                "\t\ti = j + 1;\n"
                "\tend\n"
                "\treturn pages;\n"
                "end\n\n"
                "function Fh2_Message_Box_Paged(text, on_accept, on_cancel, allow_cancel)\n"
                "\tif allow_cancel == nil then allow_cancel = true; end\n"
                "\tlocal title, rest = string.match(text, \"^([^\\n]*)\\n(.*)$\");\n"
                "\tlocal lines = Fh2_Message_Box_Wrap(text);\n"
                "\tif title == nil or #lines <= FH2_MESSAGE_BOX_MAX_SINGLE then\n"
                "\t\treturn Fh2_Message_Box(text, on_accept, on_cancel, allow_cancel);\n"
                "\tend\n"
                "\tif _ru_u8len(title) > FH2_MESSAGE_BOX_TITLE then\n"
                "\t\tlocal head = string.match(title, \"^([^:]+):\");\n"
                "\t\tif head and _ru_u8len(head) <= FH2_MESSAGE_BOX_TITLE then\n"
                "\t\t\ttitle = head;\n"
                "\t\telse\n"
                "\t\t\ttitle = _ru_u8sub(title, FH2_MESSAGE_BOX_TITLE - 2)..\"..\";\n"
                "\t\tend\n"
                "\tend\n"
                "\tlocal pages = Fh2_Message_Box_Pages(Fh2_Message_Box_Wrap(rest));\n"
                "\tlocal count = #pages;\n"
                "\tif count <= 1 then\n"
                "\t\treturn Fh2_Message_Box(text, on_accept, on_cancel, allow_cancel);\n"
                "\tend\n"
                "\tlocal show;\n"
                "\tshow = function(n)\n"
                "\t\tlocal body = table.concat(pages[n], \"\\n\");\n"
                "\t\tif n == count then\n"
                "\t\t\tFh2_Message_Box(title..\" (\"..n..\"/\"..count..\")\\n\"..body, on_accept, on_cancel, allow_cancel);\n"
                "\t\telse\n"
                "\t\t\tlocal footer = allow_cancel and \"Галочка: далее. Крестик: отмена.\" or \"Галочка: далее. Крестик: закрыть.\";\n"
                "\t\t\tFh2_Message_Box(title..\" (\"..n..\"/\"..count..\")\\n\"..body..\"\\n\"..footer,\n"
                "\t\t\t\tfunction() show(n + 1) end, allow_cancel and on_cancel or nil, true);\n"
                "\t\tend\n"
                "\tend\n"
                "\treturn show(1);\n"
                "end\n\n"
            )
            assert "FH2_NEWS_NAME =" in text, "Expected FH2_NEWS_NAME in fh2_message_box.lua"
            text = text.replace("FH2_NEWS_NAME =", fh2_paged + "FH2_NEWS_NAME =", 1)
        else:
            P, U = "Gl", "GL"
        old_show = (
            f"\tlocal ok, err = pcall(function()\n"
            f"\t\tcm:show_message_event(cm:get_local_faction(), key..\"_title\", key..\"_primary\", key..\"_secondary\", true, {U}_NEWS_PICTURE);\n"
            f"\tend);"
        )
        new_show = (
            f"\tlocal ok, err = pcall(function()\n"
            f"\t\tif cm and cm.is_ui_created then\n"
            f"\t\t\tlocal msg_body = body;\n"
            f"\t\t\tif subtitle and subtitle ~= \"\" and subtitle ~= title then\n"
            f"\t\t\t\tmsg_body = subtitle..\"\\n\\n\"..body;\n"
            f"\t\t\tend\n"
            f"\t\t\t{P}_Message_Box_Paged(title..\"\\n\"..msg_body, nil, nil, false);\n"
            f"\t\tend\n"
            f"\tend);"
        )
        assert old_show in text, f"Expected cm:show_message_event block in {base}"
        text = text.replace(old_show, new_show, 1)
        need_helpers = (text != orig)

    elif base.endswith("fh2_bank_finances.lua"):
        text = text.replace(
            'revenue = Fh2_Parse_Number(string.match(tooltip, "Income:%s*([%d%.,]+)"));',
            'revenue = Fh2_Parse_Number(string.match(tooltip, "Доход[^:]*:%s*([%d%.,]+)") or string.match(tooltip, "Income:%s*([%d%.,]+)"));',
        )
        text = text.replace(
            'expenses = Fh2_Parse_Number(string.match(tooltip, "Expenses:%s*([%d%.,]+)"));',
            'expenses = Fh2_Parse_Number(string.match(tooltip, "Расход[^:]*:%s*([%d%.,]+)") or string.match(tooltip, "Expenses:%s*([%d%.,]+)"));',
        )

    elif base.endswith("gl_faith_panel.lua"):
        for old_expr, new_expr in [
            ('if string.len(text) <= n then', 'if _ru_u8len(text) <= n then'),
            ('return string.sub(text, 1, n - 2).."..";', 'return _ru_u8sub(text, n - 2).."..";'),
        ]:
            text = text.replace(old_expr, new_expr)
        need_helpers = (text != orig)

    elif base.endswith("fh2_bank_ui.lua"):
        text = text.replace("(Crowns & Coffers)", "(Короны и казна)")

    elif base.endswith("fh2_bank_market.lua"):
        text = text.replace("string.sub(tostring(FH2_BANK_NEWS[i][2]), 1, 300)", "_ru_u8sub(tostring(FH2_BANK_NEWS[i][2]), 300)")
        need_helpers = (text != orig)

    elif base.endswith("gl_common.lua"):
        for old_expr, new_expr in [
            ("string.lower(string.sub(line, 1, 1))..string.sub(line, 2)", "_ru_u8decap(line)"),
            ("string.upper(level.name)", "_ru_u8upper(level.name)"),
            ('num(level.low).." to "..num(level.high)', 'num(level.low).."–"..num(level.high)'),
            ('string.gsub(text, "\\n?Click the [^\\n]*$", "")', 'string.gsub(text, "\\n?Нажмите[^\\n]*$", "")'),
        ]:
            text = text.replace(old_expr, new_expr)
        need_helpers = (text != orig)

    elif base.endswith("gl_islam_sword.lua"):
        text = text.replace("string.lower(string.sub(line, 1, 1))..string.sub(line, 2)", "_ru_u8decap(line)")
        need_helpers = (text != orig)

    elif base.endswith("gl_islam_kit.lua"):
        for old_expr, new_expr in [
            ('string.gsub(t, "Click to fold the scales away%.", "Click to close the Mizan.")',
             'string.gsub(t, "Нажмите, чтобы убрать весы%.", "Нажмите, чтобы закрыть Мизан.")'),
            ('string.gsub(t, "Click to open the scales%.", "Click to open the Mizan.")',
             'string.gsub(t, "Нажмите, чтобы открыть весы%.", "Нажмите, чтобы открыть Мизан.")'),
        ]:
            text = text.replace(old_expr, new_expr)

    elif base.endswith("gl_heresy_ui.lua"):
        text = text.replace('return c > 0 and tostring(c) or "free"', 'return c > 0 and tostring(c) or "даром"')

    elif base.endswith("gl_tengri.lua"):
        text = re.sub(
            r"string\.upper\(string\.sub\(([^,]+),\s*1,\s*1\)\)\.\.string\.sub\(\1,\s*2\)",
            r"_ru_u8cap(\1)",
            text,
        )
        text = text.replace('and "при дворе" or "away"', 'and "при дворе" or "вне двора"')
        text = text.replace('return "angry"', 'return "гнев"') if 'Gl_Tengri_Plaque' not in text else text
        need_helpers = "_ru_u8cap(" in text

    elif base.endswith("gl_balance.lua"):
        text = text.replace('"Floor raised"', '"Нижний порог повышен"')

    elif base.endswith("gl_romuva.lua"):
        text = re.sub(
            r"string\.upper\(string\.sub\(([^,]+),\s*1,\s*1\)\)\.\.string\.sub\(\1,\s*2\)",
            r"_ru_u8cap(\1)",
            text,
        )
        text = text.replace('Gl_Romuva_God_Bundle(name, 1)).." to "', 'Gl_Romuva_God_Bundle(name, 1)).." — "')
        text = text.replace('..Gl_Faith_Bundle_Line(Gl_Romuva_God_Bundle(name, 3)).."»; ничего', '..Gl_Faith_Bundle_Line(Gl_Romuva_God_Bundle(name, 3)).."; ничего')
        text = text.replace('GL_ROMUVA_PATRON.sacrifice.." ост."', 'GL_ROMUVA_PATRON.sacrifice.." дополнительно"')
        need_helpers = "_ru_u8cap(" in text

    if need_helpers:
        text = UTF8_LUA_HELPERS + "\n" + text

    return text, (text != orig)


def validate_lua_quotes_and_brackets(filename, text):
    """Verify every line has balanced string literals and file has balanced parens/braces/brackets."""
    stack = []
    pairs = {")": "(", "}": "{", "]": "["}
    in_long_comment = False
    for lineno, line in enumerate(text.splitlines(), 1):
        i = 0
        in_q = None
        while i < len(line):
            if in_long_comment:
                if line[i:i+2] == "]]":
                    in_long_comment = False
                    i += 2
                    continue
                i += 1
                continue
            c = line[i]
            if in_q:
                if c == "\\":
                    i += 2
                    continue
                if c == in_q:
                    in_q = None
                i += 1
                continue
            if line[i:i+4] == "--[[":
                in_long_comment = True
                i += 4
                continue
            if line[i:i+2] == "--":
                break
            if c in ('"', "'"):
                in_q = c
            elif c in "({[":
                stack.append((c, lineno))
            elif c in ")}]":
                if not stack or stack[-1][0] != pairs[c]:
                    raise SyntaxError(f"{filename}:{lineno}: unmatched {c}")
                stack.pop()
            i += 1
        if in_q is not None:
            raise SyntaxError(f"{filename}:{lineno}: unterminated string literal ({in_q})")
    if stack:
        raise SyntaxError(f"{filename}: unclosed {stack[-1][0]} from line {stack[-1][1]}")


def main():
    crowns = read_pfh4(PACK_CROWNS)
    gods = read_pfh4(PACK_GODS)
    cogs = read_pfh4(PACK_COGS)

    old_ru_crowns_loc = {}
    old_ru_gods_loc = {}
    if os.path.exists(PACK_OLD_RU):
        old_ru = read_pfh4(PACK_OLD_RU)
        if "text\\db\\crowns_and_coffers.loc" in old_ru:
            old_ru_crowns_loc = {k: v for k, v, _ in parse_loc(old_ru["text\\db\\crowns_and_coffers.loc"])}
        if "text\\db\\gods_and_laws.loc" in old_ru:
            old_ru_gods_loc = {k: v for k, v, _ in parse_loc(old_ru["text\\db\\gods_and_laws.loc"])}

    # Load merged Lua dictionaries (harvested base + per-mod new translations + v2 fixes)
    # Guard: strip \n/\t escapes before requiring >= 2 ASCII letters, and block forbidden enum/layout keys!
    trans_map = {}
    for fn in ["lua_harvested_en_ru.json", "ru_lua_crowns.json", "ru_lua_gods.json", "ru_lua_cogs.json", "ru_lua_v2_fixes.json"]:
        p = os.path.join(DICT_DIR, fn)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            clean_d = {}
            for k, v in d.items():
                if k in FORBIDDEN_GLOBAL_KEYS:
                    continue
                stripped = re.sub(r"\\[ntr\\\"']", "", k)
                if len(stripped.strip()) < 2 or not re.search(r"[A-Za-z]{2,}", stripped):
                    continue
                clean_d[k] = v
            trans_map.update(clean_d)
            print(f"Loaded {fn}: {len(clean_d)}/{len(d)} safe entries (merged={len(trans_map)})")
        else:
            print(f"WARNING: missing dict {p}")

    out_entries = {}

    # 1. Build all 3 .loc files
    for mname, pk, lpath, old_map in [
        ("crowns", crowns, "text\\db\\crowns_and_coffers.loc", old_ru_crowns_loc),
        ("gods", gods, "text\\db\\gods_and_laws.loc", old_ru_gods_loc),
        ("cogs", cogs, "text\\db\\cogs_and_caravans.loc", {}),
    ]:
        loc_bytes, total, untr = translate_loc_pack(mname, pk[lpath], old_map)
        out_entries[lpath] = loc_bytes
        print(f"LOC {lpath}: {total} keys, untranslated={untr}")

    # 2. Translate all Lua files that actually receive >= 1 replacement
    from translate_cogs_hbook import translate_cog_ledger_geom
    total_lua_files = 0
    total_replacements = 0
    for mname, pk in [("crowns", crowns), ("gods", gods), ("cogs", cogs)]:
        for k, raw in sorted(pk.items()):
            if not k.endswith(".lua"):
                continue
            if "geom_generated" in k:
                if k.replace("/", "\\").lower().endswith("cog_ledger_geom_generated.lua"):
                    txt = raw.decode("utf-8", "replace")
                    new_txt = translate_cog_ledger_geom(txt)
                    validate_lua_quotes_and_brackets(k, new_txt)
                    out_entries[k] = new_txt.encode("utf-8")
                    total_lua_files += 1
                continue
            txt = raw.decode("utf-8", "replace")
            new_txt, rep = translate_lua_file(txt, trans_map)
            new_txt, utf8_patched = apply_utf8_lua_fixes(k, new_txt)
            if rep > 0 or utf8_patched:
                validate_lua_quotes_and_brackets(k, new_txt)
                out_entries[k] = new_txt.encode("utf-8")
                total_lua_files += 1
                total_replacements += rep

    print(f"Translated {total_lua_files} Lua files ({total_replacements} string replacements), ALL syntax-validated!")

    # 3. Generate all 239 localized UI PNG textures (146 Cogs & Caravans + 93 Gods & Laws plaques)
    from render_trilogy_pngs import generate_all_localized_pngs
    png_entries = generate_all_localized_pngs(cogs, gods)
    out_entries.update(png_entries)
    print(f"Generated {len(png_entries)} localized UI PNG textures (Cogs & Caravans + Gods & Laws plaques)!")

    write_pfh4(OUT_PACK, out_entries)
    print(f"Wrote {OUT_PACK}: {len(out_entries)} entries, {os.path.getsize(OUT_PACK):,} bytes")


if __name__ == "__main__":
    main()
