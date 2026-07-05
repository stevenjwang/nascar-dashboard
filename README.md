# NASCAR Dashboard

A real-time interactive web dashboard for live NASCAR race data, built with Python and Shiny. This dashboard provides live race updates, driver standings, loop data analytics, and historical performance metrics with a responsive, modern UI.

## Overview

This dashboard consumes NASCAR's official JSON endpoints to deliver real-time race intelligence. It features a live leaderboard with detailed driver telemetry, current standings, historical loop data analysis, and lap-by-lap performance tracking. The responsive design supports both light and dark modes.

## Features

### Live Race Feed
- **Real-time Leaderboard**: Live lap-by-lap race position updates with driver names, car numbers, and manufacturers
- **Detailed Driver Telemetry**: Optional columns for loop data, speed metrics, and on-track status
- **Live Cup Standings**: Current driver points and championship rankings
- **Flag Tracker**: Visual representation of race status (green, yellow, red, checkered)
- **Session Information**: Current race details, track name, session type, and lap progress

### Loop Data Analytics
- **Year/Series Selection**: Browse historical data from 2018-present across Cup, Xfinity, and Truck Series
- **Interactive Position Graphs**: Visualize driver running position changes throughout selected races
- **Lap Time Analysis**: Compare driver lap time performance with min/max range calculations
- **Driver Filtering**: Select specific drivers to compare across detailed metrics (finishing position, average position, best/worst position, etc.)
- **Comprehensive Statistics**: Track passing metrics, gained/lost laps, and position changes

### User Experience
- **Automatic Data Refresh**: Configurable refresh intervals (5-300 seconds) for live data
- **Dark/Light Mode**: Toggle between themes for comfortable viewing
- **Responsive Tables**: Sortable data grids with optional column visibility
- **Error Handling**: Graceful error messages for data loading issues

## Data Sources

All live race and standings data is fetched from NASCAR's official JSON endpoints:
- `https://cf.nascar.com/live/feeds/live-feed.json` — Live race feed with vehicle positions and lap data
- `https://cf.nascar.com/live/feeds/live-points.json` — Current season standings
- `https://cf.nascar.com/live/feeds/live-flag-data.json` — Flag state and caution data
- `https://cf.nascar.com/cacher/` — Historical race results and driver information
- `https://cf.nascar.com/loopstats/prod/` — Historical loop data and performance metrics

## Tech Stack

- **Backend**: Python (84.7%)
  - [Shiny](https://github.com/posit-dev/py-shiny) — Interactive web framework
  - [Plotly](https://plotly.com/) — Interactive data visualization
  - [Pandas](https://pandas.pydata.org/) — Data manipulation and analysis
  - [HTTPX](https://www.python-httpx.org/) — Async HTTP requests
- **Frontend**: CSS (15.3%)
  - Custom responsive styling with CSS variables
  - Dark/light mode theming

## Project Structure

```
├── dashboard.py       # Main Shiny app UI and server logic
├── components.py      # Reusable UI components and table builders
├── config.py          # Configuration (API URLs, labels, colors)
├── utils.py           # Utility functions (data fetching, caching, URL normalization)
├── styles.css         # Custom styling and theming
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

### Key Modules

- **dashboard.py**: Defines the Shiny app UI (navbar with Live/Loop Data tabs) and all reactive server functions for data fetching, processing, and rendering
- **components.py**: Custom Shiny UI components (summary cards, tables, error messages) and data frame builders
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
python dashboard.py
```

The dashboard will start and automatically begin fetching live NASCAR data. Open your browser to `http://localhost:8000` (or the URL provided in your terminal).

## Usage

### Live Tab
- Adjust the **Refresh Interval** to control how frequently live data updates (5-300 seconds)
- Use the **toggles** to show/hide optional columns (Loop Data, Speeds, Status)
- View the **Session Card** for current race info, track, and leader details
- Monitor the **Flag Tracker** to see caution and incident history
- Check the **Cup Standings** for championship points

### Loop Data Tab
1. Select a **Year** (2018-present)
2. Choose a **Series** (Cup, Xfinity, Trucks)
3. Pick a **Race** from the selected year/series
4. **Check driver boxes** in the table to compare their performance
5. View **interactive graphs** showing running positions and lap times for selected drivers

## API Response Structure

The dashboard expects NASCAR API responses in the following formats:

### Live Feed (`live-feed.json`)
```json
{
  "run_name": "...",
  "track_name": "...",
  "series_id": 1,
  "run_type": 3,
  "lap_number": 25,
  "laps_in_race": 400,
  "flag_state": 1,
  "vehicles": [
    {
      "vehicle_number": "3",
      "running_position": 1,
      "driver": { "full_name": "..." },
      ...
    }
  ]
}
```

### Points (`live-points.json`)
```json
[
  {
    "driver_id": 123,
    "full_name": "...",
    "points": 2500,
    ...
  }
]
```

## Performance Considerations

- **Data Caching**: Historical data is cached to reduce API calls
- **Reactive Updates**: Only components that depend on changed data are re-rendered
- **Configurable Refresh**: Adjust refresh interval based on network conditions and desired responsiveness

## Development Roadmap

### Completed
- ✅ Live race leaderboard with real-time updates
- ✅ Live driver standings
- ✅ Loop data historical analytics
- ✅ Interactive lap time and position graphs
- ✅ Dark/light mode support

### In Progress
- 🔄 Advanced filtering and search
- 🔄 Driver comparison tools
- 🔄 Historical trend analysis

### Planned
- 📋 Race calendar and schedule
- 📋 Pit stop analytics
- 📋 Weather conditions overlay
- 📋 Customizable dashboards
- 📋 Data export functionality

## Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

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
