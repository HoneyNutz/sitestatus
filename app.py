import streamlit as st
import json
import asyncio
import aiohttp
import time
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# Configure page
st.set_page_config(
    page_title="Site Status Monitor",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for modern dark theme with glowing status indicators
st.markdown("""
<style>
    /* Dark theme base */
    .stApp {
        background-color: #0e1117;
    }
    
    /* Hide Streamlit header and make toolbar dark */
    header[data-testid="stHeader"] {
        background-color: #0e1117 !important;
    }
    
    /* Dark toolbar */
    .stAppToolbar {
        background-color: #0e1117 !important;
    }
    
    /* Override button text to be dark */
    button[kind="secondary"] {
        background-color: #1a1d29 !important;
        color: #2d3142 !important;
        border: 1px solid #2d3142 !important;
    }
    
    button[kind="secondary"]:hover {
        background-color: #252936 !important;
        color: #4a5568 !important;
        border-color: #4a5568 !important;
    }
    
    /* Status indicators with glowing effect */
    .status-dot {
        width: 12px;
        height: 12px;
        border-radius: 50%;
        display: inline-block;
        margin-right: 8px;
        animation: pulse 2s infinite;
    }
    
    .status-healthy {
        background-color: #00ff88;
        box-shadow: 0 0 10px #00ff88, 0 0 20px #00ff88, 0 0 30px #00ff88;
    }
    
    .status-warning {
        background-color: #ffbb00;
        box-shadow: 0 0 10px #ffbb00, 0 0 20px #ffbb00, 0 0 30px #ffbb00;
    }
    
    .status-down {
        background-color: #ff3366;
        box-shadow: 0 0 10px #ff3366, 0 0 20px #ff3366, 0 0 30px #ff3366;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.6; }
    }
    
    /* Site card styling */
    .site-card {
        background: linear-gradient(135deg, #1a1d29 0%, #252936 100%);
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        border: 1px solid #2d3142;
        transition: all 0.3s ease;
        cursor: pointer;
        position: relative;
    }
    
    .site-card:hover {
        border-color: #4a5568;
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
    }
    
    .site-title {
        font-size: 1.3em;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 8px;
    }
    
    .site-url {
        font-size: 0.9em;
        color: #8b92a8;
        font-family: monospace;
    }
    
    /* Info icon tooltip */
    .info-icon {
        display: inline-block;
        width: 18px;
        height: 18px;
        background-color: #4a5568;
        color: #ffffff;
        border-radius: 50%;
        text-align: center;
        line-height: 18px;
        font-size: 12px;
        cursor: help;
        margin-left: 8px;
        position: relative;
    }
    
    .info-icon:hover::after {
        content: attr(data-url);
        position: absolute;
        bottom: 125%;
        left: 50%;
        transform: translateX(-50%);
        background-color: #2d3142;
        color: #ffffff;
        padding: 8px 12px;
        border-radius: 6px;
        white-space: nowrap;
        z-index: 1000;
        font-size: 11px;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
    }
    
    /* Detail view styling */
    .detail-card {
        background: linear-gradient(135deg, #1e2230 0%, #2a2f3f 100%);
        border-radius: 12px;
        padding: 24px;
        border: 1px solid #3d4354;
        margin-top: 20px;
    }
    
    .metric-row {
        display: flex;
        justify-content: space-around;
        margin-top: 20px;
    }
    
    .metric-item {
        text-align: center;
    }
    
    .metric-label {
        font-size: 0.85em;
        color: #8b92a8;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .metric-value {
        font-size: 1.8em;
        font-weight: 700;
        color: #ffffff;
        margin-top: 8px;
    }
    
    /* Header styling */
    .dashboard-header {
        text-align: center;
        padding: 30px 0;
        margin-bottom: 30px;
        border-bottom: 2px solid #2d3142;
    }
    
    .dashboard-title {
        font-size: 2.5em;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 10px;
    }
    
    .last-update {
        font-size: 0.9em;
        color: #8b92a8;
    }
</style>
""", unsafe_allow_html=True)

# Auto-refresh every 15 minutes (900000 ms)
st_autorefresh(interval=900000, key="datarefresh")

@st.cache_data(ttl=900)  # Cache for 15 minutes (900 seconds)
def check_site_health(url: str) -> dict:
    """
    Perform health check on a single site.
    Returns dict with status, latency, status_code, and timestamp.
    """
    try:
        start_time = time.time()
        
        # Use asyncio to perform async request
        async def fetch():
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, allow_redirects=True) as response:
                    return response.status
        
        # Run async function
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        status_code = loop.run_until_complete(fetch())
        loop.close()
        
        latency = round((time.time() - start_time) * 1000, 2)  # Convert to ms
        
        # Determine health status
        if status_code == 200:
            status = "healthy"
        elif 200 <= status_code < 400:
            status = "warning"
        else:
            status = "down"
            
        return {
            "status": status,
            "latency": latency,
            "status_code": status_code,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "error": None
        }
        
    except asyncio.TimeoutError:
        return {
            "status": "down",
            "latency": None,
            "status_code": None,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "error": "Request timeout"
        }
    except Exception as e:
        return {
            "status": "down",
            "latency": None,
            "status_code": None,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "error": str(e)
        }

