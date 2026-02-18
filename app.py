import streamlit as st
import pandas as pd

# Load your strong_rules from CSV or pickle (so you don't recompute each time)
strong_rules = pd.read_csv("strong_rules.csv")  # or load from pickle

# Parse antecedents/consequents into uppercased Python sets for robust matching
def _parse_set_row(row, col_name, alt_col_name=None):
    cell = row.get(col_name, None)
    # Try eval (handles strings like "frozenset({...})")
    try:
        if pd.notna(cell):
            fs = eval(cell)
            return set(str(x).strip().upper() for x in fs)
    except Exception:
        pass
    # Fallback to alt pipe-separated string column (e.g. antecedents_str)
    if alt_col_name and alt_col_name in row and pd.notna(row[alt_col_name]):
        return set(s.strip().upper() for s in str(row[alt_col_name]).split("|") if s.strip())
    return set()

strong_rules['antecedents_set'] = strong_rules.apply(lambda r: _parse_set_row(r, 'antecedents', 'antecedents_str'), axis=1)
strong_rules['consequents_set'] = strong_rules.apply(lambda r: _parse_set_row(r, 'consequents', 'consequents_str'), axis=1)

# Recommendation function
def recommend_items(item_name, rules_df, top_n=5):
    item = item_name.strip().upper()
    rec = rules_df[rules_df['antecedents_set'].apply(lambda s: item in s)]
    rec = rec.sort_values(['confidence','lift'], ascending=False)
    recommendations = []
    for cons in rec['consequents_set']:
        recommendations.extend(list(cons))
    seen = []
    for r in recommendations:
        if r != item and r not in seen:
            seen.append(r)
    return seen[:top_n]

# Streamlit app layout
st.title("🛒 Market Basket Recommendation System")

# Dropdown for user to select product
product_list = sorted({item for row in strong_rules['antecedents_set'] for item in row})
selected_product = st.selectbox("Select a product you bought:", product_list)

# Show recommendations
if selected_product:
    recommended = recommend_items(selected_product, strong_rules, top_n=5)
    if recommended:
        st.subheader("Recommended items for you:")
        for i, item in enumerate(recommended, start=1):
            st.write(f"{i}. {item}")
    else:
        st.write("No strong recommendations found for this item 😅")
