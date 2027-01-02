#!/usr/bin/env python3
"""Automated regression & QA verification suite for !crowns_gods_cogs_rus.pack."""
import re
import unittest
from build_trilogy_ru import read_pfh4, parse_loc, OUT_PACK, PACK_CROWNS, PACK_GODS, PACK_COGS


class TrilogyRuAuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ru = read_pfh4(OUT_PACK)
        cls.orig = {}
        for p in (PACK_CROWNS, PACK_GODS, PACK_COGS):
            cls.orig.update(read_pfh4(p))

    def get_lua(self, suffix):
        for k, v in self.ru.items():
            if k.lower().endswith(suffix.lower()):
                return v.decode("utf-8", "replace")
        self.fail(f"Lua file not found in RU pack: {suffix}")

    def test_all_three_loc_files_zero_untranslated(self):
        for lpath, expected_min in [
            ("text\\db\\crowns_and_coffers.loc", 128),
            ("text\\db\\gods_and_laws.loc", 454),
            ("text\\db\\cogs_and_caravans.loc", 284),
        ]:
            self.assertIn(lpath, self.ru)
            rows = parse_loc(self.ru[lpath])
            self.assertGreaterEqual(len(rows), expected_min)
            for k, v, _ in rows:
                # Every value must contain Cyrillic (no English-only leaks)
                self.assertRegex(v, r"[А-Яа-яЁё]", f"Untranslated LOC {lpath}:{k} = {v!r}")

    def test_zero_corrupt_newline_or_sentence_injections(self):
        for k, v in self.ru.items():
            if not k.endswith(".lua"):
                continue
            txt = v.decode("utf-8", "replace")
            self.assertNotIn('\\nОчагов: ', txt, f"Corrupt \\nОчагов: in {k}")
            self.assertNotIn('» на этом ходу.\\n\\n', txt, f"Corrupt sentence injection in {k}")

    def test_critical_enums_and_ui_layouts_untouched(self):
        # 1. gl_tengri.lua: "angry" enum must remain intact
        tengri = self.get_lua("gl_tengri.lua")
        self.assertIn('{"alone", "court", "angry", "chosen"}', tengri)
        self.assertNotIn('"гнев"', tengri)

        # 2. gl_investiture.lua: "free" enum must remain intact
        inv = self.get_lua("gl_investiture.lua")
        self.assertIn('{"royal", "free"}', inv)
        self.assertNotIn('"даром"', inv)

        # 3. cog_ui.lua: "now", "none", " of " technical tokens must remain intact
        cog = self.get_lua("cog_ui.lua")
        self.assertIn('"cog_ledger_ch_"..((i == g.ch_n) and "now" or "on")', cog)
        self.assertIn('or "none";', cog)
        self.assertIn('== " of " then', cog)
        self.assertNotIn("cog_ledger_ch_сейчас", cog)

        # 4. cog_core.lua / cog_world.lua must not mutate "none" enum
        for fn in ("cog_core.lua", "cog_world.lua"):
            for k, v in self.ru.items():
                if k.lower().endswith(fn):
                    self.assertNotIn('"нет"', v.decode("utf-8", "replace"))

        # 5. gl_heresy_ui.lua: "cross" component prefix must remain intact
        heresy_ui = self.get_lua("gl_heresy_ui.lua")
        self.assertNotIn('"крест"', heresy_ui)
        self.assertIn('return c > 0 and tostring(c) or "даром"', heresy_ui)

    def test_cogs_ui_complete_russian_and_compact_layout(self):
        cog = self.get_lua("cog_ui.lua")
        # All 5 tier words translated & compact
        self.assertIn('{"оч. дёш.", "дёшево", "норма", "дорого", "оч. дор."}', cog)
        # All kind/short/level tables translated
        self.assertIn('wp = "пошлины"', cog)
        self.assertIn('monopoly = "монополия"}', cog)
        self.assertIn('COG_LEVEL_WORDS = {"фондуко", "консульство", "квартал"};', cog)
        self.assertIn('name = "прочие"', cog)
        self.assertIn('value = steers and "транз." or ', cog)
        self.assertIn('{"own", "город", "городов"}', cog)
        self.assertNotIn('рынок"..((#rows == 1) and "" or "s")', cog)
        # Compact goods short names & non-overflowing headers/buttons
        self.assertNotIn('"Красители"', cog)
        self.assertIn('"Дешёвые и дорогие рынки сейчас"', cog)
        self.assertIn('"Соблюдать"', cog)
        self.assertIn('"Папский запрет торговли с сарацинами:"', cog)
        self.assertNotIn("монет", cog)
        # UTF-8 helpers present & used
        self.assertIn("local function _ru_u8len(", cog)
        self.assertIn("_ru_u8sub(text, math.max(1, n - 2))", cog)
        self.assertIn("_ru_u8cap(parts[1])", cog)
        self.assertIn("_ru_u8lower(Cog_Good_Name(", cog)
        self.assertIn("_ru_u8len(mine.head)", cog)

    def test_utf8_helpers_in_message_boxes_and_faith_panel(self):
        for fn in ("cog_message_box.lua", "fh2_message_box.lua", "gl_message_box.lua"):
            txt = self.get_lua(fn)
            self.assertIn("_ru_u8len(title)", txt, fn)
            self.assertIn("_ru_has_lower(head)", txt, fn)
            self.assertIn("_ru_has_upper(head)", txt, fn)
        fp = self.get_lua("gl_faith_panel.lua")
        self.assertIn("_ru_u8len(text) <= n", fp)
        self.assertIn('_ru_u8sub(text, n - 2)..".."', fp)
        bm = self.get_lua("fh2_bank_market.lua")
        self.assertIn("_ru_u8sub(tostring(FH2_BANK_NEWS[i][2]), 300)", bm)

    def test_high_and_medium_fixes_in_crowns_and_gods(self):
        gl_c = self.get_lua("gl_common.lua")
        self.assertIn('num(level.low).."–"..num(level.high)', gl_c)
        self.assertNotIn('" против "', gl_c)
        self.assertIn("_ru_u8decap(line)", gl_c)
        self.assertIn("_ru_u8upper(level.name)", gl_c)

        tengri = self.get_lua("gl_tengri.lua")
        self.assertIn('and "при дворе" or "вне двора"', tengri)
        self.assertIn('", благосклонность: "', tengri)
        self.assertNotIn('" дополнительно"', tengri)

        heresy = self.get_lua("gl_heresy.lua")
        self.assertNotIn('" preach in "', heresy)

        bank_ai = self.get_lua("fh2_bank_ai.lua")
        self.assertIn('" занимает "', bank_ai)

        bank_ui = self.get_lua("fh2_bank_ui.lua")
        self.assertNotIn("Crowns & Coffers", bank_ui)

    def test_localized_ui_png_textures_exact_dimensions(self):
        import io
        from PIL import Image
        png_keys = [k for k in self.ru if k.endswith(".png")]
        self.assertEqual(len(png_keys), 239, f"Expected 239 localized PNGs, got {len(png_keys)}")
        for k in png_keys:
            self.assertIn(k, self.orig, f"PNG key {k} does not match any original Workshop entry")
            im_ru = Image.open(io.BytesIO(self.ru[k]))
            im_orig = Image.open(io.BytesIO(self.orig[k]))
            self.assertEqual(im_ru.size, im_orig.size, f"Size mismatch for {k}: {im_ru.size} != {im_orig.size}")

    def test_cogs_guide_book_and_gl_balance_russian_plus_lua51_compile(self):
        import os, shutil, subprocess, tempfile
        geom = self.get_lua("cog_ledger_geom_generated.lua")
        self.assertIn("С ЧЕГО НАЧАТЬ", geom)
        self.assertIn("СОДЕРЖАНИЕ", geom)
        self.assertIn("ПАПСКИЙ ЗАПРЕТ", geom)
        self.assertIn("СОВЕТЫ ПРАВИТЕЛЮ", geom)
        self.assertIn('COG_HELP_TITLES = {"С чего начать"', geom)
        for bad in ("START HERE", "MARKETS AND ROADS", "THE POPE'S BAN", "What the ledger is for"):
            self.assertNotIn(bad, geom)

        gl_bal = self.get_lua("gl_balance.lua")
        self.assertIn('"Нижний порог повышен"', gl_bal)
        self.assertNotIn('"Floor raised"', gl_bal)

        for fname, pfx in [
            ("cog_message_box.lua", "Cog"),
            ("fh2_message_box.lua", "Fh2"),
            ("gl_message_box.lua", "Gl"),
        ]:
            mb = self.get_lua(fname)
            self.assertIn(f"function {pfx}_Message_Box_Paged(", mb)
            self.assertIn(f"{pfx}_Message_Box_Paged(title..", mb)
            self.assertNotIn("cm:show_message_event(", mb)
            self.assertNotIn("cog_news_diag.log", mb)
            self.assertNotIn("_Is_In_Event_Tree", mb)

        fin = self.get_lua("fh2_bank_finances.lua")
        self.assertIn("Доход", fin)
        self.assertIn("Расход", fin)

        luac = shutil.which("luac")
        lua = shutil.which("lua")
        self.assertIsNotNone(luac, "Expected Lua 5.1 luac on PATH")
        self.assertIsNotNone(lua, "Expected Lua 5.1 lua on PATH")
        luas = [(k, v) for k, v in sorted(self.ru.items()) if k.endswith(".lua")]
        self.assertGreaterEqual(len(luas), 35)
        with tempfile.TemporaryDirectory() as td:
            mb_paths = {}
            for idx, (k, v) in enumerate(luas):
                bn = os.path.basename(k)
                fp = os.path.join(td, f"{idx}_{bn}")
                with open(fp, "wb") as f:
                    f.write(v)
                rc = subprocess.run([luac, "-p", fp], capture_output=True, text=True)
                self.assertEqual(rc.returncode, 0, f"luac -p failed on {k}:\n{rc.stderr}")
                if bn in ("cog_message_box.lua", "fh2_message_box.lua", "gl_message_box.lua"):
                    mb_paths[bn] = fp

            # Real Lua 5.1 runtime test of Cog_News, Fh2_News, AND Gl_News (short + multi-page RU)!
            harness = r"""
local boxes = {}
function Cog_Log(m) if string.find(tostring(m), "ERROR", 1, true) then error("COG_ERR: "..m) end end
function Fh2_Log(m) if string.find(tostring(m), "ERROR", 1, true) then error("FH2_ERR: "..m) end end
function Gl_Log(m)  if string.find(tostring(m), "ERROR", 1, true) then error("GL_ERR: "..m) end end
function UIComponent(x) return x end
local function mk_cm()
    local cur_name = nil
    local dy_text = { SetStateText = function(_, t) table.insert(boxes, t) end }
    local ok_g = { SetVisible = function() end }
    local both_g = { SetVisible = function() end }
    local dlg = {
        Find = function(_, k)
            if k == "DY_text" then return dy_text elseif k == "both_group" then return both_g elseif k == "ok_group" then return ok_g end
        end,
        SetVisible = function() end, LockPriority = function() end, UnLockPriority = function() end, Visible = function() return false end,
    }
    local root = {
        CreateComponent = function(_, name) cur_name = name end,
        Find = function(_, k) if k == cur_name then return dlg end return nil end,
    }
    return {
        is_ui_created = true,
        ui_root = function() return root end,
        show_message_event = function() error("must not call show_message_event") end,
        add_listener = function() end,
        add_time_trigger = function() end,
        register_saving_game_callback = function() end,
        register_loading_game_callback = function() end,
    }
end
cm = mk_cm()
dofile(arg[1]); dofile(arg[2]); dofile(arg[3])
local long_ru = "Первая строка длинного торгового отчёта для проверки переноса.\n\nВторая строка о доходах рынков и новых караванах.\n\nТретья строка о положении дел в соседних землях.\n\nЧетвёртая строка о ценах на зерно, железо и соль."
Cog_News("Открыт новый путь: Лондон — Брюгге.", "Когги и караваны, 1212", "Купеческие письма")
Cog_News(long_ru, "Когги и караваны, 1212", "Купеческие письма")
Fh2_News("Банк Генуи одобрил заём в 2000 золота.", "Короны и казна", "Банкиры")
Fh2_News(long_ru, "Короны и казна", "Банкиры")
Gl_News("Папа благословил ваш поход.", "Боги и законы", "Церковные вести")
Gl_News(long_ru, "Боги и законы", "Церковные вести")
assert(#boxes == 6, "Expected 6 dialogue boxes created across Cog/Fh2/Gl, got "..#boxes)
"""
            hp = os.path.join(td, "news_rt.lua")
            with open(hp, "w", encoding="utf-8") as f:
                f.write(harness)
            rc = subprocess.run(
                [lua, hp, mb_paths["cog_message_box.lua"], mb_paths["fh2_message_box.lua"], mb_paths["gl_message_box.lua"]],
                capture_output=True, text=True,
            )
            self.assertEqual(rc.returncode, 0, f"Lua 5.1 News runtime test failed:\n{rc.stderr}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
