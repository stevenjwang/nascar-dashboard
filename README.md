# NASCAR Dashboard

A real-time interactive web dashboard for live NASCAR race data, built with Python and Shiny. This dashboard provides live race updates, driver standings, loop data analytics, and historical performance metrics.

## Overview

This dashboard consumes NASCAR's official JSON endpoints to deliver real-time race intelligence. Features a live leaderboard with detailed driver telemetry, current standings, historical loop data analysis, and lap-by-lap performance tracking, in both light and dark modes. Currently deployed on [Posit Connect Cloud](https://stevenjwang-nascar.share.connect.posit.cloud/).

## Features

### Live Race Feed
- **Real-time Leaderboard**: Live lap-by-lap position updates with driver names, car numbers, and manufacturers
- **Optional Telemetry Columns**: Show/hide loop data (lap times, passes, position changes), speed metrics, and on-track status
- **Live Standings**: Current driver points and championship rankings
- **Flag Tracker**: Visual representation of flag status with caution/incident history
- **Session Details**: Current race name, track, session type, leader, and lap progress

### Loop Data Analytics
- **Historical Data**: Browse races from 2018–present across Cup, Xfinity, and Truck Series
- **Interactive Charts**: Running position and lap time visualizations for selected drivers
- **Fastest Lap Tracking**: Tables showing fastest laps, consistency metrics, and passing statistics
- **Driver Comparison**: Select and compare multiple drivers' positions and lap times

### User Experience
- **Configurable Refresh**: Update interval slider (5–300 seconds) for live data
- **Dark/Light Mode**: Toggle theme for comfortable viewing
- **Responsive Tables**: Sortable columns with optional column filtering

## Data Sources

All data is fetched from NASCAR's official JSON endpoints:
- **Live Feed**: `https://cf.nascar.com/live/feeds/live-feed.json`
- **Live Points**: `https://cf.nascar.com/live/feeds/live-points.json`
- **Live Stage Points**: `https://cf.nascar.com/live/feeds/live-stage-points.json`
- **Live Flag Data**: `https://cf.nascar.com/live/feeds/live-flag-data.json`
- **Lap Times**: `https://cf.nascar.com/cacher/{year}/{series}/{race_id}/lap-times.json`
- **Lap Notes**: `https://cf.nascar.com/cacher/{year}/{series}/{race_id}/lap-notes.json`
- **Loop Stats**: `https://cf.nascar.com/loopstats/prod/{year}/{series}/{race_id}.json`
- **Race List**: `https://cf.nascar.com/cacher/{year}/race_list_basic.json`

## Tech Stack

- **Backend**: Python
  - [Shiny](https://github.com/posit-dev/py-shiny) — Interactive web framework
  - [Plotly](https://plotly.com/) — Interactive data visualization
  - [Pandas](https://pandas.pydata.org/) — Data manipulation and analysis
  - [Requests](https://requests.readthedocs.io/) — NASCAR JSON API requests
- **Frontend**: CSS
  - Custom responsive styling with CSS variables
  - Dark/light mode theming

## Project Structure

```
├── dashboard.py       # Main Shiny app UI and server logic
├── components.py      # Reusable UI components and table builders
├── services.py        # NASCAR endpoint access and response normalization
├── config.py          # Configuration (API URLs, labels, colors)
├── utils.py           # Utility functions (data fetching, caching, URL normalization)
├── styles.css         # Custom styling and theming
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

### Key Modules

- **dashboard.py**: Defines the Shiny app UI and coordinates reactive server functions and rendering
- **components.py**: Custom Shiny UI components, table builders, and view-data formatting
- **services.py**: Fetches live and historical NASCAR data and normalizes endpoint responses for the app
- **config.py**: Centralized configuration including API base URL, default refresh interval, flag state/color mappings, and series/run type labels
- **utils.py**: Shared utilities for fetching JSON from NASCAR endpoints with caching support and URL normalization
- **styles.css**: Responsive design, container layouts, card styling, and CSS variables for theming

## Getting Started

### Prerequisites

- Python 3.10+
- pip or conda package manager

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/stevenjwang/nascar-dashboard.git
   cd nascar-dashboard
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Dashboard

```bash
python -m shiny run dashboard.py
```

The dashboard will start and automatically begin fetching live NASCAR data. Open the URL printed in the terminal, usually `http://127.0.0.1:8000`. Stop the server with Ctrl+C.

## Usage

### Live Tab
- Adjust the **Refresh Interval** to control how frequently live data updates (5-300 seconds)
- Use the **toggles** to show/hide optional columns (Loop Data, Speeds, Status)
- View the **Session Card** for current race info, track, and leader details
- Monitor the **Flag Tracker** to see caution and incident history
- Check the **Live Standings** for championship points

### Loop Data Tab
1. Select a **Year** (2018-present)
2. Choose a **Series** (Cup, Xfinity, Trucks)
3. Pick a **Race** from the selected year/series
4. **Check driver boxes** in the table to compare their performance
5. View **interactive graphs** showing running positions and lap times for selected drivers

## Performance Considerations

- **Concurrent Live Fetches**: Independent live endpoints are requested concurrently
- **Shared Live Snapshot**: Live API results are cached for 10 seconds per app process, and concurrent sessions share one in-flight refresh
- **Failure Backoff**: Failed live refreshes are briefly cached; the last successful snapshot is shown for up to 60 seconds with a stale-data notice
- **Bounded API Retries**: Transient network/server failures are retried with request timeouts
- **Expiring Data Cache**: Successful historical responses use endpoint-specific cache lifetimes; failures are not cached
- **Reactive Updates**: Only components that depend on changed data are re-rendered
- **Configurable Refresh**: Adjust refresh interval from 5 to 300 seconds; server-side limits apply even if a client submits an out-of-range value
- **Process Scope**: Live request sharing is per process; multi-worker deployments need a shared cache or a single poller to coordinate upstream traffic
- **Scroll Stability**: Background Shiny updates preserve the current page position unless the user scrolls or interacts during the update

## Development Roadmap

### Completed
- ✅ Live race leaderboard with real-time updates
- ✅ Live driver standings
- ✅ Loop data historical analytics
- ✅ Interactive lap time and position graphs
- ✅ Dark/light mode support

### Ideas
- 📋 Live qualifying data
- 📋 Pit stop analytics
- 📋 Statistical analysis of Driver Rating per team

## Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Credits

- NASCAR data provided by [NASCAR's official API](https://cf.nascar.com)
- Built with [Shiny for Python](https://github.com/posit-dev/py-shiny)
- Visualizations powered by [Plotly](https://plotly.com/)
- Special thanks to the NASCAR data documentation community

## Troubleshooting

### Dashboard not loading data
- Check your internet connection
- Verify NASCAR APIs are accessible: `https://cf.nascar.com/live/feeds/live-feed.json`
- Increase the refresh interval if you're hitting rate limits

### Graphs not showing
- Ensure you've selected drivers in the Loop Data tab
- Verify the selected year/series/race combination has available data

### Performance issues
- Reduce the refresh interval
- Limit the number of concurrent driver comparisons
- Clear browser cache

## Contact & Support

For issues, questions, or suggestions, please open an issue on GitHub.
