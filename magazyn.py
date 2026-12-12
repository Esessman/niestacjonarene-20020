import random
import pandas as pd

# 25 części do Saaba 9-5 wraz z cenami katalogowymi (PLN)
DOMYSLNE_CZESCI: list[tuple[str, float]] = [
    ("Kaseta zapłonowa DI (B205/B235)", 490.00),
    ("Pompa paliwa w zbiorniku", 360.00),
    ("Czujnik położenia wału korbowego (CKP)", 185.00),
    ("Zawór obejściowy turbosprężarki (CBV)", 140.00),
    ("Zawór sterujący ciśnieniem doładowania (BPC / T7)", 165.00),
    ("Przepływomierz powietrza MAF", 320.00),
    ("Tarcza hamulcowa przednia 308 mm", 220.00),
    ("Klocki hamulcowe przód (kpl.)", 145.00),
    ("Tarcza hamulcowa tylna 286 mm", 130.00),
    ("Klocki hamulcowe tył (kpl.)", 95.00),
    ("Łącznik stabilizatora przód", 65.00),
    ("Tuleja wahacza przedniego tylna", 85.00),
    ("Sworzeń wahacza przedniego", 70.00),
    ("Amortyzator przedni", 260.00),
    ("Amortyzator tylny", 210.00),
    ("Filtr kabinowy z węglem aktywnym", 75.00),
    ("Filtr powietrza silnika", 55.00),
    ("Filtr oleju silnikowego", 35.00),
    ("Świeca zapłonowa irydowa (szt.)", 48.00),
    ("Termostat układu chłodzenia 89°C", 68.00),
    ("Pompa wody B205/B235", 175.00),
    ("Rolka prowadząca paska wielorowkowego", 60.00),
    ("Pasek wielorowkowy osprzętu", 52.00),
    ("Czujnik temperatury cieczy chłodzącej (ECT)", 58.00),
    ("Siłownik centralnego zamka drzwi", 125.00),
]


def _waliduj_ilosc(n: int) -> int:
    """Sprawdza, czy ilość jest liczbą całkowitą większą od zera."""
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("Ilość musi być liczbą całkowitą większą od 0.")
    return n


def _waliduj_cene(cena: float) -> float:
    """Sprawdza, czy cena jest liczbą nieujemną."""
    if isinstance(cena, bool) or not isinstance(cena, (int, float)):
        raise ValueError("Cena musi być liczbą.")
    cena_float = round(float(cena), 2)
    if cena_float < 0.0:
        raise ValueError("Cena nie może być ujemna.")
    return cena_float


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny DataFrame (~100 szt. łącznie) z częściami do Saaba 9-5."""
    rng = random.Random(seed)
    # Dla 25 pozycji zakres 2..6 daje średnio 4 szt. na pozycję (~100 szt. łącznie)
    wiersze = [
        {
            "nazwa": nazwa,
            "liczba": int(rng.randint(2, 6)),
            "cena": _waliduj_cene(cena),
        }
        for nazwa, cena in DOMYSLNE_CZESCI
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba", "cena"])
    df["nazwa"] = df["nazwa"].astype("string")
    df["liczba"] = df["liczba"].astype("int64")
    df["cena"] = df["cena"].astype("float64")
    return df


def przyjecie(
    df: pd.DataFrame,
    nazwa: str,
    n: int,
    cena: float | None = None,
) -> pd.DataFrame:
    """Rejestruje przyjęcie części na kopii DataFrame i zwraca nowy DataFrame."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa części nie może być pusta.")
    ilosc = _waliduj_ilosc(n)

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa_czyszczona

    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + ilosc
        if cena is not None:
            nowy_df.loc[maska, "cena"] = _waliduj_cene(cena)
    else:
        cena_nowa = _waliduj_cene(cena if cena is not None else 100.00)
        nowy_wiersz = pd.DataFrame(
            [{"nazwa": nazwa_czyszczona, "liczba": ilosc, "cena": cena_nowa}],
            columns=["nazwa", "liczba", "cena"],
        )
        nowy_wiersz["nazwa"] = nowy_wiersz["nazwa"].astype("string")
        nowy_wiersz["liczba"] = nowy_wiersz["liczba"].astype("int64")
        nowy_wiersz["cena"] = nowy_wiersz["cena"].astype("float64")
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Rejestruje wydanie części na kopii DataFrame i zwraca nowy DataFrame."""
    nazwa_czyszczona = nazwa.strip()
    ilosc = _waliduj_ilosc(n)

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa_czyszczona

    if not maska.any():
        raise ValueError(f"Część '{nazwa_czyszczona}' nie istnieje w magazynie Saab 9-5.")

    stan_obecny = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if ilosc > stan_obecny:
        raise ValueError(
            f"Za mało części '{nazwa_czyszczona}': dostępnych {stan_obecny}, próba wydania {ilosc}."
        )

    # Część pozostaje w tabeli nawet po zejściu stanu do 0.
    nowy_df.loc[maska, "liczba"] = stan_obecny - ilosc
    return nowy_df


def realizuj_dostawe_i_wydanie(
    df: pd.DataFrame,
    dostawy: list[tuple[str, int] | tuple[str, int, float]] | None = None,
    wydania: list[tuple[str, int]] | None = None,
) -> pd.DataFrame:
    """Realizuje pakiet dostaw i wydań na kopii tabeli (atomowo względem błędów)."""
    roboczy_df = df.copy()

    for wpis in dostawy or []:
        if len(wpis) == 3:
            nazwa, ilosc, cena = wpis
            roboczy_df = przyjecie(roboczy_df, nazwa, ilosc, cena=cena)
        elif len(wpis) == 2:
            nazwa, ilosc = wpis
            roboczy_df = przyjecie(roboczy_df, nazwa, ilosc)
        else:
            raise ValueError("Każda dostawa musi mieć postać (nazwa, ilość) lub (nazwa, ilość, cena).")

    for nazwa, ilosc in wydania or []:
        roboczy_df = wydanie(roboczy_df, nazwa, ilosc)

    return roboczy_df
