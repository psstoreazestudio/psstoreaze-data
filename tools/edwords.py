# 14.4 (his 31.12 picks 100/2, 100/6): the lines of an edition's contents in Azerbaijani and Russian. PS Store gives them in English only.
# say(line, names) → [kind, az, ru, en]; kind "g" = the game itself, "" = something more. The add-on's own name stays as it is; a line that no rule
# knows stays in English in all three languages. tools/edwords.json = whole lines written by hand (they win).
import json, os, re
def clean(x): return re.sub(r"\s+", " ", re.sub(r"[™®©†‡]+", "", str(x or ""))).strip().strip("*>").strip().lstrip("- ").rstrip(".:").strip()
def key(x): return re.sub(r"[^a-z0-9]+", " ", clean(x).lower().replace("’", "").replace("'", "").replace("ö", "o").replace("ō", "o").replace("é", "e")).strip()
HAND = {}
try: HAND = {key(k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "edwords.json"))).items()}
except Exception as e: print("edwords.json", e)
def bare(x):
    k = " " + key(x) + " "
    k = re.sub(r" (for )?(ps4|ps5|playstation ?[45])( (and )?(ps4|ps5))?(?= )", "", k)
    return re.sub(r" (full game|base game|main game|digital base game|core game|game|full|standard edition)(?=$)", "", " " + k.strip()).strip()
def ordn(n):
    n = int(n); return str(n) + "-" + {0: "cı", 1: "ci", 2: "ci", 3: "cü", 4: "cü", 5: "ci", 6: "cı", 7: "ci", 8: "ci", 9: "cu"}[n % 10] if n % 10 or n == 0 else str(n) + "-" + {10: "cu", 20: "ci", 30: "cu", 40: "cı", 50: "ci"}.get(n, "cü")
def rpl(n, a, b, c):
    n = int(re.sub(r"\D", "", str(n)) or 0); return a if n % 10 == 1 and n % 100 != 11 else b if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else c
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
# what comes in numbers: pattern, az, (ru for 1, 2–4, 5+)
CNT = [(r"(?:psn |playstation (?:network )?)?avatars?", "avatar", ("аватар", "аватара", "аватаров")), (r"(?:operator |character |hero |camo |vehicle |new vehicle )?skins?", "görünüş", ("облик", "облика", "обликов")), (r"weapon skins?(?: from year \d)?", "silah görünüşü", ("облик оружия", "облика оружия", "обликов оружия")),
    (r"(?:character |chai |immersive |class |soldier |sackboy )*(?:outfits?|costumes?|suits?|class outfit packs?)(?: from year \d)?", "geyim", ("костюм", "костюма", "костюмов")), (r"(?:playable )?(?:dlc |unique )?(?:characters?|heroes|hero)", "personaj", ("персонаж", "персонажа", "персонажей")), (r"vehicles?", "avtomobil", ("автомобиль", "автомобиля", "автомобилей")), (r"cars?", "avtomobil", ("автомобиль", "автомобиля", "автомобилей")), (r"(?:new )?tracks", "trek", ("трасса", "трассы", "трасс")), (r"aircraft", "təyyarə", ("самолёт", "самолёта", "самолётов")), (r"airports", "hava limanı", ("аэропорт", "аэропорта", "аэропортов")),
    (r"(?:narrative )?(?:dlcs?|add-?ons?|official add-?ons?)", "əlavə", ("дополнение", "дополнения", "дополнений")), (r"cosmetic(?: item)?s?(?: packs)?", "bəzək əşyası", ("предмет оформления", "предмета оформления", "предметов оформления")), (r"(?:in-game )?items?", "əşya", ("предмет", "предмета", "предметов")), (r"missions?", "tapşırıq", ("задание", "задания", "заданий")), (r"(?:sackboy )?emotes?", "hərəkət", ("эмоция", "эмоции", "эмоций")), (r"(?:pvp |open world )*maps?", "xəritə", ("карта", "карты", "карт")), (r"armou?r sets?", "zireh dəsti", ("комплект брони", "комплекта брони", "комплектов брони")), (r"weapons?", "silah", ("оружие", "оружия", "единиц оружия")), (r"(?:new )?drivers", "sürücü", ("гонщик", "гонщика", "гонщиков")),
    (r"weapon packs", "silah paketi", ("набор оружия", "набора оружия", "наборов оружия")), (r"content packs", "əlavə paketi", ("набор материалов", "набора материалов", "наборов материалов")), (r"character packs", "personaj paketi", ("набор персонажей", "набора персонажей", "наборов персонажей"))]
