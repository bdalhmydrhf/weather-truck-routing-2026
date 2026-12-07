# 🚚 Weather-Aware Truck Routing

A full-stack application that helps truck drivers find the safest route based on weather conditions, load weight, and travel time.

## 🌟 Features

- **Route Options**: Generates up to 3 route alternatives using the OSRM routing API.
- **Weather Sampling**: Samples weather every 10, 25, or 50 miles along the route, using the truck's Estimated Time of Arrival (ETA) at each checkpoint.
- **Risk Engine**: Classifies weather risk (Low, Moderate, High, Severe, No Travel) based on the wind, rain, and snow thresholds defined in the assessment, and applies load-specific rules.
- **Route Recommendation**: Recommends the best route by prioritizing:
  1. Fewest Severe miles
  2. Fewest High miles
  3. Lowest average risk score
  4. Shortest travel time
- **Interactive Map**: Displays routes, checkpoints, risk levels, ETAs, and weather details (wind, rain, snow, reason) using Leaflet.
- **Weather Heatmap**: A 0–48 hour view along the trip corridor with an interactive slider that filters checkpoints by ETA.

## 🛠️ Tech Stack

- **Backend**: Django, Django REST Framework, Python 3.10+
- **Frontend**: React (Vite), Leaflet, Axios
- **APIs Used**:
  - [OSRM](http://project-osrm.org/) – Routing (public demo server)
  - [Open-Meteo](https://open-meteo.com/) – Hourly weather forecast
  - [Nominatim](https://nominatim.org/) – Geocoding (optional)

## 🚀 How to Run Locally

### Prerequisites
- Python 3.10+
- Node.js 18+
- Internet connection (for OSRM & Open-Meteo APIs)

### Backend Setup
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt

# Create .env (copy from .env.example)
cp .env.example .env
# Edit .env with your values if needed

python manage.py migrate
python manage.py runserver
Backend runs on http://127.0.0.1:8000

Frontend Setup
bash
cd frontend
npm install
npm run dev
Frontend runs on http://localhost:5173

Environment Variables
Backend (.env): See .env.example for required variables.

Frontend (optional): Set VITE_API_BASE_URL if the backend is hosted on a different domain.

📝 Risk Rules
Condition	Low	Moderate	High	Severe	No Travel
Wind (mph)	<25	25-34	35-44	45-54	≥55
Rain (in/hr)	<0.10	0.10-0.25	0.25-0.50	0.50-1.00	>1.00
Snow (in/hr)	<0.5	0.5-1.0	1.0-2.0	2.0-3.0	>3.0
Load Rules:

≥55 mph → No Travel (any load)

45–54 mph + >30,000 lb → No Travel

35–44 mph + >40,000 lb → Severe

⚠️ Known Limitations
Route Alternatives: The OSRM public demo server may return fewer than 3 routes for very long trips because it may not find enough reasonable alternative paths. The application displays all available routes.

Weather Data: Open-Meteo provides forecasts for up to 16 days. For dates far in the future, it may return default/climate values.

Routing Server Stability: The public OSRM demo server is not guaranteed to be 100% available. For production, a self-hosted OSRM instance is recommended.

Heatmap: The heatmap shows risk levels at checkpoints based on their ETA. The slider filters checkpoints by their ETA time; it does not re-fetch weather for arbitrary hours.

🧪 Testing
Run backend tests:

bash
cd backend
python manage.py test routing
👩‍💻 Author
Rahaf Abdalhmed