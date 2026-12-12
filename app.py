import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(page_title="Magazyn – Etap 1", layout="centered")

st.title("Stan magazynowy (pamięć sesji)")
st.caption("Etap 1/3: dane przechowywane wyłącznie w pamięci RAM sesji (bez zapisu na dysk).")

# Generowanie danych tylko raz dla danej sesji przeglądarki
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

df_aktualny = st.session_state["towary"]
dostepne_nazwy = df_aktualny["nazwa"].tolist()

with st.form("formularz_ruchu_magazynowego"):
    tryb_wpisu = st.radio(
        "Źródło nazwy towaru",
        options=["Wybierz z listy", "Wpisz nowy towar"],
        horizontal=True,
    )

    if tryb_wpisu == "Wybierz z listy" and dostepne_nazwy:
        towar = st.selectbox("Towar", options=dostepne_nazwy)
    else:
        towar = st.text_input("Towar", placeholder="np. Folia bąbelkowa 100m")

    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.selectbox("Operacja", options=["Przyjęcie", "Wydanie"])

    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(df_aktualny, towar, int(ilosc))
        else:
            st.session_state["towary"] = wydanie(df_aktualny, towar, int(ilosc))
        st.rerun()
    except ValueError as exc:
        st.error(str(exc))

st.subheader("Aktualny stan magazynu")
st.dataframe(st.session_state["towary"], use_container_width=True, hide_index=True)
