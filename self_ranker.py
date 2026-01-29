import streamlit as st
import pandas as pd

st.title("NHL Player Ranker (2024-2026 Even Strength)")
st.subheader("Customize weights to rank NHL players based on your preferences.")
st.caption("*Data Source: NHL, my xG model, and RAPM models.*")
st.caption("*Created by @whydidigetatw (https://kiranroye.substack.com/ on substack)*")
cols = [
    "goals",
    "a1",
    "a2",
    "corsi",
    "xG",
    "giveaways",
    "takeaways",
    "hits_for",
    "blocks",
    "faceoffs_won",
    "faceoffs_lost",
    "penalties_taken",
    "penalties_drawn",
    "xg_diff",
    "xg_pct",
    "g_diff",
    "g_pct",
    "f_diff",
    "f_pct",
    "even_xgf",
    "even_xga",
    "even_gf",
    "height",
    "weight",
]

col_display_names = {
    "goals": "Goals",
    "a1": "Assists Primary",
    "a2": "Assists Secondary",
    "corsi": "Corsi For",
    "xG": "Expected Goals",
    "giveaways": "Giveaways",
    "takeaways": "Takeaways",
    "hits_for": "Hit",
    "blocks": "Blocks",
    "faceoffs_won": "Faceoffs Won",
    "faceoffs_lost": "Faceoffs Lost",
    "penalties_taken": "Penalties Taken",
    "penalties_drawn": "Penalties Drawn",
    "xg_diff": "xG Differential",
    "xg_pct": "xG Percentage",
    "g_diff": "Goal Differential",
    "g_pct": "Goal Percentage",
    "f_diff": "Fenwick Differential",
    "f_pct": "Fenwick Percentage",
    "even_xgf": "EV OFF RAPM (xG)",
    "even_xga": "EV DEF RAPM",
    "even_gf": "EV OFF RAPM (Goals)",
    "height": "Height",
    "weight": "Weight",
}

rank_df = pd.read_csv("player_rank_2024-2026.csv")
md = pd.read_csv("metadata.csv")
md = md[["playerId", "headshot"]]
rank_df = rank_df.merge(md, on="playerId", how="left")


def path_to_image_html(path):
    return '<img src="' + path + '" width="60" >'


rank_df["headshot"] = rank_df["headshot"].apply(path_to_image_html)


def convert_df(input_df):
    # IMPORTANT: Cache the conversion to prevent computation on every rerun
    return input_df.to_html(escape=False)


left_column, right_column = st.columns(2)
# Initialize session state for weights
if not any(col in st.session_state for col in cols):
    for col in cols:
        st.session_state[col] = 0.0

left_column, right_column = st.columns(2)
weights = {}
df = pd.DataFrame()
with left_column:
    st.subheader("Parameters")
    pos = st.selectbox("Position", ["F", "D"], index=0)
    st.button(
        "Reset Weights",
        on_click=lambda: st.session_state.update({col: 0.0 for col in cols}),
    )
    st.slider("Number of Players to Display", 5, 50, 20, 1, key="num_players")
    if pos == "F":
        df = rank_df[rank_df["position"].isin(["C", "L", "R"])]
    else:
        df = rank_df[rank_df["position"] == "D"]
    st.subheader("Statistic Weights")
    for col in cols:
        weights[col] = st.slider(
            f"{col_display_names[col]} Weight", -1.0, 1.0, 0.0, 0.01, key=col
        )
df["composite_score"] = 0.0
for col in cols:
    df["composite_score"] += (
        df[col] * weights[col] / sum(abs(w) for w in weights.values() if w != 0)
    )
df["Weighted Score"] = df["composite_score"].apply(lambda x: f"{x*100:.2f}")
df = df.sort_values(by="composite_score", ascending=False)
df = df.head(st.session_state.num_players)
with right_column:
    st.subheader("Player Rankings")
    df["Player"] = df["name"]
    df = df.rename(
        columns={
            "headshot": "Photo",
            "position": "Position",
        }
    )
    df = df[["Player", "Photo", "Position", "Weighted Score"]].reset_index(drop=True)
    df_html = convert_df(df)
    st.markdown(df_html, unsafe_allow_html=True)
