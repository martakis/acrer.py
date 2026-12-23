"""
Interactive Spatial Maps for ACRER (Python equivalent of R mapview).
Ported from Wageningen_SQLite_2023.R lines 788-838 (Martakis, 2021).

Generates interactive Leaflet/OpenStreetMap HTML maps for:
1. Zip codes of Wageningen city (map_zip_codes)
2. Recreation areas around Wageningen (map_recreation_areas)

Automatically reflects any user additions or coordinate edits in:
- zip_code_coordinates
- Table_2_RecrID_type_coordinates_prices
"""

import html
import json
import webbrowser
from pathlib import Path
from typing import Dict, List, Optional, Union
import numpy as np
import pandas as pd


# Canonical Wageningen Zip Codes from Wageningen_SQLite_2023.R (lines 800-805)
DEFAULT_WAGENINGEN_ZIPS = [
    {"zip_code": "6701", "name": "Centrum", "lat": 51.968, "lon": 5.662, "db_lat": 51.9656, "db_lon": 5.664},
    {"zip_code": "6702", "name": "Nude/Wageningen-West", "lat": 51.965, "lon": 5.655, "db_lat": 51.9635, "db_lon": 5.6518},
    {"zip_code": "6703", "name": "Wageningen-West", "lat": 51.961, "lon": 5.648, "db_lat": 51.9681, "db_lon": 5.6801},
    {"zip_code": "6704", "name": "Wageningen-Hoog", "lat": 51.975, "lon": 5.670, "db_lat": 51.9835, "db_lon": 5.6927},
    {"zip_code": "6705", "name": "Noord", "lat": 51.978, "lon": 5.678, "db_lat": 51.9893, "db_lon": 5.6946},
    {"zip_code": "6706", "name": "Noord-West", "lat": 51.982, "lon": 5.665, "db_lat": 51.976, "db_lon": 5.6766},
    {"zip_code": "6707", "name": "Industrieterrein", "lat": 51.970, "lon": 5.690, "db_lat": 51.9718, "db_lon": 5.665},
    {"zip_code": "6708", "name": "Tarthorst", "lat": 51.965, "lon": 5.705, "db_lat": 51.9796, "db_lon": 5.658},
    {"zip_code": "6709", "name": "Rijnsteeg", "lat": 51.958, "lon": 5.675, "db_lat": 51.9673, "db_lon": 5.6464},
]

