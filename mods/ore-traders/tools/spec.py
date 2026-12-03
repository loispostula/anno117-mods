"""Single source of truth for the mod: GUIDs, LineIds, names, ore lists, island and template choices.

Every vanilla GUID here was read from game update 3.0 (Steam build 26783132) config.rda assets.xml.
New GUIDs and LineIds use 2002000100-2002000199, inside the range 2.002.000.000-2.002.009.999 reserved for
Loïs Postula in the community registry github.com/anno-mods/GuidRanges (0.1.0 used the personal range and
collided with Pharos of Dubris).
"""

MOD_ID = "ore-traders-postula"
VERSION = "0.2.0"
DATA_DIR = "data/ore-traders"

DIFFICULTY_SETTINGS = "2002450"  # DifficultySettings: AvailableThirdParties, NormalAutoParticipants

# Vanilla Product GUIDs (all Product assets with StorageLevel Building, ProductCategory raw).
ORES = {
    "2085": "Coal", "2080": "Iron Ore", "2078": "Limestone", "2084": "Uncut Marble", "8563": "Minerals",
    "31697": "Gold Ore", "2091": "Silica", "2090": "Salt", "2079": "Silver Ore", "2100": "Tin Ore",
    "2099": "Copper Ore", "2101": "Granite Block",
}
PRODUCTION_PER_MINUTE = "1"
LIMIT = "50"

LANGS = ("brazilian", "english", "french", "german", "italian", "japanese", "korean", "polish",
         "russian", "simplified_chinese", "spanish", "traditional_chinese")

TRADERS = {
    "latium": {
        "region": "Roman",
        "trader": "2002000100", "harbour": "2002000101", "lighthouse": "2002000102", "random_island": "2002000103",
        "base_trader": "32777", "base_harbour": "33047", "base_lighthouse": "39476",  # Diana
        "base_tiers": ["", "43965", "43966", "43967"],  # Diana's OfferedGoods tier UnlockConditions
        # Own face: Portrait 38942 "Resident Roman Tier 3 (Equites)", used by no other participant
        # (the equites leased the Roman mines). Vanilla icon of that Portrait asset.
        "portrait": "38942",
        "portrait_icon": "data/ui/fhd/base/icon_content/portraits/portrait_resident_roman_tier3_eques.png",
        "ores": ["2085", "2080", "2078", "2084", "8563", "31697", "2091", "2090"],
        "city_region_tag": "Roman",
        "island": {
            "src": "data/base/provinces/roman/islands/3rdparty/roman_island_3rdparty_trader_01",
            "name": "ore_traders_latium",
            # 69186: Diana's campaign lighthouse (BaseAssetGUID 39476), hidden at start, no other reference.
            "remove": ["69186"],
        },
        "lines": {"name": "2002000105", "city": "2002000106", "description": "2002000107",
                  "harbour": "2002000108", "lighthouse": "2002000109"},
    },
    "albion": {
        "region": "Celtic",
        "trader": "2002000110", "harbour": "2002000111", "lighthouse": "2002000112", "random_island": "2002000113",
        "base_trader": "27124", "base_harbour": "37203", "base_lighthouse": "39478",  # Procurator Corvinus
        "base_tiers": ["", "43970", "43971", "43972", "109173", "109514", "109518"],
        # Own face: Portrait 38959 "Resident Celtic Tier 2 (Smith)", used by no other participant.
        "portrait": "38959",
        "portrait_icon": "data/ui/fhd/base/icon_content/portraits/portrait_resident_celtic_tier2_smith.png",
        "ores": ["2085", "2080", "2078", "2079", "2100", "2099", "2101", "2091"],
        "city_region_tag": "Celtic",
        "island": {
            "src": "data/base/provinces/celtic/islands/3rdparty/celtic_island_3rdparty_trader_01",
            "name": "ore_traders_albion",
            "remove": [],
        },
        "lines": {"name": "2002000115", "city": "2002000116", "description": "2002000117",
                  "harbour": "2002000118", "lighthouse": "2002000119"},
    },
}

