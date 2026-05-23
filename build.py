import json
import os

def build_app():
    # Read GeoJSON
    try:
        with open('STADIUM_MELBOURNE.geojson', 'r', encoding='utf-8') as f:
            geojson_data = f.read()
    except Exception as e:
        print(f"Error reading GeoJSON: {e}")
        return

    # Define parts of the HTML
    head_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Melbourne Stadium Data | Interactive Web GIS</title>
    
    <!-- Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Poppins:wght@500;600;700;800&family=Roboto+Mono:wght@400;500&display=swap" rel="stylesheet">
    
    <!-- Icons -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    
    <!-- Leaflet & Plugins CSS -->
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css" />
    <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css" />
    
    <!-- Chart.js -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

    <style>
        /* CSS Variables & Theme */
        :root {
            /* Light Theme */
            --bg-color: #f8fafc;
            --text-main: #1e293b;
            --text-muted: #64748b;
            --card-bg: rgba(255, 255, 255, 0.7);
            --card-border: rgba(255, 255, 255, 0.5);
            --nav-bg: rgba(255, 255, 255, 0.8);
            --primary: #0ea5e9;
            --secondary: #3b82f6;
            --accent: #f97316;
            --shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.1);
            --glass-blur: blur(12px);
            
            /* Legend Colors */
            --color-football: #ef4444;
            --color-cricket: #22c55e;
            --color-multi: #3b82f6;
            --color-soccer: #f97316;
            --color-basketball: #a855f7;
        }

        [data-theme="dark"] {
            /* Dark Theme */
            --bg-color: #0f172a;
            --text-main: #f8fafc;
            --text-muted: #cbd5e1;
            --card-bg: rgba(30, 41, 59, 0.7);
            --card-border: rgba(255, 255, 255, 0.1);
            --nav-bg: rgba(15, 23, 42, 0.8);
            --primary: #38bdf8;
            --secondary: #60a5fa;
            --shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        }

        /* Base Styles */
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Inter', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            transition: background-color 0.3s, color 0.3s;
            overflow-x: hidden;
        }
        h1, h2, h3, h4, h5, h6 { font-family: 'Poppins', sans-serif; }
        .mono { font-family: 'Roboto Mono', monospace; }
        
        /* Glassmorphism Utilities */
        .glass {
            background: var(--card-bg);
            backdrop-filter: var(--glass-blur);
            -webkit-backdrop-filter: var(--glass-blur);
            border: 1px solid var(--card-border);
            border-radius: 16px;
            box-shadow: var(--shadow);
        }

        /* Navigation */
        nav {
            position: fixed;
            top: 0; width: 100%; z-index: 1000;
            padding: 1rem 2rem;
            display: flex; justify-content: space-between; align-items: center;
        }
        .nav-links { display: flex; gap: 2rem; }
        .nav-links a {
            color: var(--text-main); text-decoration: none; font-weight: 500;
            padding: 0.5rem 1rem; border-radius: 8px; transition: all 0.3s;
            cursor: pointer;
        }
        .nav-links a:hover, .nav-links a.active {
            background: rgba(14, 165, 233, 0.1); color: var(--primary);
        }
        .theme-toggle {
            cursor: pointer; font-size: 1.2rem; padding: 0.5rem;
            border-radius: 50%; background: var(--card-bg); border: 1px solid var(--card-border);
            color: var(--text-main);
        }

        /* SPA Layout */
        .page { display: none; padding-top: 80px; min-height: 100vh; animation: fadeIn 0.4s ease; }
        .page.active { display: block; }
        
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

        /* --- Page 1: Home --- */
        #page-home .hero {
            height: 80vh; display: flex; flex-direction: column; justify-content: center; align-items: center;
            text-align: center; padding: 2rem;
            background: radial-gradient(circle at top right, rgba(14, 165, 233, 0.1), transparent),
                        radial-gradient(circle at bottom left, rgba(168, 85, 247, 0.1), transparent);
        }
        .hero h1 { font-size: 4rem; margin-bottom: 1rem; background: -webkit-linear-gradient(45deg, var(--primary), var(--accent)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .hero p { font-size: 1.2rem; color: var(--text-muted); max-width: 600px; margin-bottom: 2rem; }
        .btn {
            padding: 0.8rem 1.5rem; border: none; border-radius: 8px; font-weight: 600; cursor: pointer;
            transition: all 0.2s; font-family: 'Inter', sans-serif;
        }
        .btn-primary { background: var(--primary); color: white; box-shadow: 0 4px 14px rgba(14, 165, 233, 0.4); }
        .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(14, 165, 233, 0.6); }

        .dashboard-stats { display: flex; gap: 2rem; justify-content: center; margin-top: 3rem; flex-wrap: wrap; }
        .stat-card { padding: 1.5rem 2.5rem; text-align: center; min-width: 200px; }
        .stat-card h3 { font-size: 2.5rem; color: var(--primary); margin-bottom: 0.5rem; }
        .stat-card p { color: var(--text-muted); font-weight: 500; }

        /* --- Page 2: Interactive Map --- */
        #page-map { padding-top: 70px; height: 100vh; overflow: hidden; }
        .map-container { display: flex; height: calc(100vh - 70px); position: relative; }
        
        .sidebar {
            width: 380px; height: 100%; overflow-y: auto; padding: 1.5rem;
            background: var(--card-bg); backdrop-filter: var(--glass-blur); border-right: 1px solid var(--card-border);
            display: flex; flex-direction: column; gap: 1.5rem; z-index: 10;
            transition: transform 0.3s;
        }
        
        .search-box { position: relative; }
        .search-box input {
            width: 100%; padding: 1rem 1rem 1rem 2.5rem; border-radius: 12px;
            border: 1px solid var(--card-border); background: var(--bg-color); color: var(--text-main);
            outline: none; font-family: 'Inter';
        }
        .search-box i { position: absolute; left: 1rem; top: 1.1rem; color: var(--text-muted); }

        .filter-section { display: flex; flex-direction: column; gap: 0.5rem; }
        .filter-pill {
            display: inline-block; padding: 0.4rem 0.8rem; border-radius: 20px; font-size: 0.85rem;
            background: rgba(100, 116, 139, 0.1); cursor: pointer; transition: all 0.2s;
            border: 1px solid transparent; margin-right: 0.5rem; margin-bottom: 0.5rem;
        }
        .filter-pill.active { background: rgba(14, 165, 233, 0.2); border-color: var(--primary); color: var(--primary); }

        #stadium-list { display: flex; flex-direction: column; gap: 1rem; flex: 1; }
        .stadium-card {
            padding: 1rem; border-radius: 12px; background: rgba(100, 116, 139, 0.05);
            border: 1px solid var(--card-border); cursor: pointer; transition: all 0.2s;
            display: flex; flex-direction: column; gap: 0.5rem;
        }
        .stadium-card:hover { transform: translateY(-2px); border-color: var(--primary); background: rgba(100, 116, 139, 0.1); }
        .stadium-card-header { display: flex; justify-content: space-between; align-items: flex-start; }
        .stadium-card-title { font-weight: 600; font-size: 1.1rem; }
        .stadium-type-badge { font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; font-weight: 500; }
        .stadium-meta { display: flex; justify-content: space-between; font-size: 0.85rem; color: var(--text-muted); }

        #map { flex: 1; height: 100%; z-index: 1; }

        /* Custom Map Controls & Popups */
        .leaflet-popup-content-wrapper { background: var(--bg-color); color: var(--text-main); border-radius: 12px; box-shadow: var(--shadow); }
        .leaflet-popup-tip { background: var(--bg-color); }
        .popup-custom { width: 260px; }
        .popup-img { width: 100%; height: 120px; object-fit: cover; border-radius: 8px; margin-bottom: 0.5rem; background: #ddd; }
        .popup-title { font-family: 'Poppins'; font-size: 1.1rem; margin-bottom: 0.3rem; }
        .popup-info { font-size: 0.85rem; color: var(--text-muted); margin-bottom: 0.2rem; }
        .popup-actions { display: flex; gap: 0.5rem; margin-top: 1rem; }
        .popup-btn { flex: 1; padding: 0.5rem; text-align: center; font-size: 0.8rem; border-radius: 6px; text-decoration: none; }

        .legend-control {
            background: var(--card-bg); backdrop-filter: var(--glass-blur);
            padding: 1rem; border-radius: 12px; border: 1px solid var(--card-border);
            color: var(--text-main); box-shadow: var(--shadow);
        }
        .legend-item { display: flex; align-items: center; margin-bottom: 0.5rem; font-size: 0.85rem; cursor: pointer; }
        .legend-color { width: 16px; height: 16px; border-radius: 4px; margin-right: 0.5rem; }

        /* --- Page 3: Detail --- */
        #page-detail { padding: 80px 2rem 2rem; max-width: 1200px; margin: 0 auto; }
        .detail-header {
            height: 300px; border-radius: 20px; overflow: hidden; position: relative;
            background: linear-gradient(45deg, var(--primary), var(--accent));
            display: flex; align-items: flex-end; padding: 2rem; color: white;
            margin-bottom: 2rem; box-shadow: var(--shadow);
        }
        .detail-header-content { position: relative; z-index: 2; text-shadow: 0 2px 4px rgba(0,0,0,0.5); }
        .detail-title { font-size: 3rem; margin-bottom: 0.5rem; }
        .detail-badges { display: flex; gap: 1rem; }
        .badge { padding: 0.3rem 0.8rem; border-radius: 20px; background: rgba(255,255,255,0.2); backdrop-filter: blur(4px); font-size: 0.9rem; }

        .detail-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 2rem; margin-bottom: 2rem; }
        .detail-card { padding: 1.5rem; display: flex; flex-direction: column; gap: 1rem; }
        .detail-card h3 { display: flex; align-items: center; gap: 0.5rem; border-bottom: 1px solid var(--card-border); padding-bottom: 0.5rem; }
        .detail-row { display: flex; justify-content: space-between; font-size: 0.95rem; }
        .detail-row span:first-child { color: var(--text-muted); }
        .detail-row span:last-child { font-weight: 500; text-align: right; }
        
        #detail-minimap { height: 200px; border-radius: 12px; width: 100%; z-index: 1;}

        /* --- Page 4: Analytics --- */
        #page-analytics { padding: 80px 2rem 2rem; max-width: 1400px; margin: 0 auto; }
        .chart-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 2rem; margin-top: 2rem; }
        .chart-card { padding: 1.5rem; display: flex; flex-direction: column; align-items: center; }
        .chart-container { width: 100%; height: 300px; position: relative; }

        /* --- Page 5: About --- */
        #page-about { padding: 80px 2rem 2rem; max-width: 800px; margin: 0 auto; }
        .about-content { padding: 2rem; line-height: 1.6; }
        .about-content h2 { margin-top: 2rem; margin-bottom: 1rem; color: var(--primary); }
        .about-content p { margin-bottom: 1rem; color: var(--text-muted); }
        .accordion { margin-top: 1rem; }
        .accordion-item { border-bottom: 1px solid var(--card-border); padding: 1rem 0; cursor: pointer; }
        .accordion-title { font-weight: 600; display: flex; justify-content: space-between; }
        .accordion-content { display: none; padding-top: 1rem; color: var(--text-muted); font-size: 0.95rem; }

        /* Responsive */
        @media (max-width: 768px) {
            .map-container { flex-direction: column; }
            .sidebar { width: 100%; height: 40%; border-right: none; border-bottom: 1px solid var(--card-border); }
            #map { height: 60%; }
            .hero h1 { font-size: 2.5rem; }
            .nav-links { display: none; } /* Simplified for prototype, would need hamburger menu */
        }
    </style>
