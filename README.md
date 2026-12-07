# Photo Window

Photo Window is a Flask web application that helps UW students discover photography locations in Seattle based on their available time, photography preferences, and weather conditions.

## How to Run

You’ll need Python 3.10 or later, Git, and an internet connection. On a Mac, open Terminal (press Command–Space and search for Terminal). On Windows, open PowerShell. Run the commands in the same window. VS Code is optional.

1. Download a copy of the project to your computer (called cloning the repository).

   ```bash
   git clone https://github.com/Xheawn/hcde310GroupProject.git
   ```

2. Switch to the app folder inside the downloaded project.

   ```bash
   cd hcde310GroupProject/PhotoWindowV2
   ```

3. Create and activate a virtual environment. On macOS or Linux, run these commands.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows, run these commands in PowerShell.

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install the Python packages Photo Window needs.

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Start Photo Window. Leave this terminal window open while using the app.

   ```bash
   python -m flask --app app run --port 8082
   ```

6. Open http://127.0.0.1:8082 in your browser.

No API keys are required for the main features. An optional `FLICKR_API_KEY` enables additional photo searches. See `.env.example`.

If port 8082 is already in use, run:

```bash
python -m flask --app app run --port 8083
```

Then open http://127.0.0.1:8083.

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

When no suitable locations are found, the application suggests increasing the time budget or expanding the search area. If the Seattle Viewpoints API is unavailable, the application displays an error message. If weather data is unavailable, users can still view locations with a forecast-unavailable notice.

These design choices help users understand what went wrong and continue using the application when possible.

## Technical Choices

- Python and Flask: Handle application logic and web requests.
- Seattle Parks Viewpoints API: Provides photography location data.
- Open-Meteo API: Provides weather forecasts and daylight information.
- Wikimedia Commons: Provides historical location photographs.
- Leaflet and OpenStreetMap: Display recommendations geographically.
- JSON: Provides lightweight persistent storage for favorites.

Our depth feature is Made for a Place, implemented through Seattle-specific recommendations and an interactive map.

Seattle Viewpoints provides information about where users can take photographs, while Open-Meteo helps them evaluate when weather conditions may be suitable.

By combining these resources with personal preferences and time budgets, Photo Window provides personalized recommendations rather than simply displaying raw data.

We chose Leaflet because geographic information is essential for exploring physical locations. JSON provides lightweight persistent storage without requiring a database.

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

- Walking distances are estimated using straight-line distances because pedestrian routing data is not integrated.
- Historical photographs may not reflect current conditions because they are obtained from existing photo collections.
- Nearby locations may share similar weather forecasts due to the spatial resolution of weather data.
- Favorites are shared locally because individual user accounts are not implemented.

## Next Steps

1. Integrate pedestrian routing data to improve walking-distance and travel-time accuracy.
2. Improve the planned date and time input based on Participant 2's feedback to reduce input errors and make scheduling easier.
3. Display favorite timestamps in a more readable format based on Participant 3's feedback.

## Demo Video

[Watch the Photo Window Demo Video](https://drive.google.com/file/d/16102DscvSOWwTfcyCo1g_xab0Dm7kd9H/view?usp=sharing)

## Data Sources

Seattle Open Data, Open-Meteo (CC BY 4.0), Wikimedia Commons, Leaflet, and OpenStreetMap contributors.

### Final Regression Testing

After completing the P3 design iteration, we reran the full automated test suite on December 6, 2026.

Final result: 18 passed in 0.15 seconds.

No automated test failures were detected after the interface changes.