# English, French, German proofread; the other languages are best effort.
NAMES = {
    "latium": {"name": "Metallarius", "city": "Fodinae"},
    "albion": {"name": "Gobannix", "city": "Dun Gobann"},
}
NAME_TRANSLIT = {  # proper names in non-Latin scripts
    "Metallarius": {"japanese": "メタラリウス", "korean": "메탈라리우스", "russian": "Металларий",
                    "simplified_chinese": "梅塔拉里乌斯", "traditional_chinese": "梅塔拉里烏斯"},
    "Fodinae": {"japanese": "フォディナエ", "korean": "포디나이", "russian": "Фодины",
                "simplified_chinese": "佛迪纳", "traditional_chinese": "佛迪納"},
    "Gobannix": {"japanese": "ゴバンニクス", "korean": "고반닉스", "russian": "Гобанникс",
                 "simplified_chinese": "戈班尼克斯", "traditional_chinese": "戈班尼克斯"},
    "Dun Gobann": {"japanese": "ダン・ゴバン", "korean": "둔 고반", "russian": "Дун-Гобан",
                   "simplified_chinese": "敦戈班", "traditional_chinese": "敦戈班"},
}
# Harbour / lighthouse patterns follow the vanilla texts of Diana's (-6908725590020596008, -6905309512970700006).
HARBOUR = {"english": "{g} Harbour", "french": "Port de {n}", "german": "Hafen von {n}", "italian": "Porto di {n}",
           "spanish": "Puerto de {n}", "brazilian": "Porto de {n}", "polish": "Port {g}", "russian": "Порт {g}",
           "japanese": "{n}の港", "korean": "{n}의 항구", "simplified_chinese": "{n}的港口",
           "traditional_chinese": "{n}的港口"}
LIGHTHOUSE = {"english": "{g} Lighthouse", "french": "Phare de {n}", "german": "Leuchtturm von {n}",
              "italian": "Faro di {n}", "spanish": "Faro de {n}", "brazilian": "Farol de {n}",
              "polish": "Latarnia morska {g}", "russian": "Маяк {g}", "japanese": "{n}の灯台",
              "korean": "{n}의 등대", "simplified_chinese": "{n}的灯塔", "traditional_chinese": "{n}的燈塔"}
