# NASCAR Dashboard

A real-time data visualization dashboard for NASCAR. This project consumes various NASCAR JSON endpoints to provide live race updates, advanced lap-by-lap analytics, and comprehensive driver performance metrics.

## Overview

This dashboard displays real-time NASCAR race data with live leaderboards, standings updates, and historical loop data analysis. Built with Python backend and CSS styling for a responsive, fast interface.

## Features

### Live Race Feed
- **Real-time Leaderboard**: Live lap-by-lap race position updates
- **Live Standings**: Current driver points and rankings
- Data sources:
  - `https://cf.nascar.com/live/feeds/live-feed.json` - Race leaderboard
  - `https://cf.nascar.com/live/feeds/live-points.json` - Points standings

### Historical Analytics
- Graphical and text analyses of driver loop data
- Searchable historical race metrics
- Comprehensive performance statistics

## Tech Stack

- **Backend**: Python (84.7%)
- **Frontend**: CSS (15.3%)

## Getting Started

### Prerequisites
- Python 3.x
- Required dependencies (see requirements.txt)

### Installation

```bash
git clone https://github.com/stevenjwang/nascar-dashboard.git
cd nascar-dashboard
pip install -r requirements.txt
```

### Running the Dashboard

```bash
python app.py
```

The dashboard will start and begin consuming live NASCAR data endpoints.

## Project Roadmap

### Phase 1: Live Feed (Current)
- ✅ Live race leaderboard
- ✅ Live driver standings
- 🔄 Live loop data visualization
- 🔄 Live qualifying results

### Phase 2: Historical Analytics
- Loop data graphical analysis
- Driver performance comparisons
- Searchable historical metrics

### Phase 3: Historical Data
- Complete historical race database
- Advanced filtering and search capabilities
- Long-term performance trends

## Data Sources

Live race and standings data is fetched from NASCAR's official JSON endpoints.

*Thanks to ooohfascinating for API documentation*

## License

[Add license information here]

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