</head>
<body>

    <!-- Navigation -->
    <nav class="glass" id="main-nav">
        <div style="font-weight: 700; font-size: 1.2rem; font-family: 'Poppins';">
            <i class="fa-solid fa-map-location-dot" style="color: var(--primary); margin-right: 8px;"></i>
            MelbStadium<span style="color: var(--primary);">GIS</span>
        </div>
        <div class="nav-links">
            <a onclick="navigateTo('home')" id="link-home" class="active">Home</a>
            <a onclick="navigateTo('map')" id="link-map">Map Dashboard</a>
            <a onclick="navigateTo('analytics')" id="link-analytics">Analytics</a>
            <a onclick="navigateTo('about')" id="link-about">About</a>
        </div>
        <div>
            <button class="theme-toggle" onclick="toggleTheme()" title="Toggle Dark/Light Mode">
                <i class="fa-solid fa-moon" id="theme-icon"></i>
            </button>
        </div>
    </nav>

    <main>
        <!-- Page 1: Home -->
        <section id="page-home" class="page active">
            <div class="hero">
                <div class="glass" style="padding: 3rem; border-radius: 24px; max-width: 800px;">
                    <h1>Discover Melbourne's Iconic Stadiums</h1>
                    <p>A premium interactive geographic information system exploring the sports infrastructure of Australia's sporting capital.</p>
                    <button class="btn btn-primary" onclick="navigateTo('map')">
                        <i class="fa-solid fa-map"></i> Explore Interactive Map
                    </button>
                    
                    <div class="dashboard-stats">
                        <div class="stat-card glass">
                            <h3 class="mono counter" id="home-total-stadiums">0</h3>
                            <p>Total Stadiums</p>
                        </div>
                        <div class="stat-card glass">
                            <h3 class="mono counter" id="home-avg-capacity">0</h3>
                            <p>Avg Capacity</p>
                        </div>
                        <div class="stat-card glass">
                            <h3 class="mono" id="home-top-type">-</h3>
                            <p>Dominant Type</p>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- Page 2: Map Dashboard -->
        <section id="page-map" class="page">
            <div class="map-container">
                <div class="sidebar">
                    <div>
                        <h2 style="margin-bottom: 0.5rem;">Stadium Explorer</h2>
                        <p style="color: var(--text-muted); font-size: 0.9rem;">Filter and discover venues.</p>
                    </div>
                    
                    <div class="search-box">
                        <i class="fa-solid fa-search"></i>
                        <input type="text" id="search-input" placeholder="Search by name or type..." oninput="filterStadiums()">
                    </div>
                    
                    <div class="filter-section">
                        <div style="font-weight: 600; font-size: 0.9rem; margin-bottom: 0.5rem;">Filter by Type:</div>
                        <div id="type-filters">
                            <span class="filter-pill active" onclick="toggleFilter(this, 'All')">All</span>
                            <span class="filter-pill" onclick="toggleFilter(this, 'Football')">Football</span>
                            <span class="filter-pill" onclick="toggleFilter(this, 'Cricket')">Cricket</span>
                            <span class="filter-pill" onclick="toggleFilter(this, 'Multi-purpose')">Multi-purpose</span>
                            <span class="filter-pill" onclick="toggleFilter(this, 'Soccer')">Soccer</span>
                            <span class="filter-pill" onclick="toggleFilter(this, 'Basketball')">Basketball</span>
                        </div>
                    </div>
                    
                    <div style="font-weight: 600; font-size: 0.9rem; border-top: 1px solid var(--card-border); padding-top: 1rem;">
                        Results (<span id="result-count">0</span>)
                    </div>
                    
                    <div id="stadium-list">
                        <!-- Stadium cards populated by JS -->
                    </div>
                </div>
                
                <div id="map"></div>
            </div>
        </section>

        <!-- Page 3: Detail -->
        <section id="page-detail" class="page">
            <button class="btn glass" onclick="navigateTo('map')" style="margin-bottom: 1rem; color: var(--text-main);">
                <i class="fa-solid fa-arrow-left"></i> Back to Map
            </button>
            
            <div class="detail-header" id="detail-header">
                <div class="detail-header-content">
                    <h1 class="detail-title" id="detail-name">Stadium Name</h1>
                    <div class="detail-badges">
                        <span class="badge" id="detail-type-badge"><i class="fa-solid fa-tag"></i> Type</span>
                        <span class="badge" id="detail-rating-badge"><i class="fa-solid fa-star"></i> Rating</span>
                    </div>
                </div>
            </div>
            
            <div class="detail-grid">
                <div class="detail-card glass">
                    <h3><i class="fa-solid fa-circle-info"></i> General Info</h3>
                    <div class="detail-row"><span>Location</span><span id="detail-address">Melbourne, VIC</span></div>
                    <div class="detail-row"><span>Capacity</span><span id="detail-capacity" class="mono">0</span></div>
                    <div class="detail-row"><span>Year Built</span><span id="detail-year" class="mono">1900</span></div>
                    <div class="detail-row"><span>OSM ID</span><span id="detail-osmid" class="mono">0</span></div>
                </div>
                
                <div class="detail-card glass" style="grid-column: span 2;">
                    <h3><i class="fa-solid fa-map-pin"></i> Location Context</h3>
                    <div id="detail-minimap"></div>
                </div>
                
                <div class="detail-card glass">
                    <h3><i class="fa-solid fa-chart-pie"></i> Usage Statistics</h3>
                    <div class="chart-container" style="height: 200px;">
                        <canvas id="detail-util-chart"></canvas>
                    </div>
                </div>
                
                <div class="detail-card glass">
                    <h3><i class="fa-solid fa-bolt"></i> Quick Actions</h3>
                    <div style="display: flex; flex-direction: column; gap: 0.8rem; margin-top: 1rem;">
                        <button class="btn btn-primary"><i class="fa-solid fa-globe"></i> Visit Official Website</button>
                        <button class="btn glass" style="color: var(--text-main);"><i class="fa-solid fa-route"></i> Get Directions</button>
                        <button class="btn glass" style="color: var(--text-main);" onclick="toggleFavorite()"><i class="fa-solid fa-heart" id="fav-icon"></i> Add to Favorites</button>
                    </div>
                </div>
            </div>
        </section>

        <!-- Page 4: Analytics -->
        <section id="page-analytics" class="page">
            <h1 style="margin-bottom: 2rem;">Data Insights & Analytics</h1>
            
            <div class="dashboard-stats" id="analytics-stats">
                <!-- Populated by JS -->
            </div>
            
            <div class="chart-grid">
                <div class="chart-card glass">
                    <h3>Stadium Distribution by Type</h3>
                    <div class="chart-container"><canvas id="typeChart"></canvas></div>
                </div>
                <div class="chart-card glass">
                    <h3>Top 10 Stadiums by Capacity</h3>
                    <div class="chart-container"><canvas id="capacityChart"></canvas></div>
                </div>
                <div class="chart-card glass" style="grid-column: 1 / -1;">
                    <h3>Capacity vs Year Built (Scatter)</h3>
                    <div class="chart-container" style="height: 400px;"><canvas id="scatterChart"></canvas></div>
                </div>
            </div>
        </section>

        <!-- Page 5: About -->
        <section id="page-about" class="page">
            <div class="about-content glass">
                <h1 style="font-size: 2.5rem; text-align: center; margin-bottom: 1rem;">About MelbStadium<span style="color:var(--primary)">GIS</span></h1>
                <p style="text-align: center; font-size: 1.1rem; margin-bottom: 2rem;">A premium interactive visualization of Melbourne's stadium infrastructure.</p>
                
                <h2><i class="fa-solid fa-database"></i> Data Sources</h2>
                <p>This application utilizes spatial data exported from OpenStreetMap via the HotOSM Raw Data API. The data covers polygons representing leisure stadiums and sporting arenas within the Melbourne metropolitan area.</p>
                
                <h2><i class="fa-solid fa-microchip"></i> Technology Stack</h2>
                <ul>
                    <li><strong>Frontend:</strong> Vanilla HTML, CSS, JavaScript (No frameworks)</li>
                    <li><strong>Mapping:</strong> Leaflet.js, Leaflet.markercluster</li>
                    <li><strong>Visualization:</strong> Chart.js</li>
                    <li><strong>Styling:</strong> Custom CSS Variables, Glassmorphism, Google Fonts</li>
                </ul>

                <h2><i class="fa-solid fa-circle-question"></i> FAQ</h2>
                <div class="accordion">
                    <div class="accordion-item" onclick="toggleAccordion(this)">
                        <div class="accordion-title">How is the radius calculated? <i class="fa-solid fa-chevron-down"></i></div>
                        <div class="accordion-content">Radius is calculated dynamically based on the venue's capacity. Small venues (<20k) get a 500m radius, medium (20k-50k) get 1km, and large (>50k) get 2km coverage.</div>
                    </div>
                    <div class="accordion-item" onclick="toggleAccordion(this)">
                        <div class="accordion-title">Where does the capacity data come from? <i class="fa-solid fa-chevron-down"></i></div>
                        <div class="accordion-content">As raw OSM data often lacks detailed attributes, missing data like capacity, specific types, and build years are procedurally generated for demonstration purposes based on the polygon's geometric properties and OSM ID.</div>
                    </div>
                </div>
            </div>
        </section>
    </main>

    <!-- Leaflet & JS -->
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>
    
    <script>
        // Insert GeoJSON data
        const rawGeoJSON = """ + geojson_data + """;
