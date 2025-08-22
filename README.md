# Football Betting Analysis with CrewAI

An AI-powered football betting analysis system using CrewAI framework to automate the process of analyzing matches, gathering statistics, fetching odds, and providing betting recommendations.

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

```bash
python main.py
```

## Project Structure

```
football_bettings/
├── main.py                    # Main application entry point
├── trip_agents.py            # CrewAI agent definitions
├── trip_tasks.py             # Task definitions for agents
├── tools/
│   ├── football_tools.py     # Original football API tools (with issues)
│   ├── football_tools_fixed.py # Fixed football API tools
│   ├── calculator_tools.py   # Mathematical calculation tools
│   ├── search_tools.py       # Web search tools
│   └── browser_tools.py      # Web scraping tools
├── pyproject.toml            # Project dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Issues Fixed

### 1. Tool Integration Problems

- **Issue**: CrewAI agents couldn't use the tools due to incompatible tool decorators
- **Fix**: Converted from CrewAI-specific tool decorators to LangChain tool decorators which are compatible with CrewAI

### 2. Type Annotation Issues

- **Issue**: Type checker errors due to mixed types in dictionary initialization
- **Fix**: Updated type annotations to use `Dict[str, Any]` for flexibility

### 3. Function Dependency Issues

- **Issue**: Tool functions couldn't call other tool functions directly
- **Fix**: Refactored functions to directly use helper functions instead of calling other tools

### 4. Missing Dependencies

- **Issue**: Missing required API key configuration
- **Fix**: Added API_FOOTBALL_KEY to environment configuration

### 5. Package Dependencies

- **Issue**: Incorrect package dependencies causing import errors
- **Fix**: Updated pyproject.toml with correct LangChain dependencies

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

When you run the application, you'll be prompted to enter three matches:

```
Enter match 1 as: Home Team vs Away Team | YYYY-MM-DD
Arsenal vs Chelsea | 2025-08-24

Enter match 2 as: Home Team vs Away Team | YYYY-MM-DD
Manchester United vs Liverpool | 2025-08-25

Enter match 3 as: Home Team vs Away Team | YYYY-MM-DD
Barcelona vs Real Madrid | 2025-08-26
```

The system will analyze each match and provide:

- Team form analysis
- Head-to-head statistics
- Best available odds
- Betting recommendations with reasoning
- Combined parlay odds calculation

## Disclaimer

**This output is for information only, not financial advice. Odds move, data can be incomplete, and past performance is not predictive. Always verify data and wager responsibly.**

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is released under the MIT License.
