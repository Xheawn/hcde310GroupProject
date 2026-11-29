# HW6 AI Use Log — Photo Window

## Try

We used our P2 proposal as the specification for the Flask prototype. It defined our audience, search flow, data sources, and saved favorites. Since P2, we have used ChatGPT to generate the initial implementation described in the V2 README, review the repository against the HW6 requirements, troubleshoot setup, and draft `progress.md` and this log.

## Predict

Before testing, we expected the search form to return Seattle viewpoints with forecasts and reasons based on the user's preferences. We expected a newly saved viewpoint to appear in Favorites after restarting Flask. For a search with no usable matches, we expected the interface to show an explanation and suggest widening the search.

## Run

Shawn tried to start Flask in the virtual environment and saw `ModuleNotFoundError: No module named 'flask'`. An installation attempt from the repository root also failed because `requirements.txt` is inside `PhotoWindowV2/`. After switching into that folder and installing the listed requirements, he started Flask and opened the app.

[Add the live query you ran, the result you checked, the new favorite you confirmed after restarting Flask, and the result of your empty-state or error check. Link to the evidence in `progress.md`.]

## Explain

The initial AI-assisted implementation follows the P2 structure. Seattle Viewpoints supplies the locations, Open-Meteo supplies forecast data, and the app combines those with the user's preferences. The app saves favorites by viewpoint ID, so reopening Favorites uses those IDs to look up the location names.

The repository review identified a case worth checking ourselves. A short time budget limits the candidate area, and requiring a usable photo can narrow the results further. [Add what you observed when you tested the short search and what you decided to change or keep.]

## Log

- Tool used: ChatGPT.
- [Add the share links or references to the relevant conversations since P2.]
- [List the parts of the implementation you reviewed or changed yourselves, and the key code you annotated in your own words.]