# Canonical 33 Recreation Areas from Wageningen_SQLite_2023.R (lines 809-835)
DEFAULT_RECREATION_AREAS = [
    {"RecrID": 1, "recreation_areas": "Het Depot", "recreation_names": "Beeldengalerij Het Depot", "lat": 51.96840, "lon": 5.67537},
    {"RecrID": 2, "recreation_areas": "Arboretum Belmonte", "recreation_names": "Arboretum Belmonte", "lat": 51.96638, "lon": 5.69066},
    {"RecrID": 3, "recreation_areas": "W Berg en Bergpad", "recreation_names": "Wageningen Berg en Bergpad", "lat": 51.97111, "lon": 5.70500},
    {"RecrID": 4, "recreation_areas": "de Dreijen", "recreation_names": "Arboretum de Dreijen", "lat": 51.96802, "lon": 5.67774},
    {"RecrID": 5, "recreation_areas": "Uitwaarden W", "recreation_names": "Uitwaarden Wageningen", "lat": 51.97037, "lon": 5.68824},
    {"RecrID": 6, "recreation_areas": "RenkumsBeekdal", "recreation_names": "Renkums Beekdal", "lat": 51.98697, "lon": 5.73007},
    {"RecrID": 7, "recreation_areas": "Grebbeberg", "recreation_names": "Utrechtse Heuvelrug Grebbeberg", "lat": 51.95361, "lon": 5.59500},
    {"RecrID": 8, "recreation_areas": "De Blauwe Kamer", "recreation_names": "De Blauwe Kamer", "lat": 51.94353, "lon": 5.61580},
    {"RecrID": 9, "recreation_areas": "Ouwehands Dierenpark", "recreation_names": "Ouwehands Dierenpark Rhenen", "lat": 51.95702, "lon": 5.59022},
    {"RecrID": 10, "recreation_areas": "Kasteel Doorwerth", "recreation_names": "Kasteel Doorwerth", "lat": 51.96675, "lon": 5.78866},
    {"RecrID": 11, "recreation_areas": "Edese bos", "recreation_names": "Edese bos", "lat": 52.05237, "lon": 5.68828},
    {"RecrID": 12, "recreation_areas": "Airborne hartenstein", "recreation_names": "Airborne museum hartenstein", "lat": 51.98771, "lon": 5.83272},
    {"RecrID": 13, "recreation_areas": "Westerrode", "recreation_names": "Peppelenburg Westerrode", "lat": 52.07328, "lon": 5.70541},
    {"RecrID": 14, "recreation_areas": "Landgoed Kernhem", "recreation_names": "Landgoed Kernhem", "lat": 52.05281, "lon": 5.65733},
    {"RecrID": 15, "recreation_areas": "Wekeromse Zand", "recreation_names": "Wekeromse Zand", "lat": 52.10083, "lon": 5.68528},
    {"RecrID": 16, "recreation_areas": "Kasteel Soelen", "recreation_names": "Kasteel Soelen", "lat": 51.91018, "lon": 5.40130},
    {"RecrID": 17, "recreation_areas": "Roekel", "recreation_names": "Roekel", "lat": 52.09492, "lon": 5.73046},
    {"RecrID": 18, "recreation_areas": "Amerongse Bos", "recreation_names": "Hoog en Laag Amerongse Bos", "lat": 52.01544, "lon": 5.47349},
    {"RecrID": 19, "recreation_areas": "Noord Ginkel", "recreation_names": "Noord Ginkel", "lat": 52.04512, "lon": 5.75416},
    {"RecrID": 20, "recreation_areas": "Amer Bovenpolder", "recreation_names": "Amerongse Bovenpolder", "lat": 51.99069, "lon": 5.47102},
    {"RecrID": 21, "recreation_areas": "Lunters Buurtbosch", "recreation_names": "Lunters Buurtbosch", "lat": 52.09086, "lon": 5.64035},
    {"RecrID": 22, "recreation_areas": "Warnsborn", "recreation_names": "Warnsborn", "lat": 52.01039, "lon": 5.86551},
    {"RecrID": 23, "recreation_areas": "Park zypendaal", "recreation_names": "Park zypendaal", "lat": 51.99838, "lon": 5.89520},
    {"RecrID": 24, "recreation_areas": "Zuid Ginkel", "recreation_names": "Zuid Ginkel", "lat": 52.03775, "lon": 5.73572},
    {"RecrID": 25, "recreation_areas": "De hoge veluwe", "recreation_names": "Het nationale park de hoge veluwe", "lat": 52.07867, "lon": 5.83246},
    {"RecrID": 26, "recreation_areas": "Burgers zoo", "recreation_names": "Burgers zoo", "lat": 52.01025, "lon": 5.90145},
    {"RecrID": 27, "recreation_areas": "Park sonsbeek", "recreation_names": "Park sonsbeek", "lat": 51.98774, "lon": 5.90211},
    {"RecrID": 28, "recreation_areas": "Openluchtmuseum", "recreation_names": "Het nederlands openluchtmuseum", "lat": 52.00995, "lon": 5.90664},
    {"RecrID": 29, "recreation_areas": "Park angerenstein", "recreation_names": "Park angerenstein", "lat": 51.99323, "lon": 5.94018},
    {"RecrID": 30, "recreation_areas": "Kasteel rosendael", "recreation_names": "Park en kasteel rosendael", "lat": 52.00964, "lon": 5.96365},
    {"RecrID": 31, "recreation_areas": "Utrechtse Heuvelrug", "recreation_names": "Nationaal Park Utrechtse Heuvelrug", "lat": 52.04447, "lon": 5.36569},
    {"RecrID": 32, "recreation_areas": "Groesbeekse bos", "recreation_names": "Groesbeekse bos", "lat": 51.78360, "lon": 5.90290},
    {"RecrID": 33, "recreation_areas": "Posbank", "recreation_names": "Veluwetransferium posbank", "lat": 52.01579, "lon": 6.02491},
]


