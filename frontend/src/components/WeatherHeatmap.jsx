import { useState } from 'react';
import { MapContainer, TileLayer, CircleMarker, Tooltip } from 'react-leaflet';

const RISK_COLORS = {
  Low: '#22c55e', Moderate: '#eab308', High: '#f97316',
  Severe: '#ef4444', 'No Travel': '#7c2d12', 'No data': '#94a3b8',
};

function getCoords(geometry) {
  if (!geometry) return null;
  if (Array.isArray(geometry)) {
    if (geometry.length > 0 && Array.isArray(geometry[0])) {
      return geometry.map(([lon, lat]) => [lat, lon]);
    }
    return null;
  }
  if (geometry.type === 'LineString' && Array.isArray(geometry.coordinates)) {
    return geometry.coordinates.map(([lon, lat]) => [lat, lon]);
  }
  if (Array.isArray(geometry.coordinates)) {
    return geometry.coordinates.map(([lon, lat]) => [lat, lon]);
  }
  return null;
}

export default function WeatherHeatmap({ routes, selectedIdx, departure }) {
  const [hourOffset, setHourOffset] = useState(0);
  const [showHeatmap, setShowHeatmap] = useState(false);

  if (!routes || routes.length === 0) return null;
  const route = routes[selectedIdx];
  if (!route.checkpoints || route.checkpoints.length === 0) return null;

  const coords = getCoords(route.geometry);
  if (!coords || coords.length === 0) {
    return <div className="error-box">⚠️ No geometry data available for the heatmap</div>;
  }

  const departureMs = new Date(departure).getTime();
  const targetMs = departureMs + hourOffset * 3600 * 1000;
  const windowMs = 30 * 60 * 1000;
  const visible = route.checkpoints.filter((cp) => Math.abs(new Date(cp.eta).getTime() - targetMs) <= windowMs);

  const center = coords[Math.floor(coords.length / 2)];

  return (
    <div className="heatmap-container">
      <div className="heatmap-header">
        <h3>🌡️ Weather Heatmap (0–48h)</h3>
        <label className="toggle">
          <input type="checkbox" checked={showHeatmap} onChange={e => setShowHeatmap(e.target.checked)} />
          Show heatmap layer
        </label>
      </div>
      {showHeatmap && (
        <>
          <div className="slider-container">
            <input type="range" min="0" max="48" value={hourOffset} onChange={e => setHourOffset(parseInt(e.target.value))} />
            <div className="slider-label">
              <span>+{hourOffset} hours from departure</span>
              <span>{new Date(targetMs).toLocaleString('en-US', { hour12: false })}</span>
            </div>
          </div>
          
          <MapContainer 
            key={`heatmap-${selectedIdx}-${hourOffset}`}
            center={center} 
            zoom={6} 
            style={{ height: 350, width: '100%', borderRadius: 8 }}
          >
            <TileLayer attribution='&copy; OpenStreetMap' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
            {route.checkpoints.map((cp, i) => (
              <CircleMarker key={i} center={[cp.lat, cp.lon]}
                radius={visible.some(v => v === cp) ? 12 : 6}
                pathOptions={{
                  fillColor: RISK_COLORS[cp.risk_level] || '#94a3b8',
                  color: 'transparent',
                  fillOpacity: visible.some(v => v === cp) ? 0.8 : 0.25,
                }}>
                <Tooltip>{cp.risk_level} @ {new Date(cp.eta).toLocaleString('en-US', { hour12: false })}</Tooltip>
              </CircleMarker>
            ))}
          </MapContainer>
          <div className="heatmap-info">
            Larger circles = expected weather at +{hourOffset} hours (count: {visible.length})
          </div>
        </>
      )}
    </div>
  );
}