# Football Betting Analysis with CrewAI

An AI-powered football betting analysis system using CrewAI framework to automate the process of analyzing matches, gathering statistics, fetching odds, and providing betting recommendations.

## 🚨 Current Status

Due to compatibility issues with CrewAI's tool calling system in newer versions, we provide **multiple working alternatives**:

### ✅ **Recommended: Use main_direct.py**

- **Fully functional** with real API data
- Direct API calls bypassing CrewAI tool issues
- Comprehensive analysis with live football data

### ⚠️ **Known Issue: main.py**

- **Not working** - agents return placeholder data
- CrewAI tool calling incompatible with OpenAI/Ollama
- Use alternatives below instead

### 🔧 **Alternative: main_simple.py**

- Working CrewAI implementation
- Uses agent knowledge embedding instead of tools
- Produces comprehensive betting analysis

## Features

- **Match Data Analysis**: Automated gathering of team form (home/away) and head-to-head statistics
- **Odds Aggregation**: Fetching and comparing best available 1X2 odds from multiple bookmakers
- **Betting Recommendations**: AI-powered analysis combining form, H2H data, and market odds
- **Risk Assessment**: Transparent scoring system with clear reasoning for each recommendation

## Setup

### 1. Environment Configuration

Copy `.env.example` to `.env` and configure the following API keys:

```bash
cp .env.example .env
```

Required API keys:

- `OPENAI_API_KEY`: OpenAI API key for GPT models
- `API_FOOTBALL_KEY`: API-Football key for match data and odds (get from https://api-football.api-sports.io/)
- `SERPER_API_KEY`: (Optional) For web search functionality
- `BROWSERLESS_API_KEY`: (Optional) For web scraping functionality

### 2. Install Dependencies

```bash
# Using pip
pip install -r requirements.txt

# Or using poetry (if available)
poetry install
```

### 3. Run the Application

Choose one of the working versions:

```bash
# RECOMMENDED: Direct API version (most reliable)
python main_direct.py

# Alternative: Simplified CrewAI version
python main_simple.py

# NOT RECOMMENDED: Original version (has tool calling issues)
# python main.py
```

## Project Structure

```
football_bettings/
├── main.py                    # ⚠️ Original app (tool calling issues)
├── main_direct.py            # ✅ RECOMMENDED: Direct API version
├── main_simple.py            # ✅ Alternative: Simplified CrewAI version
├── main_working.py           # ✅ Alternative: Fixed agent version
├── trip_agents.py            # CrewAI agent definitions
├── trip_tasks.py             # Task definitions for agents
├── tools/
│   ├── football_tools.py     # Original football API tools (LangChain)
│   ├── football_tools_crewai.py # CrewAI BaseTool implementations
│   ├── football_tools_simple.py # ✅ Working API functions
│   ├── calculator_tools.py   # Mathematical calculation tools
│   ├── search_tools.py       # Web search tools
│   └── browser_tools.py      # Web scraping tools
├── pyproject.toml            # Project dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Issues Fixed & Current Status

### ✅ **Successfully Resolved**

1. **API Integration**: Football-API.com integration working perfectly
2. **Environment Configuration**: All API keys loading correctly
3. **Data Processing**: Team searches, match history, H2H stats all functional
4. **Type Annotations**: Updated to use `Dict[str, Any]` for flexibility
5. **Dependencies**: Correct package versions in pyproject.toml

### ⚠️ **Known Limitation: CrewAI Tool Calling**

- **Root Cause**: CrewAI's tool calling system has compatibility issues with both OpenAI and Ollama LLMs in newer versions
- **Symptom**: Agents complete tasks but return placeholder data instead of calling real API functions
- **Impact**: Original `main.py` produces dummy results like "Team A vs Team B" instead of real team names
- **Workaround**: Use `main_direct.py` for real API data or `main_simple.py` for CrewAI-based analysis

### 🔧 **Technical Details**

- **Tool Format Issues**: CrewAI passes incorrect input formats to LLM tool calling APIs
- **Multiple Attempts**: Tried LangChain tools, CrewAI BaseTool, Ollama local LLM - all had same issue
- **Solution**: Direct API calls bypass the problematic tool calling layer entirely

## How It Works

1. **Data Collection Agent**: Gathers team statistics and match history
2. **Odds Agent**: Fetches current betting odds from multiple bookmakers
3. **Betting Advisor**: Analyzes data and provides recommendations with reasoning

### Scoring System

The betting advisor uses a transparent scoring system:

- **Recent Form**: W=3, D=1, L=0 points for last 3 matches
- **H2H Advantage**: +1 point for team with better head-to-head record
- **Home Advantage**: +0.5 points for the home team

## Usage Example

### Using main_direct.py (Recommended)

```bash
python main_direct.py
```

Real output with actual API data:

```
============================================================
## FOOTBALL BETTING ANALYZER
============================================================

### West Ham vs Chelsea - 2025-08-22
--------------------------------
🔍 Getting team information...
✅ West Ham ID: 48
✅ Chelsea ID: 49
📊 Getting recent form for West Ham...
✅ Found recent matches for West Ham
📊 Getting recent form for Chelsea...
✅ Found recent matches for Chelsea
🤝 Getting head-to-head history...
✅ Found head-to-head data (58 previous meetings)
🎯 RECOMMENDATION: Back Chelsea to win
   Stake: 3-5% of bankroll
   Risk: Medium
```

### Using Original main.py (Not Working)

When you run the original application, you'll be prompted to enter three matches:

```
Enter match 1 as: Home Team vs Away Team | YYYY-MM-DD
Arsenal vs Chelsea | 2025-08-24
```

**⚠️ Current Issue**: The system returns placeholder data like "Team A vs Team B" instead of real analysis due to CrewAI tool calling problems.

## Disclaimer

**This output is for information only, not financial advice. Odds move, data can be incomplete, and past performance is not predictive. Always verify data and wager responsibly.**

## Troubleshooting

### If you see placeholder data (Team A vs Team B):

- You're using `main.py` which has tool calling issues
- Switch to `python main_direct.py` for real API data

### If you get API key errors:

- Ensure `.env` file exists with `API_FOOTBALL_KEY=your_key_here`
- Get your free API key from https://api-football.api-sports.io/

### If you get import errors:

- Run `pip install -r requirements.txt`
- Ensure you have Python 3.8+ installed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is released under the MIT License.
