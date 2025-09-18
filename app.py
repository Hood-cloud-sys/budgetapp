import streamlit as st
import pandas as pd

st.set_page_config(page_title="Budgetcoach", page_icon="💸", layout="wide")
st.title("💸 Budgetcoach – MVP")

ESSENTIAL_CATEGORIES = {"Hyra/Bolån", "El/Värme", "Försäkring", "Mat", "Transport"}
def classify_category(name: str) -> str:
    return "Behov (nödvändigt)" if name in ESSENTIAL_CATEGORIES else "Önskemål (nice-to-have)"

def compute_50_30_20(net_income: float):
    return {
        "Behov (nödvändigt)": 0.50 * net_income,
        "Önskemål (nice-to-have)": 0.30 * net_income,
        "Sparande": 0.20 * net_income,
    }

# Inmatning
col1, col2 = st.columns(2)
with col1:
    income = st.number_input("Nettolön per månad (kr)", min_value=0.0, step=500.0, value=30000.0)
with col2:
    target_save = st.number_input("Sparmål per månad (kr)", min_value=0.0, step=100.0, value=6000.0)

st.subheader("Utgifter per kategori")
default_rows = [
    {"Kategori":"Hyra/Bolån", "Belopp":12000.0, "Sänkbarhet (%)":5},
    {"Kategori":"El/Värme", "Belopp":1200.0, "Sänkbarhet (%)":10},
    {"Kategori":"Mat", "Belopp":4500.0, "Sänkbarhet (%)":15},
    {"Kategori":"Transport", "Belopp":1000.0, "Sänkbarhet (%)":20},
    {"Kategori":"Mobil/Abonnemang", "Belopp":300.0, "Sänkbarhet (%)":30},
    {"Kategori":"Streaming", "Belopp":250.0, "Sänkbarhet (%)":80},
    {"Kategori":"Gym", "Belopp":399.0, "Sänkbarhet (%)":50},
    {"Kategori":"Restaurang/Kafé", "Belopp":1200.0, "Sänkbarhet (%)":50},
    {"Kategori":"Shopping", "Belopp":800.0, "Sänkbarhet (%)":50},
]
df = st.data_editor(pd.DataFrame(default_rows), num_rows="dynamic", width="stretch", key="expense_table")

if not df.empty:
    df["Typ"] = df["Kategori"].apply(classify_category)

total_expense = float(df["Belopp"].sum()) if not df.empty else 0.0
free_cash     = max(income - total_expense, 0.0)
gap           = max(target_save - free_cash, 0.0)

st.subheader("Sammanfattning")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Inkomst", f"{income:,.0f} kr")
c2.metric("Summa utgifter", f"{total_expense:,.0f} kr")
c3.metric("Kvar efter utgifter", f"{free_cash:,.0f} kr")
c4.metric("Gap till mål", f"{gap:,.0f} kr")

rule = compute_50_30_20(income)
spent_by_type = df.groupby("Typ")["Belopp"].sum().to_dict() if "Typ" in df.columns else {}
needs_spent = float(spent_by_type.get("Behov (nödvändigt)", 0.0))
wants_spent = float(spent_by_type.get("Önskemål (nice-to-have)", 0.0))

st.markdown("### 50/30/20-jämförelse")
cols = st.columns(3)
cols[0].metric("Behov (spenderat / rek.)", f"{needs_spent:,.0f} kr", delta=f"Rek: {rule['Behov (nödvändigt)']:,.0f} kr")
cols[1].metric("Önskemål (spenderat / rek.)", f"{wants_spent:,.0f} kr", delta=f"Rek: {rule['Önskemål (nice-to-have)']:,.0f} kr")
cols[2].metric("Sparande (rek.)", f"{rule['Sparande']:,.0f} kr")

st.caption("Behov / Rek nivå")
st.progress(min(1.0, needs_spent / max(rule['Behov (nödvändigt)'], 1)))
st.caption("Önskemål / Rek nivå")
st.progress(min(1.0, wants_spent / max(rule['Önskemål (nice-to-have)'], 1)))

st.subheader("Förslag (enkla råd)")
advice = []
if wants_spent > rule["Önskemål (nice-to-have)"]:
    advice.append("Sätt ett månatligt tak för önskemål och följ upp veckovis.")
if "Restaurang/Kafé" in df["Kategori"].values:
    advice.append("Byt två restaurangbesök mot hemlagat per vecka (spar 800–1500 kr/mån).")
if "Streaming" in df["Kategori"].values:
    advice.append("Rotera streamingtjänster månadsvis, behåll bara en åt gången.")
if "Mat" in df["Kategori"].values:
    advice.append("Planera veckomeny och handla med lista; lägg till två baljväxtmåltider.")
if "Mobil/Abonnemang" in df["Kategori"].values:
    advice.append("Förhandla ned pris årligen eller byt operatör.")
if not advice:
    advice.append("Följ 50/30/20 och optimera 1–2 kategorier per månad.")
st.write("- " + "\n- ".join(advice))