def _viridis_palette(n: int) -> List[str]:
    """
    Generate n hex colors from the Viridis color map (matching R's viridis::viridis(n)
    and mapviewPalette("mapviewTopoColors")).
    """
    stops = [
        (0.00, (68, 1, 84)),
        (0.13, (71, 44, 122)),
        (0.25, (59, 81, 139)),
        (0.38, (44, 113, 142)),
        (0.50, (33, 144, 141)),
        (0.63, (39, 173, 129)),
        (0.75, (92, 200, 99)),
        (0.88, (170, 220, 50)),
        (1.00, (253, 231, 37)),
    ]
    if n <= 0:
        return []
    if n == 1:
        return ["#21908d"]

    colors = []
    for i in range(n):
        t = i / (n - 1)
        for j in range(len(stops) - 1):
            t0, c0 = stops[j]
            t1, c1 = stops[j + 1]
            if t0 <= t <= t1:
                frac = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
                r = int(round(c0[0] + frac * (c1[0] - c0[0])))
                g = int(round(c0[1] + frac * (c1[1] - c0[1])))
                b = int(round(c0[2] + frac * (c1[2] - c0[2])))
                colors.append(f"#{r:02x}{g:02x}{b:02x}")
                break
    return colors


def build_zip_map_dataframe(zip_table: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """
    Construct the spatial DataFrame for the Zip Codes map.
    Combines canonical neighborhood names and coordinates from Wageningen_SQLite_2023.R
    with any user-modified or newly added rows in `zip_code_coordinates`.
    """
    default_by_zip = {d["zip_code"]: d for d in DEFAULT_WAGENINGEN_ZIPS}

    if zip_table is None or len(zip_table) == 0:
        return pd.DataFrame([
            {"zip_code": d["zip_code"], "name": d["name"], "lat": d["lat"], "lon": d["lon"]}
            for d in DEFAULT_WAGENINGEN_ZIPS
        ])

    df = zip_table.copy()
    # Identify column names (supports both zip_code_coordinates schema and mapview schema)
    zip_col = "zip_code" if "zip_code" in df.columns else df.columns[0]
    lat_col = "lat" if "lat" in df.columns else ("Latitude" if "Latitude" in df.columns else df.columns[1])
    lon_col = "lon" if "lon" in df.columns else ("Longitude" if "Longitude" in df.columns else df.columns[2])
    name_col = "name" if "name" in df.columns else None

    records = []
    for _, row in df.iterrows():
        z_str = str(row[zip_col]).strip()
        raw_lat = float(row[lat_col])
        raw_lon = float(row[lon_col])

        if z_str in default_by_zip:
            d = default_by_zip[z_str]
            # If the user modified the coordinates in zip_code_coordinates away from the default DB value,
            # use the user's new coordinates; otherwise use R's canonical mapview coordinates
            lat_modified = abs(raw_lat - d["db_lat"]) > 1e-4 and abs(raw_lat - d["lat"]) > 1e-4
            lon_modified = abs(raw_lon - d["db_lon"]) > 1e-4 and abs(raw_lon - d["lon"]) > 1e-4
            use_lat = raw_lat if lat_modified else d["lat"]
            use_lon = raw_lon if lon_modified else d["lon"]
            use_name = str(row[name_col]) if (name_col and pd.notna(row[name_col])) else d["name"]
        else:
            use_lat = raw_lat
            use_lon = raw_lon
            use_name = str(row[name_col]) if (name_col and pd.notna(row[name_col])) else f"Zip {z_str}"

        records.append({
            "zip_code": z_str,
            "name": use_name,
            "lat": use_lat,
            "lon": use_lon,
        })

    return pd.DataFrame(records)


def build_recreation_map_dataframe(recr_table: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """
    Construct the spatial DataFrame for the Recreation Areas map.
    Combines canonical full names and coordinates from Wageningen_SQLite_2023.R
    with any user-modified or newly added rows in `Table_2_RecrID_type_coordinates_prices`.
    """
    default_by_id = {d["RecrID"]: d for d in DEFAULT_RECREATION_AREAS}
    default_by_short = {d["recreation_areas"]: d for d in DEFAULT_RECREATION_AREAS}

    if recr_table is None or len(recr_table) == 0:
        return pd.DataFrame(DEFAULT_RECREATION_AREAS)

    df = recr_table.copy()
    has_recr_id = "RecrID" in df.columns
    short_col = "recreation_areas" if "recreation_areas" in df.columns else df.columns[0]
    lat_col = "lat" if "lat" in df.columns else (
        "Latitude_in_degrees" if "Latitude_in_degrees" in df.columns else "Latitude"
    )
    lon_col = "lon" if "lon" in df.columns else (
        "Longitude_in_degrees" if "Longitude_in_degrees" in df.columns else "Longitude"
    )
    full_col = "recreation_names" if "recreation_names" in df.columns else None

    records = []
    for idx, row in df.iterrows():
        recr_id = int(row["RecrID"]) if has_recr_id and pd.notna(row["RecrID"]) else (idx + 1)
        short_name = str(row[short_col]).strip()
        lat_val = float(row[lat_col])
        lon_val = float(row[lon_col])

        if full_col and pd.notna(row[full_col]):
            full_name = str(row[full_col]).strip()
        elif short_name in default_by_short:
            full_name = default_by_short[short_name]["recreation_names"]
        elif recr_id in default_by_id:
            full_name = default_by_id[recr_id]["recreation_names"]
        else:
            full_name = short_name

        rec = {
            "RecrID": recr_id,
            "recreation_areas": short_name,
            "recreation_names": full_name,
            "lat": lat_val,
            "lon": lon_val,
        }
        # Preserve optional metadata columns from Table_2_RecrID_type_coordinates_prices for popups
        for extra_col in (
            "type_of_recreation_areas",
            "type_of_recreation_areas_definition",
            "price_of_sights_or_park_per_adult",
            "price_of_sights_or_park_per_child",
            "price_of_sights_or_park_per_dog",
            "price_of_parking",
        ):
            if extra_col in df.columns and pd.notna(row[extra_col]):
                rec[extra_col] = row[extra_col]

        records.append(rec)

    return pd.DataFrame(records)


def _render_mapview_html(
    df: pd.DataFrame,
    zcol: str,
    label_col: str,
    layer_name: str,
    title: str,
    subtitle: str,
) -> str:
    """
    Render a self-contained interactive Leaflet HTML map matching R's `mapview::mapview`.
    """
    n_items = len(df)
    colors = _viridis_palette(n_items)

    features = []
    for i, (_, row) in enumerate(df.iterrows()):
        color = colors[i % len(colors)] if colors else "#21908d"
        props = {}
        for col in df.columns:
            val = row[col]
            if isinstance(val, (np.integer, int)):
                props[col] = int(val)
            elif isinstance(val, (np.floating, float)):
                props[col] = round(float(val), 5)
            else:
                props[col] = str(val)

        features.append({
            "id": i + 1,
            "lat": float(row["lat"]),
            "lon": float(row["lon"]),
            "zval": str(row[zcol]),
            "label": str(row[label_col]),
            "color": color,
            "props": props,
        })

    features_json = json.dumps(features, ensure_ascii=False)
    escaped_title = html.escape(title)
    escaped_subtitle = html.escape(subtitle)
    escaped_layer_name = html.escape(layer_name)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{escaped_title} — ACRER mapview</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
      integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
        integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<style>
  html, body {{
    margin: 0;
    padding: 0;
    height: 100%;
    width: 100%;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: #f8f9fa;
  }}
  #header-bar {{
    height: 46px;
    background: #1f2937;
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 16px;
    box-sizing: border-box;
    border-bottom: 1px solid #374151;
  }}
  #header-bar .title-group {{
    display: flex;
    align-items: baseline;
    gap: 12px;
  }}
  #header-bar h1 {{
    font-size: 15px;
    font-weight: 600;
    margin: 0;
  }}
  #header-bar .subtitle {{
    font-size: 12px;
    color: #9ca3af;
  }}
  #coord-box {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 12px;
    background: #374151;
    color: #e5e7eb;
    padding: 4px 10px;
    border-radius: 4px;
  }}
  #map {{
    height: calc(100% - 46px);
    width: 100%;
  }}
  .mapview-legend {{
    background: rgba(255, 255, 255, 0.96);
    padding: 10px 12px;
    border-radius: 6px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
    max-height: 72vh;
    overflow-y: auto;
    font-size: 12px;
    line-height: 1.4;
    color: #111827;
    min-width: 170px;
  }}
  .mapview-legend h4 {{
    margin: 0 0 8px 0;
    font-size: 12.5px;
    font-weight: 700;
    border-bottom: 1px solid #e5e7eb;
    padding-bottom: 5px;
  }}
  .legend-item {{
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 3px 4px;
    border-radius: 4px;
    cursor: pointer;
    transition: background 0.15s;
  }}
  .legend-item:hover {{
    background: #f3f4f6;
  }}
  .legend-swatch {{
    width: 13px;
    height: 13px;
    border-radius: 50%;
    border: 1.5px solid #ffffff;
    box-shadow: 0 0 2px rgba(0, 0, 0, 0.45);
    flex-shrink: 0;
  }}
  .mapview-popup table {{
    border-collapse: collapse;
    font-size: 12px;
    min-width: 210px;
  }}
  .mapview-popup th {{
    text-align: left;
    padding: 4px 8px;
    background: #f3f4f6;
    color: #374151;
    font-weight: 600;
    border-bottom: 1px solid #e5e7eb;
  }}
  .mapview-popup td {{
    padding: 4px 8px;
    border-bottom: 1px solid #f3f4f6;
    color: #111827;
  }}
  .home-btn {{
    background: #ffffff;
    width: 30px;
    height: 30px;
    line-height: 30px;
    text-align: center;
    font-size: 15px;
    font-weight: bold;
    cursor: pointer;
    display: block;
    color: #1f2937;
    text-decoration: none;
  }}
  .home-btn:hover {{
    background: #f3f4f6;
  }}