def load_sites():
    """Load sites from JSON file."""
    try:
        with open('sites.json', 'r') as f:
            data = json.load(f)
            return data.get('sites', [])
    except FileNotFoundError:
        st.error("❌ sites.json file not found!")
        return []
    except json.JSONDecodeError:
        st.error("❌ Invalid JSON format in sites.json!")
        return []

def get_status_html(status: str) -> str:
    """Generate HTML for status indicator."""
    status_class = f"status-{status}"
    status_text = status.capitalize()
    return f'<span class="status-dot {status_class}"></span>{status_text}'

def main():
    # Header
    st.markdown("""
    <div class="dashboard-header">
        <div class="dashboard-title">🌐 Site Status Monitor</div>
        <div class="last-update">Auto-refreshes every 15 minutes</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Load sites
    sites = load_sites()
    
    if not sites:
        st.warning("No sites configured. Please add sites to sites.json")
        return
    
    # Initialize session state for selected site
    if 'selected_site' not in st.session_state:
        st.session_state.selected_site = None
    
    # Create grid layout for site cards
    cols = st.columns(3)
    
    for idx, site in enumerate(sites):
        col = cols[idx % 3]
        
        with col:
            # Check health
            health = check_site_health(site['url'])
            
            # Create clickable card
            card_key = f"card_{idx}"
            
            if st.button(
                f"{site['title']}",
                key=card_key,
                use_container_width=True,
                type="secondary"
            ):
                st.session_state.selected_site = {
                    **site,
                    **health
                }
            
            # Display status with custom HTML
            status_html = get_status_html(health['status'])
            st.markdown(f"""
            <div style="text-align: center; margin-top: -10px;">
                {status_html}
                <span class="info-icon" data-url="{site['url']}" title="Click for details">ℹ️</span>
            </div>
            """, unsafe_allow_html=True)
            
            # Show basic metrics
            if health['latency']:
                st.caption(f"⚡ {health['latency']}ms")
            else:
                st.caption("⚡ N/A")
    
    # Display detailed view if a site is selected
    if st.session_state.selected_site:
        st.markdown("---")
        st.markdown("<h3 style='color: #8b92a8;'>📊 Detailed Status View</h3>", unsafe_allow_html=True)
        
        selected = st.session_state.selected_site
        
        # Create columns for metrics
        metric_cols = st.columns(4)
        
        with metric_cols[0]:
            st.metric("Site", selected['title'])
        
        with metric_cols[1]:
            status_emoji = {
                'healthy': '✅',
                'warning': '⚠️',
                'down': '❌'
            }
            st.metric(
                "Status",
                selected['status'].capitalize(),
                delta=status_emoji.get(selected['status'], '❓')
            )
        
        with metric_cols[2]:
            if selected['latency']:
                st.metric("Latency", f"{selected['latency']} ms")
            else:
                st.metric("Latency", "N/A")
        
        with metric_cols[3]:
            if selected['status_code']:
                st.metric("Status Code", selected['status_code'])
            else:
                st.metric("Status Code", "N/A")
        
        # Additional details
        st.markdown("<h4 style='color: #8b92a8;'>🔗 URL</h4>", unsafe_allow_html=True)
        st.code(selected['url'], language=None)
        
        st.markdown("<h4 style='color: #8b92a8;'>🕐 Last Check</h4>", unsafe_allow_html=True)
        st.info(selected['timestamp'])
        
        if selected.get('error'):
            st.markdown("<h4 style='color: #8b92a8;'>⚠️ Error Details</h4>", unsafe_allow_html=True)
            st.error(selected['error'])
        
        # Clear selection button
        if st.button("← Back to Overview", type="primary"):
            st.session_state.selected_site = None
            st.rerun()

if __name__ == "__main__":
    main()
