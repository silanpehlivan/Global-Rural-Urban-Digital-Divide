"""Canonical 81-province table (plate code = ISO 3166-2:TR suffix) and robust name matching.

GADM 4.1 lacks ISO codes for 15 provinces and misspells some names (e.g. "Zinguldak", "Kinkkale");
BTK uses upper-case Turkish names with historical aliases ("İÇEL" = Mersin). Everything is keyed on
the plate code to make the three sources join reliably.
"""
from __future__ import annotations

import re
import unicodedata

PROVINCES: dict[int, str] = {
    1: "Adana", 2: "Adıyaman", 3: "Afyonkarahisar", 4: "Ağrı", 5: "Amasya", 6: "Ankara", 7: "Antalya", 8: "Artvin",
    9: "Aydın", 10: "Balıkesir", 11: "Bilecik", 12: "Bingöl", 13: "Bitlis", 14: "Bolu", 15: "Burdur", 16: "Bursa",
    17: "Çanakkale", 18: "Çankırı", 19: "Çorum", 20: "Denizli", 21: "Diyarbakır", 22: "Edirne", 23: "Elazığ",
    24: "Erzincan", 25: "Erzurum", 26: "Eskişehir", 27: "Gaziantep", 28: "Giresun", 29: "Gümüşhane", 30: "Hakkari",
    31: "Hatay", 32: "Isparta", 33: "Mersin", 34: "İstanbul", 35: "İzmir", 36: "Kars", 37: "Kastamonu",
    38: "Kayseri", 39: "Kırklareli", 40: "Kırşehir", 41: "Kocaeli", 42: "Konya", 43: "Kütahya", 44: "Malatya",
    45: "Manisa", 46: "Kahramanmaraş", 47: "Mardin", 48: "Muğla", 49: "Muş", 50: "Nevşehir", 51: "Niğde",
    52: "Ordu", 53: "Rize", 54: "Sakarya", 55: "Samsun", 56: "Siirt", 57: "Sinop", 58: "Sivas", 59: "Tekirdağ",
    60: "Tokat", 61: "Trabzon", 62: "Tunceli", 63: "Şanlıurfa", 64: "Uşak", 65: "Van", 66: "Yozgat",
    67: "Zonguldak", 68: "Aksaray", 69: "Bayburt", 70: "Karaman", 71: "Kırıkkale", 72: "Batman", 73: "Şırnak",
    74: "Bartın", 75: "Ardahan", 76: "Iğdır", 77: "Yalova", 78: "Karabük", 79: "Kilis", 80: "Osmaniye", 81: "Düzce",
}

# NUTS-1 (İBBS Düzey 1) regions - used for regional summaries in the dashboard
NUTS1: dict[str, list[int]] = {
    "TR1 İstanbul": [34], "TR2 Batı Marmara": [22, 39, 59, 10, 17], "TR3 Ege": [35, 9, 20, 48, 45, 3, 43, 64],
    "TR4 Doğu Marmara": [16, 26, 11, 41, 54, 81, 14, 77], "TR5 Batı Anadolu": [6, 42, 70],
    "TR6 Akdeniz": [7, 32, 15, 1, 33, 31, 46, 80], "TR7 Orta Anadolu": [71, 68, 51, 50, 40, 38, 58, 66],
    "TR8 Batı Karadeniz": [67, 78, 74, 37, 18, 57, 55, 60, 19, 5], "TR9 Doğu Karadeniz": [61, 52, 28, 53, 8, 29],
    "TRA Kuzeydoğu Anadolu": [25, 24, 69, 4, 36, 76, 75], "TRB Ortadoğu Anadolu": [44, 23, 12, 62, 65, 49, 13, 30],
    "TRC Güneydoğu Anadolu": [27, 2, 79, 63, 21, 47, 72, 73, 56],
}
PLATE_TO_NUTS1: dict[int, str] = {p: r for r, ps in NUTS1.items() for p in ps}

_ALIASES: dict[str, int] = {"icel": 33, "kmaras": 46, "kahramanmaras": 46, "afyon": 3, "zinguldak": 67,
                            "kinkkale": 71, "kirikkale": 71, "gumushane": 29, "gumushane ": 29}


def normalize_name(name: str) -> str:
    """'K.MARAŞ ' -> 'kmaras', 'İÇEL' -> 'icel' (Turkish-aware ASCII folding)."""
    s = str(name).strip().replace("İ", "I").replace("ı", "i").replace("I", "i")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z]", "", s)


_INDEX: dict[str, int] = {normalize_name(v): k for k, v in PROVINCES.items()}
_INDEX.update({normalize_name(k): v for k, v in _ALIASES.items()})


def plate_from_name(name: str) -> int | None:
    return _INDEX.get(normalize_name(name))


def iso_code(plate: int) -> str:
    return f"TR-{int(plate):02d}"


def load_province_polygons(path):
    """GADM level-1 GeoJSON -> GeoDataFrame with il_kodu, il_adi, region_code (ISO 3166-2), nuts1."""
    import geopandas as gpd

    g = gpd.read_file(path)
    g["il_kodu"] = [int(iso[3:]) if isinstance(iso, str) and iso.startswith("TR-") else plate_from_name(n)
                    for iso, n in zip(g["ISO_1"], g["NAME_1"])]
    if g["il_kodu"].isna().any() or g["il_kodu"].nunique() != 81:
        missing = sorted(set(PROVINCES) - set(g["il_kodu"].dropna().astype(int)))
        raise ValueError(f"Province matching failed; missing plates: {missing}")
    g["il_kodu"] = g["il_kodu"].astype(int)
    g["il_adi"] = g["il_kodu"].map(PROVINCES)
    g["region_code"] = g["il_kodu"].map(iso_code)
    g["nuts1"] = g["il_kodu"].map(PLATE_TO_NUTS1)
    g = g.to_crs("EPSG:4326")
    g["area_km2"] = g.to_crs("EPSG:6933").area / 1e6
    return g[["il_kodu", "il_adi", "region_code", "nuts1", "area_km2", "geometry"]].sort_values("il_kodu") \
        .reset_index(drop=True)
