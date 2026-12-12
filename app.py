import pandas as pd
import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(
    page_title="Saab 9-5 Parts Bay – Magazyn",
    page_icon="🔧",
    layout="wide",
)

# Styl inspirowany kokpitem i podświetleniem Saab Night Panel (jasnoniebieski akcent)
st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(180deg, #0b1015 0%, #121a22 100%);
            color: #e6edf3;
        }
        .saab-banner {
            background: #141e28;
            border-left: 5px solid #7dd3fc;
            border-top: 1px solid #5a7eab;
            border-right: 1px solid #5a7eab;
            border-bottom: 1px solid #5a7eab;
            border-radius: 8px;
            padding: 16px 20px;
            margin-bottom: 18px;
        }
        .saab-tag {
            display: inline-block;
            background: #1a2f3d;
            color: #7dd3fc;
            border: 1px solid #7dd3fc;
            font-family: monospace;
            font-size: 0.8rem;
            padding: 3px 8px;
            border-radius: 4px;
            margin-bottom: 6px;
        }
        .saab-sub {
            color: #bae6fd;
            font-size: 0.95rem;
            margin: 4px 0 0 0;
        }
        div[data-testid="stForm"] {
            background: #131c26;
            border: 1px solid #26384d;
            border-radius: 10px;
            padding: 18px;
        }
        div[data-testid="stForm"] button[kind="primaryFormSubmit"],
        div[data-testid="stForm"] button[data-testid="stBaseButton-formSubmit"] {
            background-color: #7dd3fc;
            color: #091118;
            border: none;
            font-weight: 600;
        }
        div[data-testid="stForm"] button[data-testid="stBaseButton-formSubmit"]:hover {
            background-color: #bae6fd;
            color: #091118;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="saab-banner">
        <div class="saab-tag">SAAB 9-5 • B205 / B235 • STAN I WYKRES ILOŚCI</div>
        <h1 style="margin:0; font-size:1.75rem; color:#f0f6fc;">Magazyn części — Saab 9-5</h1>
        <p class="saab-sub">Etap 1/3: dane wyłącznie w pamięci sesji (<code>st.session_state</code>), bez zapisu na dysk.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

df_aktualny = st.session_state["towary"]
dostepne_nazwy = df_aktualny["nazwa"].tolist()

with st.form("formularz_czesci_saab_95"):
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        tryb_wpisu = st.radio(
            "Źródło części",
            options=["Wybierz z listy", "Wpisz nową część"],
            horizontal=True,
        )
        if tryb_wpisu == "Wybierz z listy" and dostepne_nazwy:
            towar = st.selectbox("Towar (część Saab 9-5)", options=dostepne_nazwy)
            domyslna_cena = float(
                df_aktualny.loc[df_aktualny["nazwa"] == towar, "cena"].iloc[0]
            )
        else:
            towar = st.text_input("Towar (część Saab 9-5)", placeholder="np. Czujnik położenia przepustnicy TPS")
            domyslna_cena = 150.00

    with col2:
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
        operacja = st.selectbox("Operacja", options=["Przyjęcie", "Wydanie"])

    with col3:
        aktualizuj_cene = st.checkbox("Ustaw / zaktualizuj cenę (PLN)", value=False)
        cena_wejsciowa = st.number_input(
            "Cena jednostkowa (PLN)",
            min_value=0.0,
            step=5.0,
            value=domyslna_cena,
            format="%.2f",
        )

    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            nowa_cena = float(cena_wejsciowa) if aktualizuj_cene or towar.strip() not in dostepne_nazwy else None
            st.session_state["towary"] = przyjecie(
                df_aktualny,
                towar,
                int(ilosc),
                cena=nowa_cena,
            )
        else:
            st.session_state["towary"] = wydanie(df_aktualny, towar, int(ilosc))
        st.rerun()
    except ValueError as exc:
        st.error(str(exc))

# Wykres ilości części na magazynie
st.subheader("Wykres ilości części na magazynie (szt.)")
dane_wykresu = df_aktualny.set_index("nazwa")[["liczba"]]
st.bar_chart(
    dane_wykresu,
    y="liczba",
    color="#7dd3fc",
    height=340,
    use_container_width=True,
)

# Tabela wyceny i podsumowania
tabela_wyceny = df_aktualny.assign(
    wartosc_pozycji=(df_aktualny["liczba"] * df_aktualny["cena"]).round(2)
)

laczna_wartosc = float(tabela_wyceny["wartosc_pozycji"].sum())
laczna_sztuk = int(tabela_wyceny["liczba"].sum())
pozycji_zero = int((tabela_wyceny["liczba"] == 0).sum())

m1, m2, m3 = st.columns(3)
m1.metric("Łączna liczba sztuk", laczna_sztuk)
m2.metric("Wartość magazynu", f"{laczna_wartosc:.2f} PLN")
m3.metric("Pozycje o stanie 0", pozycji_zero)

st.subheader("Tabela stanów i cen — Saab 9-5")
st.dataframe(
    tabela_wyceny,
    use_container_width=True,
    hide_index=True,
    column_config={
        "nazwa": "Część Saab 9-5",
        "liczba": st.column_config.NumberColumn("Liczba (szt.)", format="%d"),
        "cena": st.column_config.NumberColumn("Cena (PLN)", format="%.2f"),
        "wartosc_pozycji": st.column_config.NumberColumn("Wartość (PLN)", format="%.2f"),
    },
)

st.subheader("Tabela podsumowania wg dostępności")
podsumowanie_df = pd.DataFrame(
    [
        {
            "Status dostępności": "Dostępne w magazynie (liczba > 0)",
            "Liczba pozycji": int((df_aktualny["liczba"] > 0).sum()),
            "Suma sztuk": int(df_aktualny.loc[df_aktualny["liczba"] > 0, "liczba"].sum()),
            "Wartość (PLN)": round(
                float(
                    (
                        df_aktualny.loc[df_aktualny["liczba"] > 0, "liczba"]
                        * df_aktualny.loc[df_aktualny["liczba"] > 0, "cena"]
                    ).sum()
                ),
                2,
            ),
        },
        {
            "Status dostępności": "Brak na stanie (liczba = 0)",
            "Liczba pozycji": pozycji_zero,
            "Suma sztuk": 0,
            "Wartość (PLN)": 0.0,
        },
    ]
)
st.dataframe(podsumowanie_df, use_container_width=True, hide_index=True)