</style>
</head>
<body>
<div id="header-bar">
  <div class="title-group">
    <h1>{escaped_title}</h1>
    <span class="subtitle">{escaped_subtitle} ({n_items} features)</span>
  </div>
  <div id="coord-box">Move cursor over map</div>
</div>
<div id="map"></div>
<script>
  const features = {features_json};
  const layerName = {json.dumps(layer_name)};

  // Base layers matching R mapview
  const osm = L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }});
  const positron = L.tileLayer('https://{{s}}.basemaps.cartocdn.com/light_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors &copy; CARTO'
  }});
  const darkMatter = L.tileLayer('https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors &copy; CARTO'
  }});
  const esriImagery = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
    maxZoom: 19,
    attribution: 'Tiles &copy; Esri'
  }});

  const map = L.map('map', {{
    layers: [osm],
    zoomControl: true
  }});

  const featureGroup = L.featureGroup().addTo(map);
  const markersById = {{}};

  features.forEach(f => {{
    let rowsHtml = `<tr><th>Feature ID</th><td>${{f.id}}</td></tr>`;
    for (const [k, v] of Object.entries(f.props)) {{
      rowsHtml += `<tr><th>${{k}}</th><td>${{v}}</td></tr>`;
    }}
    const popupHtml = `<div class="mapview-popup"><table>${{rowsHtml}}</table></div>`;

    const marker = L.circleMarker([f.lat, f.lon], {{
      radius: 8,
      fillColor: f.color,
      color: '#ffffff',
      weight: 1.8,
      opacity: 1.0,
      fillOpacity: 0.88
    }});

    marker.bindTooltip(`<b>${{f.label}}</b> (${{f.zval}})`, {{
      direction: 'top',
      offset: [0, -6],
      opacity: 0.95
    }});
    marker.bindPopup(popupHtml, {{ maxWidth: 340 }});

    marker.on('mouseover', function() {{
      this.setStyle({{ radius: 11, weight: 2.5, color: '#111827' }});
    }});
    marker.on('mouseout', function() {{
      this.setStyle({{ radius: 8, weight: 1.8, color: '#ffffff' }});
    }});

    marker.addTo(featureGroup);
    markersById[f.id] = marker;
  }});

  const fullBounds = featureGroup.getBounds().pad(0.15);
  map.fitBounds(fullBounds);

  // Layer switcher
  const baseMaps = {{
    "OpenStreetMap": osm,
    "CartoDB.Positron": positron,
    "CartoDB.DarkMatter": darkMatter,
    "Esri.WorldImagery": esriImagery
  }};
  const overlayMaps = {{}};
  overlayMaps[layerName] = featureGroup;
  L.control.layers(baseMaps, overlayMaps, {{ collapsed: false, position: 'topleft' }}).addTo(map);

  // Zoom-to-layer button (mapview home button)
  const HomeControl = L.Control.extend({{
    options: {{ position: 'topleft' }},
    onAdd: function() {{
      const container = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
      const btn = L.DomUtil.create('a', 'home-btn', container);
      btn.title = 'Zoom to full layer extent';
      btn.innerHTML = '&#8962;';
      L.DomEvent.on(btn, 'click', function(e) {{
        L.DomEvent.stopPropagation(e);
        map.fitBounds(fullBounds);
      }});
      return container;
    }}
  }});
  map.addControl(new HomeControl());

  // Scale bar
  L.control.scale({{ imperial: false, metric: true, position: 'bottomleft' }}).addTo(map);

  // Mouse coordinates display
  const coordBox = document.getElementById('coord-box');
  map.on('mousemove', function(e) {{
    coordBox.textContent = `lon: ${{e.latlng.lng.toFixed(5)}} | lat: ${{e.latlng.lat.toFixed(5)}} | zoom: ${{map.getZoom()}}`;
  }});

  // Interactive Legend matching R mapview
  const legend = L.control({{ position: 'bottomright' }});
  legend.onAdd = function() {{
    const div = L.DomUtil.create('div', 'mapview-legend');
    L.DomEvent.disableClickPropagation(div);
    L.DomEvent.disableScrollPropagation(div);
    let htmlStr = `<h4>${{layerName}}</h4>`;
    features.forEach(f => {{
      htmlStr += `
        <div class="legend-item" data-id="${{f.id}}" title="${{f.label}}">
          <span class="legend-swatch" style="background:${{f.color}}"></span>
          <span><b>${{f.zval}}</b> — ${{f.label}}</span>
        </div>`;
    }});
    div.innerHTML = htmlStr;
    div.querySelectorAll('.legend-item').forEach(el => {{
      el.addEventListener('click', () => {{
        const id = parseInt(el.getAttribute('data-id'), 10);
        const m = markersById[id];
        if (m) {{
          map.setView(m.getLatLng(), Math.max(map.getZoom(), 14), {{ animate: true }});
          m.openPopup();
        }}
      }});
    }});
    return div;
  }};
  legend.addTo(map);
