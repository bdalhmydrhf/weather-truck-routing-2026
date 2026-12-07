import { useState } from 'react';
import { geocode } from '../api'; // استيراد دالة geocode من api.js

export default function InputForm({ onSubmit, loading }) {
  const [originLon, setOriginLon] = useState('-87.6298');
  const [originLat, setOriginLat] = useState('41.8781');
  const [destLon, setDestLon] = useState('-104.9903');
  const [destLat, setDestLat] = useState('39.7392');
  const [departure, setDeparture] = useState('2026-12-07T08:00');
  const [loadLb, setLoadLb] = useState('25000');
  const [intervalMiles, setIntervalMiles] = useState('25');

  // حالة البحث عن المدن
  const [originCity, setOriginCity] = useState('');
  const [destCity, setDestCity] = useState('');
  const [searchingOrigin, setSearchingOrigin] = useState(false);
  const [searchingDest, setSearchingDest] = useState(false);
  const [searchError, setSearchError] = useState('');

  const handleSearchOrigin = async () => {
    if (!originCity) return;
    setSearchingOrigin(true);
    setSearchError('');
    try {
      const data = await geocode(originCity);
      setOriginLon(data.lon.toString());
      setOriginLat(data.lat.toString());
      setOriginCity(data.label); // عرض الاسم الكامل للمدينة
    } catch (err) {
      setSearchError('Could not find origin city. Please try again.');
    } finally {
      setSearchingOrigin(false);
    }
  };

  const handleSearchDest = async () => {
    if (!destCity) return;
    setSearchingDest(true);
    setSearchError('');
    try {
      const data = await geocode(destCity);
      setDestLon(data.lon.toString());
      setDestLat(data.lat.toString());
      setDestCity(data.label);
    } catch (err) {
      setSearchError('Could not find destination city. Please try again.');
    } finally {
      setSearchingDest(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit({
      origin: { lon: parseFloat(originLon), lat: parseFloat(originLat) },
      destination: { lon: parseFloat(destLon), lat: parseFloat(destLat) },
      departure: new Date(departure).toISOString(),
      loadLb: parseFloat(loadLb),
      intervalMiles: parseInt(intervalMiles),
    });
  };

  return (
    <form className="input-form" onSubmit={handleSubmit}>
      <h2>🚚 Trip Details</h2>

      {searchError && <div className="error-box" style={{ marginBottom: '10px' }}>{searchError}</div>}

      <fieldset>
        <legend>📍 Origin</legend>
        <div style={{ display: 'flex', gap: '5px', marginBottom: '8px' }}>
          <input 
            type="text" 
            placeholder="City name (e.g., Chicago)" 
            value={originCity} 
            onChange={e => setOriginCity(e.target.value)} 
            style={{ flex: 1, marginTop: 0 }}
          />
          <button type="button" onClick={handleSearchOrigin} disabled={searchingOrigin} className="submit-btn" style={{ width: 'auto', padding: '6px 12px', fontSize: '12px' }}>
            {searchingOrigin ? '...' : 'Search'}
          </button>
        </div>
        <label>
          Longitude
          <input type="number" step="0.0001" value={originLon} onChange={e => setOriginLon(e.target.value)} required />
        </label>
        <label>
          Latitude
          <input type="number" step="0.0001" value={originLat} onChange={e => setOriginLat(e.target.value)} required />
        </label>
      </fieldset>

      <fieldset>
        <legend>🎯 Destination</legend>
        <div style={{ display: 'flex', gap: '5px', marginBottom: '8px' }}>
          <input 
            type="text" 
            placeholder="City name (e.g., Denver)" 
            value={destCity} 
            onChange={e => setDestCity(e.target.value)} 
            style={{ flex: 1, marginTop: 0 }}
          />
          <button type="button" onClick={handleSearchDest} disabled={searchingDest} className="submit-btn" style={{ width: 'auto', padding: '6px 12px', fontSize: '12px' }}>
            {searchingDest ? '...' : 'Search'}
          </button>
        </div>
        <label>
          Longitude
          <input type="number" step="0.0001" value={destLon} onChange={e => setDestLon(e.target.value)} required />
        </label>
        <label>
          Latitude
          <input type="number" step="0.0001" value={destLat} onChange={e => setDestLat(e.target.value)} required />
        </label>
      </fieldset>

      <fieldset>
        <legend>⏰ Time & Load</legend>
        <label>
          Departure Time
          <input type="datetime-local" lang="en-US" value={departure} onChange={e => setDeparture(e.target.value)} required />
        </label>
        <label>
          Load Weight (lb)
          <input type="number" step="1000" value={loadLb} onChange={e => setLoadLb(e.target.value)} required />
        </label>
        <label>
          Sampling Interval (miles)
          <select value={intervalMiles} onChange={e => setIntervalMiles(e.target.value)}>
            <option value="10">10 miles</option>
            <option value="25">25 miles</option>
            <option value="50">50 miles</option>
          </select>
        </label>
      </fieldset>

      <button type="submit" disabled={loading} className="submit-btn">
        {loading ? '⏳ Analyzing...' : '🔍 Analyze Routes'}
      </button>
    </form>
  );
}
