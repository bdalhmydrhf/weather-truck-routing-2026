export default function RouteComparison({ result, selectedIdx, onSelect }) {
  return (
    <div className="route-comparison">
      <h3>📊 Route Comparison</h3>
      {result.routes.map((r, i) => (
        <div
          key={i}
          className={`route-card ${i === selectedIdx ? 'selected' : ''} ${i === result.recommended_index ? 'recommended' : ''}`}
          onClick={() => onSelect(i)}
        >
          <div className="route-card-header">
            <span>Route {i + 1}</span>
            {i === result.recommended_index && <span className="badge">⭐ Recommended</span>}
          </div>
          <div className="route-stats">
            <div>📏 {r.distance_miles} mi</div>
            <div>⏱️ {r.duration_hours} h</div>
          </div>
          <div className="route-risk">
            <div>🔴 Severe: {r.severe_miles} mi</div>
            <div>🟠 High: {r.high_miles} mi</div>
            <div>⚪ Avg Risk: {r.avg_risk_score}</div>
          </div>
        </div>
      ))}
    </div>
  );
}