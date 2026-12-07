import { MapContainer, TileLayer, Polyline, Marker, Popup, CircleMarker } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';

// Fix default marker icons
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
});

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

export default function RouteMap({ routes, selectedIdx, recommendedIdx }) {
  if (!routes || routes.length === 0) return null;

  const route = routes[selectedIdx];
  const coords = getCoords(route.geometry);
  
  if (!coords || coords.length === 0) {
    return <div className="error-box">⚠️ No valid geometry data available</div>;
  }
  
  const center = coords[Math.floor(coords.length / 2)];

  return (
    <div className="route-map-container">
      <h3>
        🗺️ Route {selectedIdx + 1}
        {selectedIdx === recommendedIdx && ' ⭐ Recommended'}
        <span style={{ marginLeft: 12, fontSize: 13, color: '#64748b' }}>
          {route.distance_miles} mi • {route.duration_hours}h
        </span>
      </h3>

      <MapContainer 
        key={`map-${selectedIdx}-${route.distance_miles}`}
        center={center} 
        zoom={6} 
        style={{ height: 400, width: '100%', borderRadius: 8 }}
      >
        <TileLayer attribution='&copy; OpenStreetMap' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
        {routes.map((r, i) => {
          if (i === selectedIdx) return null;
          const c = getCoords(r.geometry);
          if (!c) return null;
          return <Polyline key={i} positions={c} color="#94a3b8" weight={2} opacity={0.5} />;
        })}
        <Polyline positions={coords} color="#2563eb" weight={5} />
        {route.checkpoints.map((cp, i) => (
          <CircleMarker key={i} center={[cp.lat, cp.lon]} radius={6}
            pathOptions={{ fillColor: RISK_COLORS[cp.risk_level] || '#94a3b8', color: '#fff', weight: 2, fillOpacity: 1 }}>
            <Popup>
              <div style={{ fontSize: 12 }}>
                <strong>Checkpoint #{i}</strong><br />
                Distance: {cp.distance_miles} mi<br />
                ETA: {new Date(cp.eta).toLocaleString('en-US', { hour12: false })}<br />
                Risk: <b style={{ color: RISK_COLORS[cp.risk_level] }}>{cp.risk_level}</b><br />
                {cp.wind_mph !== null && (
                  <>
                    Wind: {cp.wind_mph} mph<br />
                    Rain: {cp.rain_in_hr} in/hr<br />
                    Snow: {cp.snow_in_hr} in/hr<br />
                  </>
                )}
                {cp.reason && (
                  <>
                    Reason: {cp.reason}
                  </>
                )}
              </div>
            </Popup>
          </CircleMarker>
        ))}
        <Marker position={coords[0]}><Popup>🟢 Start</Popup></Marker>
        <Marker position={coords[coords.length - 1]}><Popup>🔴 Destination</Popup></Marker>
      </MapContainer>

      <div className="legend">
        {Object.entries(RISK_COLORS).filter(([k]) => k !== 'No data').map(([k, c]) => (
          <span key={k} className="legend-item">
            <span className="legend-dot" style={{ background: c }}></span> {k}
          </span>
        ))}
      </div>
    </div>
  );
}