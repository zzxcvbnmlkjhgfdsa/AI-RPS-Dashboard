# Rock Paper Scissors AI Game

An interactive AI-powered Rock Paper Scissors game with multiple AI strategies and analytics dashboard.

## Features
- 🤖 Three AI strategies: Random, Frequency Analysis, Markov Chain
- 📊 Analytics Dashboard with Streamlit
- 💾 SQLite Database for game history
- 📈 Data visualization and export

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup
```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/your-repo-name.git
cd your-repo-name

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Command Line Game
```bash
python RPS.py
```

### Streamlit Dashboard
```bash
streamlit run app.py
```

Then open your browser to `http://localhost:8501`

## Project Structure
- `RPS.py` - Command-line game version
- `app.py` - Streamlit web dashboard
- `requirements.txt` - Python dependencies
- `.gitignore` - Files to ignore in Git

## Game Strategies
1. **Random**: AI chooses randomly
2. **Frequency**: AI counters your most common move
3. **Markov Chain**: AI predicts your next move based on patterns