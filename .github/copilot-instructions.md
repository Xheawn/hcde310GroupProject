# Photo Window — Project Context

## Project Overview

Photo Window is a Flask web application that helps UW students discover photography locations in Seattle based on available time, photography themes, location, and weather conditions.

## Technical Stack

- Python and Flask
- HTML, CSS, and JavaScript
- Seattle Parks Viewpoints API
- Open-Meteo API
- Wikimedia Commons
- Leaflet and OpenStreetMap
- Local JSON storage

## Project Structure

- `PhotoWindowV2/app.py`: Flask routes and application logic.
- `PhotoWindowV2/parks.py`: Seattle viewpoint data.
- `PhotoWindowV2/weather.py`: Weather forecasts.
- `PhotoWindowV2/recommend.py`: Recommendation logic.
- `PhotoWindowV2/photos.py`: Location photograph retrieval.
- `PhotoWindowV2/storage.py`: Favorites management.
- `PhotoWindowV2/templates/`: HTML templates.
- `PhotoWindowV2/static/`: CSS and JavaScript.
- `PhotoWindowV2/tests/`: Automated tests.

## Development Rules

- Preserve existing functionality unless changes are requested.
- Keep the interface simple and consistent.
- Handle API failures and empty results gracefully.
- Clearly distinguish estimated distances from actual walking routes.
- Use verified location photographs with attribution.
- Never hardcode or expose private API keys.
- Avoid unnecessary dependencies and unrelated code changes.

## AI Workflow and Testing

- Define requirements before generating code.
- Make a local Git commit before multi-file AI agent changes.
- Review all AI-generated changes and inspect the full diff.
- Test normal and failure cases.
- Run `python -m pytest -v` from PhotoWindowV2.
- Document AI use in `P3/ai_use.md`.