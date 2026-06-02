import random
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter

class RPSAnalyticsSystem:
    choices = ["rock", "paper", "scissors"]

    def __init__(self):
        self.history = []

        self.conn = sqlite3.connect("rps_game.db")
        self.cursor = self.conn.cursor()

        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player TEXT,
            computer TEXT,
            winner TEXT,
            strategy TEXT
        )
        """)

        self.conn.commit()

    # -------------------------
    # AI STRATEGIES
    # -------------------------
    def ai_random(self):
        return random.choice(self.choices)

    def ai_frequency(self):
        if len(self.history) < 3:
            return random.choice(self.choices)

        moves = [h["player"] for h in self.history]
        most_common = Counter(moves).most_common(1)[0][0]

        counter = {
            "rock": "paper",
            "paper": "scissors",
            "scissors": "rock"
        }

        return counter[most_common]

    def ai_markov(self):
        if len(self.history) < 3:
            return random.choice(self.choices)

        transitions = {
            "rock": Counter(),
            "paper": Counter(),
            "scissors": Counter()
        }

        for i in range(len(self.history) - 1):
            curr = self.history[i]["player"]
            nxt = self.history[i + 1]["player"]
            transitions[curr][nxt] += 1

        last = self.history[-1]["player"]

        if transitions[last]:
            predicted = transitions[last].most_common(1)[0][0]
        else:
            predicted = random.choice(self.choices)

        counter = {
            "rock": "paper",
            "paper": "scissors",
            "scissors": "rock"
        }

        return counter[predicted]

    def get_ai_move(self, strategy):
        if strategy == "random":
            return self.ai_random()
        elif strategy == "frequency":
            return self.ai_frequency()
        else:
            return self.ai_markov()

    # -------------------------
    # GAME LOGIC
    # -------------------------
    def determine_winner(self, player, computer):
        if player == computer:
            return "Tie"

        wins = {
            ("rock", "scissors"),
            ("paper", "rock"),
            ("scissors", "paper")
        }

        return "Player" if (player, computer) in wins else "Computer"

    # -------------------------
    # SAVE GAME (MULTI STRATEGY READY)
    # -------------------------
    def save_game(self, player, computer, winner, strategy):
        self.cursor.execute("""
        INSERT INTO games (player, computer, winner, strategy)
        VALUES (?, ?, ?, ?)
        """, (player, computer, winner, strategy))

        self.conn.commit()

        self.history.append({
            "player": player,
            "computer": computer,
            "winner": winner,
            "strategy": strategy
        })

    # -------------------------
    # PLAY ONE ROUND
    # -------------------------
    def play_round(self, strategy):
        player = input("\nChoose rock/paper/scissors: ").lower()

        if player not in self.choices:
            print("Invalid choice")
            return

        computer = self.get_ai_move(strategy)
        winner = self.determine_winner(player, computer)

        print(f"AI Strategy: {strategy}")
        print(f"Computer: {computer}")
        print(f"Winner: {winner}")

        self.save_game(player, computer, winner, strategy)

    # -------------------------
    # ANALYTICS + VISUALIZATION
    # -------------------------
    def analytics(self):
        df = pd.read_sql_query("SELECT * FROM games", self.conn)

        print("\n===== ANALYTICS REPORT =====")

        if len(df) == 0:
            print("No data found.")
            return

        print("\nTotal Games:", len(df))

        print("\nWin Distribution:")
        print(df["winner"].value_counts())

        print("\nStrategy Performance:")
        print(df.groupby("strategy")["winner"].value_counts())

        # -------------------------
        # WIN RATE BY STRATEGY
        # -------------------------
        print("\nWin Rate by Strategy (Computer):")

        for s in df["strategy"].unique():
            subset = df[df["strategy"] == s]
            win_rate = len(subset[subset["winner"] == "Computer"]) / len(subset) * 100
            print(f"{s}: {win_rate:.2f}%")

        # -------------------------
        # EXPORT CSV (ALL STRATEGIES TOGETHER)
        # -------------------------
        df.to_csv("rps_all_strategies_dataset.csv", index=False)
        print("\nExported → rps_all_strategies_dataset.csv")

        # -------------------------
        # VISUALIZATION 1: WINNER DISTRIBUTION
        # -------------------------
        plt.figure()
        df["winner"].value_counts().plot(kind="bar")
        plt.title("Overall Game Results")
        plt.xlabel("Outcome")
        plt.ylabel("Count")
        plt.show()

        # -------------------------
        # VISUALIZATION 2: STRATEGY PERFORMANCE
        # -------------------------
        strategy_win = df.groupby("strategy")["winner"].value_counts().unstack().fillna(0)

        strategy_win.plot(kind="bar", stacked=True)
        plt.title("Strategy Performance Breakdown")
        plt.xlabel("AI Strategy")
        plt.ylabel("Games")
        plt.show()

        # -------------------------
        # VISUALIZATION 3: PLAYER MOVE DISTRIBUTION
        # -------------------------
        plt.figure()
        df["player"].value_counts().plot(kind="pie", autopct="%1.1f%%")
        plt.title("Player Move Distribution")
        plt.ylabel("")
        plt.show()

    # -------------------------
    # CLOSE DB
    # -------------------------
    def close(self):
        self.conn.close()


# -------------------------
# MAIN LOOP (MULTI-STRATEGY EXPERIMENTS)
# -------------------------
def main():
    game = RPSAnalyticsSystem()

    print("=== RPS AI Experiment System ===")
    print("Strategies: random | frequency | markov | all")

    mode = input("Choose mode (single / all): ").lower()

    rounds = int(input("How many rounds do you want to play? "))

    strategies = ["random", "frequency", "markov"]

    for _ in range(rounds):

        if mode == "all":
            strategy = random.choice(strategies)
        else:
            strategy = input("Choose strategy: ").lower()

        game.play_round(strategy)

    game.analytics()
    game.close()


if __name__ == "__main__":
    main()