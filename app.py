import random
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from collections import Counter

# -------------------------
# APP CONFIG
# -------------------------
st.set_page_config(page_title="RPS AI Dashboard", layout="wide")

# -------------------------
# DATABASE SETUP
# -------------------------
conn = sqlite3.connect("rps_game.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player TEXT,
    computer TEXT,
    winner TEXT,
    strategy TEXT
)
""")
conn.commit()

choices = ["rock", "paper", "scissors"]

# -------------------------
# AI STRATEGIES
# -------------------------
def ai_random():
    return random.choice(choices)

def ai_frequency(history):
    if len(history) < 3:
        return random.choice(choices)

    moves = [h["player"] for h in history]
    most_common = Counter(moves).most_common(1)[0][0]

    return {"rock": "paper", "paper": "scissors", "scissors": "rock"}[most_common]

def ai_markov(history):
    if len(history) < 3:
        return random.choice(choices)

    transitions = {c: Counter() for c in choices}

    for i in range(len(history) - 1):
        transitions[history[i]["player"]][history[i+1]["player"]] += 1

    last = history[-1]["player"]

    if transitions[last]:
        predicted = transitions[last].most_common(1)[0][0]
    else:
        predicted = random.choice(choices)

    return {"rock": "paper", "paper": "scissors", "scissors": "rock"}[predicted]

# -------------------------
# LOAD DATA
# -------------------------
def load_data():
    return pd.read_sql_query("SELECT * FROM games", conn)

# -------------------------
# SAVE GAME
# -------------------------
def save_game(player, computer, winner, strategy, history):
    cursor.execute("""
    INSERT INTO games (player, computer, winner, strategy)
    VALUES (?, ?, ?, ?)
    """, (player, computer, winner, strategy))

    conn.commit()

    history.append({
        "player": player,
        "computer": computer,
        "winner": winner,
        "strategy": strategy
    })

# -------------------------
# WINNER LOGIC
# -------------------------
def winner(player, computer):
    if player == computer:
        return "Tie"

    wins = {
        ("rock", "scissors"),
        ("paper", "rock"),
        ("scissors", "paper")
    }

    return "Player" if (player, computer) in wins else "Computer"

# -------------------------
# SIDEBAR
# -------------------------
st.sidebar.title("🎮 RPS Controls")

mode = st.sidebar.selectbox("Mode", ["Play Game", "Analytics"])
strategy = st.sidebar.selectbox("AI Strategy", ["random", "frequency", "markov"])
history = []

# -------------------------
# PLAY MODE
# -------------------------
if mode == "Play Game":
    st.title("🪨 Rock Paper Scissors AI Dashboard")

    player_move = st.selectbox("Choose your move", choices)

    if st.button("Play Round"):
        if strategy == "random":
            computer_move = ai_random()
        elif strategy == "frequency":
            computer_move = ai_frequency(history)
        else:
            computer_move = ai_markov(history)

        result = winner(player_move, computer_move)

        save_game(player_move, computer_move, result, strategy, history)

        st.success(f"Computer chose: {computer_move}")
        st.info(f"Result: {result}")

# -------------------------
# ANALYTICS MODE
# -------------------------
if mode == "Analytics":
    st.title("📊 Game Analytics Dashboard")

    df = load_data()

    if df.empty:
        st.warning("No data yet. Play some games first!")
        st.stop()

    # -------------------------
    # KPIs
    # -------------------------
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Games", len(df))
    col2.metric("Player Wins", len(df[df["winner"] == "Player"]))
    col3.metric("Computer Wins", len(df[df["winner"] == "Computer"]))

    # -------------------------
    # WIN DISTRIBUTION
    # -------------------------
    st.subheader("Win Distribution")

    fig1, ax1 = plt.subplots()
    df["winner"].value_counts().plot(kind="bar", ax=ax1)
    st.pyplot(fig1)

    # -------------------------
    # STRATEGY PERFORMANCE
    # -------------------------
    st.subheader("Strategy Performance")

    strategy_df = df.groupby("strategy")["winner"].value_counts().unstack().fillna(0)

    fig2, ax2 = plt.subplots()
    strategy_df.plot(kind="bar", stacked=True, ax=ax2)
    st.pyplot(fig2)

    # -------------------------
    # PLAYER BEHAVIOR
    # -------------------------
    st.subheader("Player Move Distribution")

    fig3, ax3 = plt.subplots()
    df["player"].value_counts().plot(kind="pie", autopct="%1.1f%%", ax=ax3)
    ax3.set_ylabel("")
    st.pyplot(fig3)

    # -------------------------
    # DATA TABLE
    # -------------------------
    st.subheader("Raw Data")
    st.dataframe(df)

    # -------------------------
    # DOWNLOAD CSV
    # -------------------------
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download Dataset",
        csv,
        "rps_dataset.csv",
        "text/csv"
    )