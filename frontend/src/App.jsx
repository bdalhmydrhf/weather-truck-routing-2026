import { useState } from 'react';
import InputForm from './components/InputForm';
import RouteMap from './components/RouteMap';
import RouteComparison from './components/RouteComparison';
import WeatherHeatmap from './components/WeatherHeatmap';
import { planTrip } from './api';
import './App.css';

export default function App() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [selectedRouteIdx, setSelectedRouteIdx] = useState(0);

  const handleSubmit = async (formData) => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const data = await planTrip(formData);
      if (data.error) {
        setError(data.error);
      } else {
        setResult(data);
        setSelectedRouteIdx(data.recommended_index || 0);
      }
    } catch (e) {
      const msg = e.response?.data?.detail || e.message || 'An error occurred';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🚚 Weather-Aware Truck Routing</h1>
        <p>Find the safest route based on weather, load, and time</p>
      </header>

      <div className="app-body">
        <aside className="sidebar">
          <InputForm onSubmit={handleSubmit} loading={loading} />
          {error && <div className="error-box">⚠️ {error}</div>}
          {result && (
            <RouteComparison
              result={result}
              selectedIdx={selectedRouteIdx}
              onSelect={setSelectedRouteIdx}
            />
          )}
        </aside>

        <main className="main-content">
          {result ? (
            <>
              <RouteMap
                routes={result.routes}
                selectedIdx={selectedRouteIdx}
                recommendedIdx={result.recommended_index}
              />
              <WeatherHeatmap
                routes={result.routes}
                selectedIdx={selectedRouteIdx}
                departure={result.departure}
              />
            </>
          ) : (
            <div className="placeholder">
              <p>👈 Enter trip details in the form to start analysis</p>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}