DESCRIPTION = {
    "latium": {
        "english": "Metallarius leases the mines of Latium. From his island he sells coal, ores and stone to any governor who pays.",
        "french": "Metallarius loue les mines du Latium. Depuis son île, il vend charbon, minerais et pierre à tout gouverneur qui paie.",
        "german": "Metallarius pachtet die Minen Latiums. Von seiner Insel aus verkauft er Kohle, Erze und Stein an jeden Statthalter, der zahlt.",
        "italian": "Metallarius ha in concessione le miniere del Lazio. Dalla sua isola vende carbone, minerali e pietra a ogni governatore che paga.",
        "spanish": "Metallarius arrienda las minas del Lacio. Desde su isla vende carbón, minerales y piedra a cualquier gobernador que pague.",
        "brazilian": "Metallarius arrenda as minas do Lácio. De sua ilha, vende carvão, minérios e pedra a qualquer governador que pague.",
        "polish": "Metallarius dzierżawi kopalnie Lacjum. Ze swojej wyspy sprzedaje węgiel, rudy i kamień każdemu namiestnikowi, który zapłaci.",
        "russian": "Металларий арендует рудники Лация. Со своего острова он продаёт уголь, руду и камень любому наместнику, который платит.",
        "japanese": "メタラリウスはラティウムの鉱山を借り受けている。彼は自分の島から、代金を払う総督なら誰にでも石炭、鉱石、石材を売る。",
        "korean": "메탈라리우스는 라티움의 광산을 임차하고 있습니다. 그는 자기 섬에서 값을 치르는 총독이라면 누구에게나 석탄, 광석, 석재를 팝니다.",
        "simplified_chinese": "梅塔拉里乌斯承租了拉丁姆的矿山。他在自己的岛上向任何付钱的总督出售煤炭、矿石和石材。",
        "traditional_chinese": "梅塔拉里烏斯承租了拉丁姆的礦山。他在自己的島上向任何付錢的總督出售煤炭、礦石和石材。",
    },
    "albion": {
        "english": "Gobannix, a smith's son from the hills, trades the ores and stone of Albion with anyone who pays in silver.",
        "french": "Gobannix, fils de forgeron venu des collines, vend les minerais et la pierre d'Albion à quiconque paie en argent.",
        "german": "Gobannix, Sohn eines Schmieds aus den Hügeln, handelt mit Erzen und Stein aus Albion, mit jedem, der in Silber zahlt.",
        "italian": "Gobannix, figlio di un fabbro delle colline, commercia minerali e pietra di Albion con chiunque paghi in argento.",
        "spanish": "Gobannix, hijo de un herrero de las colinas, comercia con los minerales y la piedra de Albión con quien pague en plata.",
        "brazilian": "Gobannix, filho de um ferreiro das colinas, negocia os minérios e a pedra de Albion com quem pagar em prata.",
        "polish": "Gobannix, syn kowala ze wzgórz, handluje rudami i kamieniem Albionu z każdym, kto płaci srebrem.",
        "russian": "Гобанникс, сын кузнеца с холмов, торгует рудой и камнем Альбиона с каждым, кто платит серебром.",
        "japanese": "丘陵の鍛冶屋の息子ゴバンニクスは、銀で支払う者なら誰とでもアルビオンの鉱石と石材を取引する。",
        "korean": "언덕 출신 대장장이의 아들 고반닉스는 은으로 값을 치르는 누구와도 알비온의 광석과 석재를 거래합니다.",
        "simplified_chinese": "戈班尼克斯是来自山丘的铁匠之子，他与任何用银币付款的人交易阿尔比恩的矿石和石材。",
        "traditional_chinese": "戈班尼克斯是來自山丘的鐵匠之子，他與任何用銀幣付款的人交易阿爾比恩的礦石和石材。",
    },
}


GENITIVE = {  # English possessive, Polish and Russian genitive of the trader names
    "Metallarius": {"english": "Metallarius'", "polish": "Metallariusa", "russian": "Металлария"},
    "Gobannix": {"english": "Gobannix's", "polish": "Gobannixa", "russian": "Гобанникса"},
}


def proper(name, lang):
    return NAME_TRANSLIT.get(name, {}).get(lang, name)


def texts(lang):
    """[(LineId, text)] for one language."""
    out = []
    for key, t in TRADERS.items():
        n = proper(NAMES[key]["name"], lang)
        g = GENITIVE.get(NAMES[key]["name"], {}).get(lang, n)
        out += [(t["lines"]["name"], n), (t["lines"]["city"], proper(NAMES[key]["city"], lang)),
                (t["lines"]["description"], DESCRIPTION[key][lang]),
                (t["lines"]["harbour"], HARBOUR[lang].format(n=n, g=g)),
                (t["lines"]["lighthouse"], LIGHTHOUSE[lang].format(n=n, g=g))]
    return out


# Map templates: one Normal small slot becomes a third-party slot (IslandType 3) in each of these.
LAYOUTS = ("chain", "corners", "default", "donut", "rift")
DIFFS = ("easy", "medium", "hard")


def template_paths():
    out = []
    for lay in LAYOUTS:
        for d in DIFFS:
            n = f"roman_province_{lay}_01_{d}"
            out.append(f"data/base/provinces/roman/templates/pool/{n}/{n}.a7tinfo")
    for lay in LAYOUTS:
        for d in DIFFS:
            sep = "_dlc01_expanded" if lay == "rift" else "_dlc01expanded"  # vanilla spelling differs for rift
            n = f"roman_province_{lay}_01_{d}{sep}"
            out.append(f"data/dlc01/provinces/roman/templates/pool/{n}/{n}.a7tinfo")
    for lay in LAYOUTS:
        for d in DIFFS:
            n = f"celtic_province_{lay}_01_{d}"
            out.append(f"data/base/provinces/celtic/templates/pool/{n}/{n}.a7tinfo")
    return out


ISLAND_TYPE_THIRD_PARTY = 3