</script>
</body>
</html>
"""


def map_zip_codes(
    zip_data: Optional[pd.DataFrame] = None,
    output_path: Optional[Union[str, Path]] = None,
    open_browser: bool = False,
) -> Path:
    """
    Generate the interactive Leaflet/OpenStreetMap HTML map for Wageningen Zip Codes.
    Replicates `mapview(wag_sf, zcol = "zip_code", label = "name", layer.name = "zip_code name")`
    from Wageningen_SQLite_2023.R (lines 798-808).

    Parameters
    ----------
    zip_data : pd.DataFrame, optional
        Optional `zip_code_coordinates` DataFrame (or custom DataFrame with zip_code, lat/Latitude, lon/Longitude).
        If None, uses the canonical Wageningen zip codes.
    output_path : str or Path, optional
        Output HTML file path. Defaults to `output/HTML/zip_codes_map.html`.
    open_browser : bool, default False
        If True, opens the generated map in the default web browser.

    Returns
    -------
    Path
        Path to the generated HTML map file.
    """
    df = build_zip_map_dataframe(zip_data)
    out_path = Path(output_path) if output_path else Path.cwd() / "output" / "HTML" / "zip_codes_map.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    html_content = _render_mapview_html(
        df=df,
        zcol="zip_code",
        label_col="name",
        layer_name="zip_code name",
        title="Zip Codes of Wageningen City",
        subtitle="Interactive mapview — colored by zip_code, labeled by neighborhood name",
    )
    out_path.write_text(html_content, encoding="utf-8")

    if open_browser:
        webbrowser.open(out_path.resolve().as_uri())

    return out_path


def map_recreation_areas(
    recreation_data: Optional[pd.DataFrame] = None,
    output_path: Optional[Union[str, Path]] = None,
    open_browser: bool = False,
) -> Path:
    """
    Generate the interactive Leaflet/OpenStreetMap HTML map for Recreation Areas.
    Replicates `mapview(recr_sf, zcol = "recreation_areas", label = "recreation_names",
    layer.name = "recreation_data recreation_names")` from Wageningen_SQLite_2023.R (lines 809-838).

    Parameters
    ----------
    recreation_data : pd.DataFrame, optional
        Optional `Table_2_RecrID_type_coordinates_prices` DataFrame (or custom DataFrame).
        If None, uses the canonical 33 recreation areas.
    output_path : str or Path, optional
        Output HTML file path. Defaults to `output/HTML/recreation_areas_map.html`.
    open_browser : bool, default False
        If True, opens the generated map in the default web browser.

    Returns
    -------
    Path
        Path to the generated HTML map file.
    """
    df = build_recreation_map_dataframe(recreation_data)
    out_path = Path(output_path) if output_path else Path.cwd() / "output" / "HTML" / "recreation_areas_map.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    html_content = _render_mapview_html(
        df=df,
        zcol="recreation_areas",
        label_col="recreation_names",
        layer_name="recreation_data recreation_names",
        title="Recreation Areas of Wageningen Region",
        subtitle="Interactive mapview — colored by recreation_areas, labeled by recreation_names",
    )
    out_path.write_text(html_content, encoding="utf-8")

    if open_browser:
        webbrowser.open(out_path.resolve().as_uri())

    return out_path


def generate_maps(
    basic_tables: Optional[Dict[str, pd.DataFrame]] = None,
    output_dir: Optional[Union[str, Path]] = None,
    map_choice: Optional[Union[int, str]] = None,
    open_browser: bool = False,
) -> Dict[str, Path]:
    """
    Generate one or both interactive `mapview` HTML maps (Zip Codes and Recreation Areas).

    Parameters
    ----------
    basic_tables : dict of str -> pd.DataFrame, optional
        Dictionary of the 14 basic tables (uses `zip_code_coordinates` and
        `Table_2_RecrID_type_coordinates_prices` if present).
    output_dir : str or Path, optional
        Directory where HTML maps will be saved. Defaults to `output/HTML`.
    map_choice : int or str, optional
        - 1 or "zip": Generate Zip Codes map (`zip_codes_map.html`)
        - 2 or "recreation": Generate Recreation Areas map (`recreation_areas_map.html`)
        - None or "both": Generate both maps (default)
    open_browser : bool, default False
        If True, opens the generated map(s) in the user's web browser.

    Returns
    -------
    dict of str -> Path
        Dictionary with keys `'zip_codes_map'` and/or `'recreation_areas_map'`.
    """
    base_dir = Path(output_dir) if output_dir else Path.cwd() / "output" / "HTML"
    base_dir.mkdir(parents=True, exist_ok=True)

    zip_df = basic_tables.get("zip_code_coordinates") if basic_tables else None
    recr_df = basic_tables.get("Table_2_RecrID_type_coordinates_prices") if basic_tables else None

    choice_str = str(map_choice).strip().lower() if map_choice is not None else "both"
    result: Dict[str, Path] = {}

    if choice_str in ("1", "zip", "zip_codes", "both", "all"):
        result["zip_codes_map"] = map_zip_codes(
            zip_data=zip_df,
            output_path=base_dir / "zip_codes_map.html",
            open_browser=open_browser,
        )

    if choice_str in ("2", "recreation", "recreation_areas", "both", "all"):
        result["recreation_areas_map"] = map_recreation_areas(
            recreation_data=recr_df,
            output_path=base_dir / "recreation_areas_map.html",
            open_browser=open_browser,
        )

    return result