MON = r"(?:v-?bucks|(?:fc|madden|nhl|college football|2xwoc|cod|skill|technique|mastery|efootball) (?:points?|coins?)|(?:rust|ancient|efootball|raider|creation|premium|ninja)? ?(?:coins?|tokens?|credits?)|vc|gold|cr|raritanium|ninjacoin|amber|helix credits|platinum|gems)"
T = lambda a, r: (a, r)
def rules(x):
    """(az, ru) or None"""
    s = x.strip(" -–•>*"); l = s.lower(); m = None
    def M(p): nonlocal m; m = re.fullmatch(p, s, re.I); return m
    q = lambda v: v.strip(" -–:“”\"*").strip()
    # early access
    if M(r"(?:up to )?(\d+)[- ](?:day|days)(?: (?:game|early|advanced?))* (?:unlock|access)") or M(r"early access \(up to (\d+) days?\)"): return T(m[1] + " gün erkən giriş", "Ранний доступ: " + m[1] + " " + rpl(m[1], "день", "дня", "дней"))
    if M(r"(\d+)[- ]hours?[- ](?:early|advanced?) access"): return T(m[1] + " saat erkən giriş", "Ранний доступ: " + m[1] + " " + rpl(m[1], "час", "часа", "часов"))
    if M(r"early access"): return T("Erkən giriş", "Ранний доступ")
    # passes
    if M(r"(?:.* )?(?:- )?year (\d+)(?: season)? pass"): return T(ordn(m[1]) + " ilin mövsüm bileti (Season Pass)", "Сезонный пропуск, год " + m[1])
    if M(r"(?:.*[:–-] )?season pass(?: (?:vol\. ?)?(\d))?") or M(r".* season pass (one|two|\d)?"): n = m[1] if m.re.groups else None; n = str(NUM.get((n or "").lower(), n)) if n else ""; return T("Mövsüm bileti (Season Pass" + (" " + n if n else "") + ")", "Сезонный пропуск (Season Pass" + (" " + n if n else "") + ")")
    if M(r".* season pass"): return T("Mövsüm bileti (Season Pass)", "Сезонный пропуск (Season Pass)")
    if M(r"(?:.* )?(?:- )?year (\d+)(?: season)? pass"): return T(ordn(m[1]) + " ilin mövsüm bileti", "Сезонный пропуск, год " + m[1])
    if M(r"(?:.*[:–-] |kcdii )?(?:story )?expansion pass"): return T("Əlavələr bileti (Expansion Pass)", "Пропуск на дополнения (Expansion Pass)")
    if M(r"(?:.* )?car pass"): return T("Avtomobil bileti (Car Pass)", "Автопропуск (Car Pass)")
    if M(r"(?:.* )?vip membership") or M(r"vip pass"): return T("VIP üzvlük", "VIP-членство")
    if M(r"character pass"): return T("Personaj bileti (Character Pass)", "Пропуск персонажей (Character Pass)")
    if M(r"(?:.* )?track pass (\d{4})") or M(r".* (\d{4}) track pass"): return T(m[1] + " trek bileti (Track Pass)", "Пропуск на трассы " + m[1] + " (Track Pass)")
    # music, art
    S = r"(?:(?:exclusive|official|original|digital|mini|game|selected|ost|music|full|the)[ -]*)*"
    if re.search(r"art ?book|art book", l) and re.search(r"soundtrack|\bost\b", l): return T("Rəqəmsal rəsm kitabı və musiqi albomu", "Цифровой артбук и саундтрек")
    if re.search(r"art gallery|art collection|concept art", l): return T("Rəsm qalereyası" + (" və musiqi" if "sound" in l else ""), "Галерея артов" + (" и саундтрек" if "sound" in l else ""))
    if re.search(r"soundtrack|original soundtrack|\bost\b", l) and "+" not in l and "wallpaper" not in l: return T("Musiqi albomu (soundtrack)", "Саундтрек")
    if re.search(r"art ?book|\bart book|the art of|art pack", l): return T("Rəqəmsal rəsm kitabı (artbook)", "Цифровой артбук")
    if re.search(r"digital comic", l): n = q(re.sub(r"(?i)digital comic(?: book)?:?", "", s)); return T("Rəqəmsal komiks" + (": " + n if n else ""), "Цифровой комикс" + (": " + n if n else ""))
    if M(r"(?:dynamic )?theme"): return T("PS4 üçün dinamik mövzu", "Динамическая тема для PS4")
    if M(r"wallpapers?(?: pack)?"): return T("Divar kağızları", "Обои")
    if re.search(r"^(?:psn|playstation (?:network )?|deathloop )?\s*avatars?(?: set.*)?$", l): return T("PSN avatarları", "Аватары PSN")
    # money
    if M(r"([\d,. ]+) (?:bonus )?(" + MON + r")(?: over (\d+) months)?(?: ?\(?.*(?:currency|credit)\)?)?"): n = m[1].replace(",", " ").strip(); w = q(m[2]); w = re.sub(r"\b([a-z])", lambda z: z[1].upper(), w) if w.islower() else w; return T(n + " " + w + (", " + m[3] + " aya" if m[3] else ""), n + " " + w + (" за " + m[3] + " " + rpl(m[3], "месяц", "месяца", "месяцев") if m[3] else ""))
    if M(r"free (\d+) (.+ coins)"): return T(m[1] + " " + m[2], m[1] + " " + m[2])
    # numbers of things
    n0 = re.match(r"(?i)^(\d+|one|two|three|four|five|six|seven|eight|nine|ten)x?\+? (?:(?:new|additional|exclusive|unique|bonus|extra|digital|huge|fully customizable|deluxe) )*(.+?)(?: \(early unlock\))?$", s)
    if n0:
        n = NUM.get(n0[1].lower(), n0[1])
        for p, a, r in CNT:
            if re.fullmatch(p, n0[2], re.I): return T(f"{n} {a}", f"{n} " + rpl(n, *r))
    if M(r"(kombat|fighter|character) pack ?(\d?)(?: \(.*\))?"): return T("Döyüşçü paketi" + (" " + m[2] if m[2] else "") if m[1].lower() != "character" else "Personaj paketi", ("Набор бойцов" if m[1].lower() != "character" else "Набор персонажей") + (" " + m[2] if m[2] else ""))
    if M(r"pre-?order bonus(?:es)?"): return T("Ön sifariş hədiyyəsi", "Бонус за предзаказ")
    if M(r"(.+?) story quest") or M(r"(.+?)(?: side)? quest(?: pack)?"): n = q(m[1]); return T("Tapşırıq: " + n, "Задание: " + n)
    if M(r"(.+?):? (?:- )?(?:major )?story (?:expansion|dlc|expansion dlc)") : n = q(m[1]); return T("Hekayə əlavəsi: " + n, "Сюжетное дополнение: " + n)
    if M(r"story (?:expansion|dlc|expansion dlc|dlc pack)"): return T("Hekayə əlavəsi", "Сюжетное дополнение")
    if M(r"(.+?) (?:story )?(?:expansion|campaign add on|chapter)(?: for ps5| included)?"): n = q(m[1]); return T("Əlavə: " + n, "Дополнение: " + n)
    if M(r"(?:bonus )?dlc:? (?:stories )?[-–:]? ?(.+)") and not M(r"dlcs? .*pass.*"): m = re.fullmatch(r"(?:bonus )?dlc:? (?:stories )?[-–:]? ?(.+)", s, re.I); n = q(m[1]); return T("Əlavə: " + n, "Дополнение: " + n)
    if M(r"(.+?) dlc"): n = q(m[1]); return T("Əlavə: " + n, "Дополнение: " + n)
    if M(r"(.+?) (?:weapon|shotgun|rifle) skins?(?: \(.*\))?"): n = q(m[1]); return T("Silah görünüşü: " + n, "Облик оружия: " + n)
    if M(r"(.+?) weapon skin (?:pack|set)"): n = q(m[1]); return T("Silah görünüşləri: " + n, "Облики оружия: " + n)
    if M(r"(.+?) skin (?:pack|set)"): n = q(m[1]); return T("Görünüşlər: " + n, "Облики: " + n)
    if M(r"(.+?) expansion pack"): n = q(m[1]); return T("Əlavə: " + n, "Дополнение: " + n)
    if M(r"expansion (\d)"): return T(ordn(m[1]) + " əlavə", "Дополнение " + m[1])
    if M(r"(.+?) (?:shield)"): return T("Qalxan: " + q(m[1]), "Щит: " + q(m[1]))
    if M(r"(.+?) (?:helmet|hat|cap)"): return T("Papaq: " + q(m[1]), "Головной убор: " + q(m[1]))
    if M(r"(.+?) mask"): return T("Maska: " + q(m[1]), "Маска: " + q(m[1]))
    if M(r"(.+?) (?:blades? handles?|axe grip|blade|staff|sword|smg|rifle|weapon|knife)"): return T("Silah: " + s, "Оружие: " + s)
    if M(r"weapon skins?"): return T("Silah görünüşləri", "Облики оружия")
    if M(r"character skins?|(?:additional )?skins"): return T("Görünüşlər", "Облики")
    if M(r"(.+?) skins?(?: for (.+))?"): n = q(m[1]) + (", " + m[2] if m[2] else ""); return T("Görünüş: " + n, "Облик: " + n)
    if M(r"skin:? (.+)"): return T("Görünüş: " + q(m[1]), "Облик: " + q(m[1]))
    if M(r"(?:exclusive |character |costume |simon's )*(?:outfit|costume|attire|clothing):? (.+)"): return T("Geyim: " + q(m[1]), "Костюм: " + q(m[1]))
    if M(r"(.+?) (?:custom )?(?:outfit|costume|attire|t-shirt|uniform|suit)(?: (?:set|pack))?(?: \(([^)]*)\))?"): n = q(m[1]) + (", " + m[2] if m[2] and not re.match(r"(?i)cosmetic", m[2]) else ""); return T("Geyim: " + n, "Костюм: " + n)
    if M(r"(.+?) armou?r(?: sets?)?(?: & weapons?(?: set)?)?"): n = q(m[1]); w = "weapon" in l; return T(("Zireh və silah: " if w else "Zireh: ") + n, ("Броня и оружие: " if w else "Броня: ") + n)
    if M(r"(.+?) (?:cosmetic|character cosmetic|cosmetics)(?: (?:pack|set|selection|collection|bundle))?"): n = q(m[1]); return T("Bəzək paketi: " + n, "Косметический набор: " + n)
    if M(r"(.+?) weapons?(?: sound)? (?:pack|set|bundle)"): n = q(m[1]); return T("Silah paketi: " + n, "Набор оружия: " + n)
    if M(r"(.+?) character pack"): n = q(m[1]); return T("Personaj paketi: " + n, "Набор персонажей: " + n)
    if M(r"(?:characters?): (.+)"): return T("Personaj: " + q(m[1]), "Персонаж: " + q(m[1]))
    if M(r"(?:exclusive |special )?avatar(?: frame)?: (.+)"): return T("Avatar: " + q(m[1]), "Аватар: " + q(m[1]))
    if M(r"(.+?) (?:vehicle|car) (?:pack|dlc)"): n = q(m[1]); return T("Avtomobil paketi: " + n, "Набор автомобилей: " + n)
    if M(r"starter pack|starter item pack|welcome pack"): return T("Başlanğıc paketi", "Стартовый набор")
    if M(r"(?:ultimate|deluxe|premium|special|gold|digital deluxe)(?: plus)?(?: edition| pack| bonus)+(?: (?:content|bonus|set|pack|includes))*|(?:deluxe|premium|ultimate) (?:pack|kit|bonus|upgrade pack|content pack|cosmetics pack|bonus content pack)|digital deluxe (?:upgrade|edition content)"): n = re.match(r"(?i)digital deluxe|\w+", s)[0].title(); return T(n + " əlavələri", "Дополнения " + n)
    if M(r"(.+?) (?:pack|bundle|kit|set|collection)(?: \(([^)]*)\))?"): n = q(m[1]); return T("Paket: " + n, "Набор: " + n)
    return None
