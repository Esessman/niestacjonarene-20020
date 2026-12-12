import random
import pandas as pd

DOMYSLNE_TOWARY: list[str] = [
    "Paleta drewniana EUR",
    "Folia stretch czarna",
    "Taśma pakowa wzmacniana",
    "Karton zbiorczy 60x40",
    "Zestaw narożników ochronnych",
    "Etykiety logistyczne termiczne",
    "Wózek paletowy – część zamienna",
]


def _waliduj_ilosc(n: int) -> int:
    """Sprawdza, czy ilość jest liczbą całkowitą większą od zera."""
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("Ilość musi być liczbą całkowitą większą od 0.")
    return n


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny DataFrame z początkowymi stanami magazynowymi."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": int(rng.randint(2, 50))}
        for nazwa in DOMYSLNE_TOWARY
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype("string")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Rejestruje przyjęcie towaru na kopii DataFrame i zwraca nowy DataFrame."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    ilosc = _waliduj_ilosc(n)

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa_czyszczona

    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + ilosc
    else:
        nowy_wiersz = pd.DataFrame(
            [{"nazwa": nazwa_czyszczona, "liczba": ilosc}],
            columns=["nazwa", "liczba"],
        )
        nowy_wiersz["nazwa"] = nowy_wiersz["nazwa"].astype("string")
        nowy_wiersz["liczba"] = nowy_wiersz["liczba"].astype("int64")
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Rejestruje wydanie towaru na kopii DataFrame i zwraca nowy DataFrame."""
    nazwa_czyszczona = nazwa.strip()
    ilosc = _waliduj_ilosc(n)

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa_czyszczona

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    stan_obecny = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if ilosc > stan_obecny:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}': dostępnych {stan_obecny}, próba wydania {ilosc}."
        )

    # Towar pozostaje w tabeli nawet po zejściu stanu do 0.
    nowy_df.loc[maska, "liczba"] = stan_obecny - ilosc
    return nowy_df


def realizuj_dostawe_i_wydanie(
    df: pd.DataFrame,
    dostawy: list[tuple[str, int]] | None = None,
    wydania: list[tuple[str, int]] | None = None,
) -> pd.DataFrame:
    """Realizuje pakiet dostaw i wydań na kopii tabeli (atomowo względem błędów)."""
    roboczy_df = df.copy()

    for nazwa, ilosc in dostawy or []:
        roboczy_df = przyjecie(roboczy_df, nazwa, ilosc)

    for nazwa, ilosc in wydania or []:
        roboczy_df = wydanie(roboczy_df, nazwa, ilosc)

    return roboczy_df
