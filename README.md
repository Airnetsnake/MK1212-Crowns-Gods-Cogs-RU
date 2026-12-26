# Русификатор для трилогии модов MK 1212 AD: Crowns & Coffers, Gods & Laws, Cogs & Caravans

Актуальный объединённый русификатор (`!crowns_gods_cogs_rus.pack`) для трёх кампанийных модов **Total War: ATTILA — Medieval Kingdoms 1212 AD** (работает как на 32-битной версии, так и на 64-битной **ATTILA Enhanced Edition + RBO_x64**):

- **Crowns & Coffers** (Steam Workshop `3830713132`) — *Короны и казна* (банки, займы, кредиторы, дефолты)
- **Gods & Laws** (Steam Workshop `3832978723`) — *Боги и законы* (инвеститура, ереси, православие, абуна, ромува, тенгрианство, ислам и Меч халифа)
- **Cogs & Caravans** (Steam Workshop `3857726239`) — *Когги и караваны* (торговые рынки, дороги, товары, фактории, флоты, папский запрет торговли)

## Особенности сборки
- Переведены **все 3 файла `.loc`** (`crowns_and_coffers.loc` — 128 ключей, `gods_and_laws.loc` — 454 ключа, `cogs_and_caravans.loc` — 284 ключа).
- Все `.lua`-файлы пересобраны строго **на базе последних версий скриптов из Steam Workshop** (без отката логики на старые версии, в отличие от устаревшего `!crowns_and_gods_rus.pack` от 06.12).
- Переведены только пользовательские строки (интерфейс, окна событий, дилеммы, подсказки, справочник); отладочные логи и внутренние ключи не затронуты.
- Все пропатченные `.lua`-скрипты прошли автоматическую проверку баланса строковых литералов и скобок.

## Установка
1. Скачайте `!crowns_gods_cogs_rus.pack` из раздела **Releases**.
2. Скопируйте файл в папку `data\` игры:
   `C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\!crowns_gods_cogs_rus.pack`
3. В лаунчере (ATTILA EE / Mod Manager) поставьте `!crowns_gods_cogs_rus.pack` **ВЫШЕ** всех трёх оригинальных модов:
   ```text
   mod "!crowns_gods_cogs_rus.pack";
   mod "!crowns_and_coffers.pack";
   mod "!gods_and_laws.pack";
   mod "!cogs_and_caravans.pack";
   ```
4. Старый `!crowns_and_gods_rus.pack` необходимо **выключить**.

## Пересборка из исходников
Если авторы обновят любой из трёх модов в Workshop, достаточно заново запустить:
```bash
python build_trilogy_ru.py
```
Скрипт прочитает свежие `.pack`-файлы из Steam Workshop, применит словари из `dicts/` и соберёт обновлённый `dist\!crowns_gods_cogs_rus.pack`.
