# Tomodachi Collection — українською

Фанатський український переклад гри **Tomodachi Collection** (Nintendo DS, Японія, 2009).
В основі англійський фан-переклад [CarlosA49/tomodachi-collection-english](https://github.com/CarlosA49/tomodachi-collection-english), дякуємо його авторам.

Перекладено тексти, шрифт (вузька українська кирилиця), клавіатуру введення (ЙЦУКЕН), графіку з текстом, вигуки міні-ігор та озвучку синтезатором мови.

## Як грати

1. Потрібен **власний** дамп японського ROM **v1.1 (Rev 1)**, MD5 `7AB6ACD97168F6D70E953A9C8057337C`. ROM у репозиторії немає і не буде.
2. Завантаж свіжий `.xdelta` з теки [`patches/`](patches) (зараз `tc_uk_v2.3.xdelta`).
3. Наклади патч через [xdelta UI](https://www.romhacking.net/utilities/598/), DeltaPatcher або `xdelta3 -d -s original.nds tc_uk.xdelta tc_uk.nds`.
4. На DSi/3DS запускай через TWiLightMenu++ з nds-bootstrap 2.16 або новішим. На емуляторі (melonDS) працює одразу.

## Що в репозиторії

| Тека | Вміст |
|---|---|
| `translation/` | `all.json` — повний переклад (файл BMG → id рядка → текст); `batch*.txt` — вихідні тексти пакетами (`id\|текст`, `/` = перенос); `fixes/` — правки після тестів; `speech.json` — рядки для синтезатора |
| `tools/` | Збірка: `build.py` (тексти + шрифт), `kbd.py` (клавіатура), `gfx/` (графіка), `tts/` (озвучка і хук для кириличних імен), `make_all.sh` (весь конвеєр) |
| `font/` | Намальовані гліфи кирилиці для шрифтів 8/10/12 px |
| `tts_research/` | Дослідження синтезатора мови: як українська передається катаканою |
| `patches/` | Готові патчі `.xdelta` для накладання на ROM |
| `CHECKLIST_DSi.md` | Що перевірити на реальній консолі |

## Збірка

```sh
python3 tools/build.py jp.nds translation/all.json s1.nds font   # 4-й аргумент обов'язковий
python3 tools/kbd.py s1.nds s2.nds
# далі див. tools/make_all.sh
```

Шляхи в `make_all.sh` поки що робочі (під наше середовище), їх треба підправити під себе.

## Правовий статус

Це некомерційний фанатський проєкт. Tomodachi Collection і всі пов'язані торговельні марки належать Nintendo. Репозиторій не містить ROM, графіки чи інших файлів гри: лише переклад, інструменти та патч.
