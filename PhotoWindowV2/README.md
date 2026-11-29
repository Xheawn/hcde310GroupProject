# Photo Window
Local Flask course-project prototype based on the P2 proposal. Python 3.10+.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. Windows activation: `.venv\Scripts\activate`.
Run `python -m pytest` from this directory.

Live network access is required for Seattle Viewpoints, Open-Meteo, Leaflet and OpenStreetMap tiles. No API keys are needed for the public noncommercial endpoints. Weather is cached for 15 minutes and requested for at most 12 shortlisted viewpoints per search. Viewpoints are cached for 15 minutes. Time adjusts shortlist size and distance weight; distance is straight-line, not travel time. Viewpoint characteristics and photo themes contribute separately to recommendation ranking. Forecasts use the current Seattle hour. Favorites are shared local JSON data, not per-user accounts. This is a local prototype, not a production multi-user service. Do not expose it publicly without security and storage improvements.

Sources: Seattle Parks Viewpoints (Seattle Open Data), Open-Meteo (CC BY 4.0), Leaflet, OpenStreetMap contributors. Review provider terms before deployment.

AI disclosure: This initial implementation was generated with ChatGPT from the team's P2 proposal. Review and understand the code, record actual AI use in the course log, verify live API responses, and conduct real usability testing before submission. No user testing is claimed here.

## V2 changes
Custom integer duration (1–1440 minutes), free-text English themes, curated place-name hints and rain-aware scoring. The default search uses a rough straight-line round-trip walking budget (4 km/h, 10 minutes for photos), not verified routes. An optional planned start uses Seattle local time. For dates in the Open-Meteo forecast range, recommendations show the forecast for the start hour and whether the planned window overlaps daylight or the 30 minutes on either side of sunrise or sunset. Searches without a planned time use the current forecast.

## Location photographs

Search results require a verified photograph of the named location or its view. A matching photo is preferred. A verified photo without theme evidence is labeled as a location reference. Location suitability is evaluated independently and weaker matches are identified in each recommendation.

Photo lookup tries a location-and-theme search, a location-only search, Wikipedia and Commons location files, nearby geotagged files with independent place evidence, and the attributed local catalog. Set `FLICKR_API_KEY` before starting Flask to also check Flickr. The recommendation search checks more viewpoints when the first batch cannot fill the results. Flask logs candidate, theme-match, photo, API-error and result counts. `photo_unavailable` counts completed lookups with no verified image, and `photo_unresolved` counts misses where a provider or file could not be checked.
