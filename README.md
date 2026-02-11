# 🌐 Site Status Monitor

A modern Streamlit dashboard for monitoring endpoint health with real-time status indicators and automatic refresh.

![Dashboard Screenshot](.github/assets/dashboard-screenshot.png)

## Features

- ✅ **Async Health Checks**: Non-blocking health monitoring with 15-minute caching
- 🎨 **Modern Dark Theme**: Sleek UI with glowing status indicators (Green/Yellow/Red)
- 🔄 **Auto-Refresh**: Automatic updates every 15 minutes
- 📊 **Detailed Metrics**: View latency, status codes, and last check times
- 💡 **Interactive Cards**: Click any site card for detailed status information
- ℹ️ **URL Tooltips**: Hover over info icons to see full URLs

## Installation & Setup

### Using UV (Recommended)

1. **Install dependencies**:

   ```bash
   uv sync
   ```

2. **Run the dashboard**:
   ```bash
   uv run streamlit run app.py
   ```

### Using pip

1. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

2. **Run the dashboard**:
   ```bash
   streamlit run app.py
   ```

## Configuration

Edit `sites.json` to add or modify monitored endpoints:

```json
{
  "sites": [
    {
      "title": "Google",
      "url": "https://google.com"
    },
    {
      "title": "Your API",
      "url": "https://api.example.com/health"
    }
  ]
}
```

## Status Indicators

- 🟢 **Healthy** (Green): HTTP 200 response
- 🟡 **Warning** (Yellow): HTTP 2xx-3xx (non-200) response
- 🔴 **Down** (Red): HTTP 4xx/5xx or connection error

## Technical Details

- **Cache TTL**: 15 minutes (900 seconds)
- **Auto-refresh**: Every 15 minutes (900,000 ms)
- **Request Timeout**: 10 seconds
- **Async Engine**: aiohttp for non-blocking requests

## Dependencies

### Core Packages

#### **streamlit** (≥1.31.0)

- **Purpose**: Primary web application framework
- **Role**: Provides the entire UI/UX layer including widgets, layouts, and page rendering
- **Usage in Project**:
  - Page configuration and layout management
  - Button components for site cards
  - Metric displays for status information
  - Session state management for selected site tracking
  - Custom CSS injection for dark theme styling
- **Why This Version**: Version 1.31.0+ includes improved caching mechanisms and better session state handling

#### **streamlit-autorefresh** (≥1.0.1)

- **Purpose**: Automatic page refresh component
- **Role**: Triggers periodic dashboard updates without manual user intervention
- **Usage in Project**:
  - Configured to refresh every 15 minutes (900,000 ms)
  - Ensures health check data stays current
  - Works seamlessly with Streamlit's caching to avoid redundant API calls
- **Key Feature**: Non-intrusive refresh that maintains user state

#### **aiohttp** (≥3.9.3)

- **Purpose**: Asynchronous HTTP client/server framework
- **Role**: Performs non-blocking health checks to monitored endpoints
- **Usage in Project**:
  - Async GET requests to check site availability
  - Configurable 10-second timeout per request
  - Handles redirects automatically
  - Returns HTTP status codes for health determination
- **Performance Benefit**: Allows concurrent health checks without blocking the main thread
- **Why Async**: Enables faster dashboard loading when monitoring multiple sites

#### **requests** (≥2.31.0)

- **Purpose**: HTTP library for Python
- **Role**: Fallback/alternative HTTP client (currently not actively used but available)
- **Usage in Project**:
  - Available for synchronous HTTP operations if needed
  - Provides familiar API for future enhancements
- **Note**: Currently, `aiohttp` handles all HTTP operations, but `requests` is included for compatibility and potential future use cases

### Additional Dependencies (Auto-installed)

These packages are automatically installed as dependencies of the core packages:

- **pandas**: Data manipulation (used internally by Streamlit)
- **numpy**: Numerical operations (Streamlit dependency)
- **pyarrow**: Efficient data serialization (Streamlit caching)
- **altair**: Declarative visualization (Streamlit charts)
- **pillow**: Image processing (Streamlit media handling)
- **tornado**: Async networking (Streamlit server)
- **click**: CLI interface (Streamlit commands)

### Installation Methods

**Using UV (Recommended)**:

```bash
uv sync
```

UV provides faster dependency resolution and better reproducibility.

**Using pip**:

```bash
pip install -r requirements.txt
```

Traditional pip installation for compatibility with existing workflows.

## Project Structure

```
sitestatus/
├── app.py              # Main Streamlit application
├── sites.json          # Site configuration
├── requirements.txt    # Python dependencies
├── pyproject.toml      # UV/pip configuration
└── README.md           # This file
```

## License

MIT