def say(line, names=()):
    """names: the bare names of this game, the longest first"""
    x = clean(line); h = HAND.get(key(x)); en = x
    if h: return [h[2] if len(h) > 2 else "", h[0], h[1], en]
    b = bare(x)
    if re.fullmatch(r"(?i).+ for (?:ps[45](?:/ps[45])?)|.+ - master collection version", x): return ["n"] + [re.sub(r"(?i) for ps[45](?:/ps[45])?$| - master collection version$", "", x)] * 3
    if not b or b in names: return ["g", "Əsas oyun", "Основная игра", en]
    EDN = r"(?:\b(?:digital|deluxe|ultimate|premium|gold|complete|definitive|standard|enhanced|legendary|special|reloaded|royal|console|edition|remastered|goty|game of the year)\b\s*)+$"
    for n in names:   # another edition of the same game inside a bundle: a game, with its whole name
        if n and b.startswith(n + " ") and re.fullmatch(EDN, b[len(n) + 1:]): return ["n", x, x, en]
    if h is None:   # «Forza Horizon 6 Welcome Pack» on the page of Forza Horizon 6 is the «Welcome Pack»
        for n in names:
            p = r"[\W_]*".join(map(re.escape, n.split()))
            z = re.sub(r"(?i)^" + p + r"\b[\s:–—-]*", "", x) if n else x
            if z != x and len(z) > 3 and re.match(r"[A-Z(“\"]|\d", z):
                if not HAND.get(key(z)) and not rules(z) and re.search(r"[:–—-]\s*" + re.escape(z) + "$", x): return ["", "Əlavə: " + z, "Дополнение: " + z, en]
                x = z; break
    if HAND.get(key(x)): return say(x)
    r = rules(x)
    return ["", r[0], r[1], en] if r else ["", x, x, en]
