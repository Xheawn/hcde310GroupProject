# Photo Window

Photo Window is a Flask web application that helps UW students discover photography locations in Seattle based on their available time, photography preferences, and weather conditions.

## Target Audience and Value

Our target users are UW students who enjoy photography and want to explore Seattle during their free time. Instead of checking maps, weather forecasts, and photography locations separately, users can find this information in one application.

## Main Features

- Personalized recommendations based on available time, photography theme, and starting location.
- Optional planned date and time with weather and daylight information.
- Nearby and citywide search modes.
- Verified location photographs with source attribution.
- Interactive Leaflet map.
- Favorites saved in a local JSON file.
- Helpful messages for empty results and application errors.

## Design Choices

We designed Photo Window as a browser-based application for easy access without installing a mobile app.

Recommendations appear when users submit their preferences. The application remembers favorite locations through JSON storage.

Based on usability concerns, we added separate explanations for the two search area options to make their differences clearer.

When no suitable locations are found, the application suggests increasing the time budget or expanding the search area.

## Technical Choices

- Python and Flask: Handle application logic and web requests.
- Seattle Parks Viewpoints API: Provides photography location data.
- Open-Meteo API: Provides weather forecasts and daylight information.
- Wikimedia Commons: Provides historical location photographs.
- Leaflet and OpenStreetMap: Display recommendations geographically.
- JSON: Provides lightweight persistent storage for favorites.

Our depth feature is Made for a Place, implemented through Seattle-specific recommendations and an interactive map.

## How to Run

Requirements: Python 3.10+ and an internet connection.

1. Clone the repository:

```bash
git clone https://github.com/Xheawn/hcde310GroupProject.git
cd hcde310GroupProject/PhotoWindowV2
```

2. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

For Windows:

```powershell
.venv\Scripts\activate
```

3. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

4. Start the application:

```bash
python -m flask --app app run --port 8082
```

5. Open http://127.0.0.1:8082 in your browser.

No API keys are required for the main features. An optional `FLICKR_API_KEY` enables additional photo searches. See `.env.example`.

## Testing

Run automated tests using:

```bash
python -m pytest -v
```

On December 6, 2026, all 18 automated tests passed.

See [testing.md](testing.md) for manual testing, user testing, design iteration, and run check records.

## AI Use

We used ChatGPT to assist with code generation, debugging, documentation, and interface improvements. Our team reviewed the implementation and manually verified application behavior.

See [AI Use Log](P3/ai_use.md) for details.

## Limitations

- Distances are straight-line estimates rather than actual walking routes.
- Historical photographs may not reflect current conditions.
- Weather forecasts may change and nearby locations may share similar forecasts.
- Favorites are stored locally and shared rather than linked to individual accounts.

## Next Steps

1. Integrate actual walking routes and travel-time estimates.
2. Improve planned date and time input based on usability testing.
3. Improve favorites management and personalization.

## Demo Video

[Watch the Photo Window Demo Video](https://drive.google.com/file/d/16102DscvSOWwTfcyCo1g_xab0Dm7kd9H/view?usp=sharing)

## Data Sources

Seattle Open Data, Open-Meteo (CC BY 4.0), Wikimedia Commons, Leaflet, and OpenStreetMap contributors.

### Final Regression Testing

After completing the P3 design iteration, we reran the full automated test suite on December 6, 2026.

Final result: 18 passed in 0.15 seconds.

No automated test failures were detected after the interface changes.