"""
    
    js_logic = """
        // ==========================================
        // 1. DATA PROCESSING & ENRICHMENT
        // ==========================================
        
        let enrichedGeoJSON = { type: "FeatureCollection", features: [] };
        let stadiumData = [];
        let currentDetailId = null;

        // Deterministic random generator based on seed
        function seededRandom(seed) {
            let x = Math.sin(seed++) * 10000;
            return x - Math.floor(x);
        }

        // Calculate rough area of polygon to estimate size
        function getRoughArea(coords) {
            if (!coords || !coords[0] || coords[0].length < 3) return 1000;
            let area = 0;
            let ring = coords[0];
            for (let i = 0; i < ring.length - 1; i++) {
                area += (ring[i][0] * ring[i+1][1]) - (ring[i+1][0] * ring[i][1]);
            }
            return Math.abs(area) * 10000000; // Arbitrary multiplier for scale
        }

        function enrichData() {
            const types = [
                { name: 'Football', color: '#ef4444', icon: 'fa-football' },
                { name: 'Cricket', color: '#22c55e', icon: 'fa-baseball-bat-ball' },
                { name: 'Multi-purpose', color: '#3b82f6', icon: 'fa-building' },
                { name: 'Soccer', color: '#f97316', icon: 'fa-futbol' },
                { name: 'Basketball', color: '#a855f7', icon: 'fa-basketball' }
            ];

            rawGeoJSON.features.forEach(feature => {
                let props = feature.properties;
                let id = props.osm_id || Math.floor(Math.random() * 1000000);
                let area = 0;
                
                if (feature.geometry && feature.geometry.coordinates) {
                    area = getRoughArea(feature.geometry.coordinates);
                }
                
                // Deterministic attributes
                let typeIdx = Math.floor(seededRandom(id) * types.length);
                let typeObj = types[typeIdx];
                
                let capacityBase = Math.floor(area * 100);
                // Clamp capacity
                let capacity = Math.max(5000, Math.min(100000, capacityBase));
                if(props.name && props.name.includes("Melbourne Cricket Ground")) capacity = 100024;
                if(props.name && props.name.includes("Marvel Stadium")) capacity = 53359;
                
                let year = 1850 + Math.floor(seededRandom(id + 1) * 170);
                let rating = (3.0 + seededRandom(id + 2) * 2.0).toFixed(1);
                
                let centerLat = 0, centerLng = 0;
                if(feature.geometry.coordinates[0]) {
                    let pts = feature.geometry.coordinates[0];
                    centerLng = pts[0][0];
                    centerLat = pts[0][1];
                }

                let enrichedProps = {
                    ...props,
                    id: id,
                    name: props.name || `Stadium #${id.toString().substring(0,4)}`,
                    type: typeObj.name,
                    color: typeObj.color,
                    icon: typeObj.icon,
                    capacity: capacity,
                    year: year,
                    rating: rating,
                    center: [centerLat, centerLng]
                };

                feature.properties = enrichedProps;
                enrichedGeoJSON.features.push(feature);
                stadiumData.push(enrichedProps);
            });
            
            // Sort by capacity desc
            stadiumData.sort((a,b) => b.capacity - a.capacity);
            updateHomeStats();
        }

        // ==========================================
        // 2. UI & THEME LOGIC
        // ==========================================
        
        function toggleTheme() {
            const body = document.documentElement;
            const currentTheme = body.getAttribute('data-theme');
            const icon = document.getElementById('theme-icon');
            
            if (currentTheme === 'dark') {
                body.removeAttribute('data-theme');
                icon.className = 'fa-solid fa-moon';
                localStorage.setItem('theme', 'light');
                if(mainMap) updateMapLayer('light');
            } else {
                body.setAttribute('data-theme', 'dark');
                icon.className = 'fa-solid fa-sun';
                localStorage.setItem('theme', 'dark');
                if(mainMap) updateMapLayer('dark');
            }
            // Update charts if they exist
            if(window.myCharts) updateChartsTheme();
        }

        function initTheme() {
            const savedTheme = localStorage.getItem('theme') || 'dark';
            if (savedTheme === 'dark') {
                document.documentElement.setAttribute('data-theme', 'dark');
                document.getElementById('theme-icon').className = 'fa-solid fa-sun';
            }
        }

        // SPA Navigation
        function navigateTo(pageId) {
            // Hide all pages
            document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
            // Deactivate links
            document.querySelectorAll('.nav-links a').forEach(a => a.classList.remove('active'));
            
            // Show target
            document.getElementById(`page-${pageId}`).classList.add('active');
            document.getElementById(`link-${pageId}`)?.classList.add('active');
            
            // Execute specific page logic
            if (pageId === 'map') {
                setTimeout(() => { 
                    if(!mainMap) initMap(); 
                    else mainMap.invalidateSize(); 
                }, 100);
            } else if (pageId === 'analytics') {
                setTimeout(initCharts, 200);
            } else if (pageId === 'detail') {
                setTimeout(() => { if(miniMap) miniMap.invalidateSize(); }, 100);
            }
            
            window.scrollTo(0,0);
        }

        function toggleAccordion(element) {
            const content = element.querySelector('.accordion-content');
            const icon = element.querySelector('.fa-solid');
            if (content.style.display === 'block') {
                content.style.display = 'none';
                icon.className = 'fa-solid fa-chevron-down';
            } else {
                content.style.display = 'block';
                icon.className = 'fa-solid fa-chevron-up';
            }
        }

        // ==========================================
        // 3. MAP LOGIC (LEAFLET)
        // ==========================================
        
        let mainMap, miniMap;
        let markersGroup;
        let radiusGroup;
        let baseLayers = {};
        let currentActiveLayer;

        function initMap() {
            if (mainMap) return;
            
            mainMap = L.map('map', { zoomControl: false }).setView([-37.8136, 144.9631], 11);
            L.control.zoom({ position: 'bottomright' }).addTo(mainMap);

            // Layers
            baseLayers = {
                light: L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
                    attribution: '&copy; OpenStreetMap &copy; CARTO'
                }),
                dark: L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
                    attribution: '&copy; OpenStreetMap &copy; CARTO'
                }),
                satellite: L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
                    attribution: 'Tiles &copy; Esri'
                })
            };

            const initialTheme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
            currentActiveLayer = baseLayers[initialTheme];
            currentActiveLayer.addTo(mainMap);

            // Custom Layer Control
            const layerControl = L.control({position: 'topright'});
            layerControl.onAdd = function (map) {
                let div = L.DomUtil.create('div', 'legend-control');
                div.innerHTML = `
                    <div style="font-weight:bold;margin-bottom:8px;">Map Style</div>
                    <select id="map-style-select" style="width:100%;padding:4px;border-radius:4px;background:var(--bg-color);color:var(--text-main);border:1px solid var(--card-border);">
                        <option value="auto">Auto (Theme)</option>
                        <option value="light">Street Map</option>
                        <option value="dark">Dark Map</option>
                        <option value="satellite">Satellite</option>
                    </select>
                    <div style="margin-top:10px;font-weight:bold;margin-bottom:8px;">Layers</div>
                    <label style="display:flex;align-items:center;cursor:pointer;">
                        <input type="checkbox" id="toggle-radius" checked style="margin-right:8px;"> Show Coverage Areas
                    </label>
                `;
                return div;
            };
            layerControl.addTo(mainMap);
            
            // Events for controls
            document.getElementById('map-style-select').addEventListener('change', function(e) {
                let style = e.target.value;
                if(style === 'auto') style = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
                updateMapLayer(style);
            });
            document.getElementById('toggle-radius').addEventListener('change', function(e) {
                if(e.target.checked) mainMap.addLayer(radiusGroup);
                else mainMap.removeLayer(radiusGroup);
            });

            // Groups
            markersGroup = L.markerClusterGroup({
                chunkedLoading: true,
                spiderfyOnMaxZoom: true,
                showCoverageOnHover: false,
                iconCreateFunction: function(cluster) {
                    return L.divIcon({ html: `<div style="background:var(--primary);color:white;width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:bold;box-shadow:0 0 10px rgba(0,0,0,0.5); border:3px solid white;">${cluster.getChildCount()}</div>`, className: 'custom-cluster-icon', iconSize: L.point(40, 40) });
                }
            });
            radiusGroup = L.layerGroup();

            renderMapData();
            
            mainMap.addLayer(markersGroup);
            mainMap.addLayer(radiusGroup);

            // Add Legend
            const legend = L.control({position: 'bottomleft'});
            legend.onAdd = function (map) {
                let div = L.DomUtil.create('div', 'legend-control');
                let html = `<div style="font-weight:bold;margin-bottom:8px;"><i class="fa-solid fa-list"></i> Legend</div>`;
                const types = [
                    { name: 'Football', color: '#ef4444' },
                    { name: 'Cricket', color: '#22c55e' },
                    { name: 'Multi-purpose', color: '#3b82f6' },
                    { name: 'Soccer', color: '#f97316' },
                    { name: 'Basketball', color: '#a855f7' }
                ];
                types.forEach(t => {
                    html += `<div class="legend-item"><div class="legend-color" style="background:${t.color}"></div>${t.name}</div>`;
                });
                html += `<hr style="margin:8px 0;border-color:var(--card-border);"><div style="font-size:0.8rem;color:var(--text-muted);">Circle indicates coverage radius based on capacity.</div>`;
                div.innerHTML = html;
                return div;
            };
            legend.addTo(mainMap);
        }

        function updateMapLayer(style) {
            mainMap.removeLayer(currentActiveLayer);
            currentActiveLayer = baseLayers[style];
            currentActiveLayer.addTo(mainMap);
        }

        function renderMapData(filterType = 'All', searchQuery = '') {
            markersGroup.clearLayers();
            radiusGroup.clearLayers();
            document.getElementById('stadium-list').innerHTML = '';
            let count = 0;

            stadiumData.forEach(stadium => {
                // Filtering
                if(filterType !== 'All' && stadium.type !== filterType) return;
                if(searchQuery && !stadium.name.toLowerCase().includes(searchQuery.toLowerCase())) return;
                
                count++;
                
                // Add to sidebar list
                addStadiumCard(stadium);

                // Add to map
                if(stadium.center[0] !== 0) {
                    // Custom Icon
                    const iconHtml = `<div style="background:${stadium.color};color:white;width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 5px rgba(0,0,0,0.3);border:2px solid white;"><i class="fa-solid ${stadium.icon}"></i></div>`;
                    const customIcon = L.divIcon({ html: iconHtml, className: '', iconSize: [30, 30], iconAnchor: [15, 15], popupAnchor: [0, -15] });

                    const marker = L.marker(stadium.center, { icon: customIcon });
                    
                    // Popup
                    const popupContent = `
                        <div class="popup-custom">
                            <div style="height:100px;background:linear-gradient(45deg,${stadium.color},#333);border-radius:8px;margin-bottom:10px;display:flex;align-items:center;justify-content:center;color:white;"><i class="fa-solid ${stadium.icon} fa-3x"></i></div>
                            <h3 class="popup-title">${stadium.name}</h3>
                            <div class="popup-info"><i class="fa-solid fa-users"></i> Cap: ${stadium.capacity.toLocaleString()}</div>
                            <div class="popup-info"><i class="fa-solid fa-star" style="color:gold;"></i> ${stadium.rating} | Built: ${stadium.year}</div>
                            <div class="popup-actions">
                                <a href="#" class="popup-btn" style="background:var(--primary);color:white;" onclick="openDetail(${stadium.id}); return false;">View Details</a>
                            </div>
                        </div>
                    `;
                    marker.bindPopup(popupContent);
                    
                    // Click event to zoom
                    marker.on('click', () => {
                        mainMap.setView(stadium.center, 15, { animate: true, duration: 0.5 });
                    });

                    markersGroup.addLayer(marker);

                    // Radius Circle
                    let radius = 500; // default < 20k
                    if(stadium.capacity > 50000) radius = 2000;
                    else if(stadium.capacity >= 20000) radius = 1000;

                    const circle = L.circle(stadium.center, {
                        color: stadium.color,
                        fillColor: stadium.color,
                        fillOpacity: 0.15,
                        weight: 2,
                        dashArray: '5, 5',
                        radius: radius
                    });
                    
                    // Tooltip for coverage
                    let areaKm = (Math.PI * Math.pow(radius/1000, 2)).toFixed(2);
                    circle.bindTooltip(`Coverage: ${areaKm} km²`, { sticky: true });
                    
                    radiusGroup.addLayer(circle);
                }
            });
            
            document.getElementById('result-count').innerText = count;
        }

        // ==========================================
        // 4. SIDEBAR LOGIC
        // ==========================================

        function addStadiumCard(stadium) {
            const list = document.getElementById('stadium-list');
            const card = document.createElement('div');
            card.className = 'stadium-card';
            card.onclick = () => {
                if(window.innerWidth < 768) {
                    window.scrollTo({top: document.querySelector('.map-container').offsetTop, behavior: 'smooth'});
                }
                mainMap.setView(stadium.center, 16, { animate: true });
                // Find marker and open popup
                markersGroup.eachLayer(function (layer) {
                    if (layer.getLatLng().lat === stadium.center[0] && layer.getLatLng().lng === stadium.center[1]) {
                        markersGroup.zoomToShowLayer(layer, function () { layer.openPopup(); });
                    }
                });
            };
            
            card.innerHTML = `
                <div class="stadium-card-header">
                    <div class="stadium-card-title">${stadium.name}</div>
                    <div class="stadium-type-badge" style="background:${stadium.color}20; color:${stadium.color}; border:1px solid ${stadium.color};">
                        <i class="fa-solid ${stadium.icon}"></i> ${stadium.type}
                    </div>
                </div>
                <div class="stadium-meta">
                    <span><i class="fa-solid fa-users"></i> ${stadium.capacity.toLocaleString()}</span>
                    <span><i class="fa-solid fa-calendar"></i> ${stadium.year}</span>
                </div>
            `;
            list.appendChild(card);
        }

        let currentFilter = 'All';
        function toggleFilter(element, type) {
            document.querySelectorAll('.filter-pill').forEach(p => p.classList.remove('active'));
            element.classList.add('active');
            currentFilter = type;
            renderMapData(currentFilter, document.getElementById('search-input').value);
        }

        function filterStadiums() {
            renderMapData(currentFilter, document.getElementById('search-input').value);
        }

        // ==========================================
        // 5. DETAIL PAGE LOGIC
        // ==========================================
        
        function openDetail(id) {
            const stadium = stadiumData.find(s => s.id === id);
            if(!stadium) return;
            currentDetailId = id;
            
            // Populate Data
            document.getElementById('detail-name').innerText = stadium.name;
            document.getElementById('detail-type-badge').innerHTML = `<i class="fa-solid ${stadium.icon}"></i> ${stadium.type}`;
            document.getElementById('detail-type-badge').style.background = stadium.color;
            document.getElementById('detail-rating-badge').innerHTML = `<i class="fa-solid fa-star" style="color:gold;"></i> ${stadium.rating}/5.0`;
            
            document.getElementById('detail-capacity').innerText = stadium.capacity.toLocaleString();
            document.getElementById('detail-year').innerText = stadium.year;
            document.getElementById('detail-osmid').innerText = stadium.osm_id || id;
            
            // Check Favorite
            const favs = JSON.parse(localStorage.getItem('favs') || '[]');
            const favIcon = document.getElementById('fav-icon');
            if(favs.includes(id)) { favIcon.style.color = '#ef4444'; favIcon.classList.remove('fa-regular'); favIcon.classList.add('fa-solid'); }
            else { favIcon.style.color = ''; favIcon.classList.add('fa-regular'); favIcon.classList.remove('fa-solid'); }

            navigateTo('detail');
            
            // Init MiniMap
            setTimeout(() => {
                if(!miniMap) {
                    miniMap = L.map('detail-minimap', { zoomControl: false, dragging: false, scrollWheelZoom: false }).setView(stadium.center, 15);
                    L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png').addTo(miniMap);
                } else {
                    miniMap.setView(stadium.center, 15);
                    // Clear old markers
                    miniMap.eachLayer((layer) => { if (layer instanceof L.Marker) layer.remove(); });
                }
                
                const iconHtml = `<div style="background:${stadium.color};color:white;width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 10px rgba(0,0,0,0.5);border:3px solid white;"><i class="fa-solid ${stadium.icon} fa-lg"></i></div>`;
                const customIcon = L.divIcon({ html: iconHtml, className: '', iconSize: [40, 40], iconAnchor: [20, 20] });
                L.marker(stadium.center, { icon: customIcon }).addTo(miniMap);
                
                initDetailChart(stadium);
            }, 300);
        }

        function toggleFavorite() {
            if(!currentDetailId) return;
            let favs = JSON.parse(localStorage.getItem('favs') || '[]');
            const idx = favs.indexOf(currentDetailId);
            const favIcon = document.getElementById('fav-icon');
            
            if(idx > -1) {
                favs.splice(idx, 1);
                favIcon.style.color = '';
                favIcon.classList.add('fa-regular'); favIcon.classList.remove('fa-solid');
            } else {
                favs.push(currentDetailId);
                favIcon.style.color = '#ef4444';
                favIcon.classList.remove('fa-regular'); favIcon.classList.add('fa-solid');
            }
            localStorage.setItem('favs', JSON.stringify(favs));
        }

        let detailChartInstance = null;
        function initDetailChart(stadium) {
            const ctx = document.getElementById('detail-util-chart').getContext('2d');
            if(detailChartInstance) detailChartInstance.destroy();
            
            Chart.defaults.color = document.documentElement.getAttribute('data-theme') === 'dark' ? '#cbd5e1' : '#64748b';
            
            detailChartInstance = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                    datasets: [{
                        label: 'Events Count',
                        data: Array.from({length:6}, () => Math.floor(Math.random() * 20)),
                        backgroundColor: stadium.color + '80',
                        borderColor: stadium.color,
                        borderWidth: 1,
                        borderRadius: 4
                    }]
                },
                options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }
            });
        }

        // ==========================================
        // 6. ANALYTICS LOGIC (CHART.JS)
        // ==========================================
        
        window.myCharts = [];
        
        function updateHomeStats() {
            document.getElementById('home-total-stadiums').innerText = stadiumData.length;
            const avgCap = Math.floor(stadiumData.reduce((acc, curr) => acc + curr.capacity, 0) / stadiumData.length);
            document.getElementById('home-avg-capacity').innerText = avgCap.toLocaleString();
            
            const types = {};
            stadiumData.forEach(s => types[s.type] = (types[s.type] || 0) + 1);
            const topType = Object.keys(types).reduce((a, b) => types[a] > types[b] ? a : b);
            document.getElementById('home-top-type').innerText = topType;
            
            // Animate counters
            animateValue('home-total-stadiums', 0, stadiumData.length, 1500);
        }

        function animateValue(id, start, end, duration) {
            let obj = document.getElementById(id);
            let startTimestamp = null;
            const step = (timestamp) => {
                if (!startTimestamp) startTimestamp = timestamp;
                const progress = Math.min((timestamp - startTimestamp) / duration, 1);
                obj.innerHTML = Math.floor(progress * (end - start) + start);
                if (progress < 1) {
                    window.requestAnimationFrame(step);
                } else {
                    if(id === 'home-total-stadiums') obj.innerHTML = end; // exact value
                }
            };
            window.requestAnimationFrame(step);
        }

        function initCharts() {
            if(window.myCharts.length > 0) return; // already initialized
            
            const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
            const textColor = isDark ? '#cbd5e1' : '#64748b';
            const gridColor = isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)';
            Chart.defaults.color = textColor;
            Chart.defaults.scale.grid.color = gridColor;

            // 1. Type Distribution (Doughnut)
            const typesCount = {};
            const typeColors = {};
            stadiumData.forEach(s => {
                typesCount[s.type] = (typesCount[s.type] || 0) + 1;
                typeColors[s.type] = s.color;
            });
            
            const ctxType = document.getElementById('typeChart').getContext('2d');
            window.myCharts.push(new Chart(ctxType, {
                type: 'doughnut',
                data: {
                    labels: Object.keys(typesCount),
                    datasets: [{
                        data: Object.values(typesCount),
                        backgroundColor: Object.keys(typesCount).map(k => typeColors[k]),
                        borderWidth: 0
                    }]
                },
                options: { responsive: true, maintainAspectRatio: false, cutout: '70%' }
            }));

            // 2. Top 10 Capacity (Bar)
            const top10 = [...stadiumData].sort((a,b) => b.capacity - a.capacity).slice(0, 10);
            const ctxCap = document.getElementById('capacityChart').getContext('2d');
            window.myCharts.push(new Chart(ctxCap, {
                type: 'bar',
                data: {
                    labels: top10.map(s => s.name.substring(0, 15) + '...'),
                    datasets: [{
                        label: 'Capacity',
                        data: top10.map(s => s.capacity),
                        backgroundColor: top10.map(s => s.color + 'aa'),
                        borderColor: top10.map(s => s.color),
                        borderWidth: 1,
                        borderRadius: 4
                    }]
                },
                options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y', plugins: { legend: { display: false } } }
            }));

            // 3. Scatter (Year vs Capacity)
            const ctxScatter = document.getElementById('scatterChart').getContext('2d');
            window.myCharts.push(new Chart(ctxScatter, {
                type: 'scatter',
                data: {
                    datasets: Object.keys(typesCount).map(type => ({
                        label: type,
                        data: stadiumData.filter(s => s.type === type).map(s => ({ x: s.year, y: s.capacity, r: 8 })),
                        backgroundColor: typeColors[type] + 'aa',
                        borderColor: typeColors[type]
                    }))
                },
                options: { 
                    responsive: true, maintainAspectRatio: false,
                    scales: { x: { title: { display: true, text: 'Year Built' }, ticks: { callback: v => v } },
                              y: { title: { display: true, text: 'Capacity' } } }
                }
            }));
            
            // Analytics Stats Summary
            const totalCap = stadiumData.reduce((acc, curr) => acc + curr.capacity, 0);
            document.getElementById('analytics-stats').innerHTML = `
                <div class="stat-card glass"><h3 class="mono">${(totalCap/1000000).toFixed(2)}M</h3><p>Total Seats</p></div>
                <div class="stat-card glass"><h3 class="mono">${top10[0].capacity.toLocaleString()}</h3><p>Largest Venue</p></div>
                <div class="stat-card glass"><h3 class="mono">${Math.min(...stadiumData.map(s=>s.year))}</h3><p>Oldest Venue</p></div>
            `;
        }
        
        function updateChartsTheme() {
            const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
            const textColor = isDark ? '#cbd5e1' : '#64748b';
            const gridColor = isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)';
            Chart.defaults.color = textColor;
            Chart.defaults.scale.grid.color = gridColor;
            window.myCharts.forEach(chart => {
                if(chart.options.scales) {
                    if(chart.options.scales.x) chart.options.scales.x.grid.color = gridColor;
                    if(chart.options.scales.y) chart.options.scales.y.grid.color = gridColor;
                }
                chart.update();
            });
            if(detailChartInstance) {
                if(detailChartInstance.options.scales) {
                    if(detailChartInstance.options.scales.x) detailChartInstance.options.scales.x.grid.color = gridColor;
                    if(detailChartInstance.options.scales.y) detailChartInstance.options.scales.y.grid.color = gridColor;
                }
                detailChartInstance.update();
            }
        }

        // ==========================================
        // 7. INITIALIZATION
        // ==========================================
        window.onload = function() {
            initTheme();
            enrichData();
        };

    </script>
</body>
</html>
"""
    
    try:
        with open('index.html', 'w', encoding='utf-8') as f:
            f.write(head_html + js_logic)
        print("index.html successfully created.")
    except Exception as e:
        print(f"Error writing index.html: {e}")

if __name__ == "__main__":
    build_app()
