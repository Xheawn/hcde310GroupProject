A user can enter a starting point, time budget, and photography theme, find a Seattle viewpoint using live location and weather data, and reopen a saved viewpoint after restarting Photo Window.

# Photo Window — HW6 Build Progress

## What works now

The Flask app starts locally. The search form accepts a starting point, a time budget, and a photography theme. Python retrieves locations from Seattle Viewpoints, filters and ranks candidates, and requests Open-Meteo forecasts for shortlisted locations. The results page shows viewpoint photos, forecast information when available, recommendation reasons, and a map. The interface also has messages for empty results and unavailable data.

Users can save and remove locations from Favorites. The app stores `spot_id` and `saved_at` in `favorites.json`, following the saved data model in P2. A new installation can start with an empty list. The project includes a README, `requirements.txt`, and `.env.example`.

### Live walkthrough

[Watch the walkthrough: search, save, restart, and reopen Favorites](live-walkthrough.mov)

- **Search:** We started at UW Seattle, entered 60 minutes and Scenic views, and searched within the walking budget.
- **Results:** Photo Window recommended West Montlake Park and showed its photo, map location, and recommendation reason. The Open-Meteo forecast for 9:00 a.m. Seattle time on November 30 showed 9.1°C, a 96% chance of rain, and 100% cloud cover.
- **Save and reopen:** We saved West Montlake Park and saw it in Favorites and in `favorites.json`. We stopped and restarted Flask, then reopened Favorites and confirmed that the same viewpoint was still listed.
- **Empty and error states:** The app has messages for no matches and API failures. Verifying those states in the running app remains a P3 task.

## Flow diagram

![Team diagram of the search and favorites flow](flow_diagram.png)

## Design decision since P2

In P2, the mockups showed a photo on each recommendation card. In V2, we require a photo that shows the named viewpoint or its view. When we can verify the location but cannot verify a match to the requested theme, we label the image as a location reference. We chose this because a student deciding where to spend a short break needs a realistic sense of what they can see from that spot. This can reduce the number of results, so the empty state suggests widening the search.

## Priorities for P3

### Must Have

1. **Verify the core flow:** Test live API requests, empty results, and JSON persistence on both teammates' machines.
2. **Conduct usability testing:** Test with three UW students, identify problems, implement improvements, and retest.
3. **Check accessibility:** Review keyboard navigation, visible focus, form labels, image descriptions, and text contrast.
4. **Validate our place-specific feature:** Confirm that users can locate recommended viewpoints on the map and understand the recommendation reasons.

### Should Have

5. **Improve time recommendations:** Use sunrise, sunset, and hourly weather forecasts to recommend suitable photography times.
6. **Improve travel estimates:** Account for actual walking routes, round-trip travel, and photography time.
7. **Improve location data:** Simplify the Seattle Viewpoints API request and create a local JSON catalog with verified photography theme tags.
8. **Improve weather scoring:** Consider precipitation probability, precipitation amount, and cloud cover according to the selected photography theme.
9. **Improve recommendation explanations and fallback behavior:** Provide clearer reasons for recommendations and handle unavailable API data gracefully.

### Final Delivery

10. Verify the final application, update setup instructions, document changes made after user testing, and prepare the final demonstration.

## P3 usability test plan

We plan to recruit three UW Seattle students through personal invitations. The roles and target date carry forward from P2. We will confirm individual times before testing.

| Participant | Why they fit our audience | Target session |
| --- | --- | --- |
| P1 — UW student who takes photos between classes | Can tell us whether the time budget helps them find somewhere nearby | Dec. 1 (tentative, time to be confirmed) |
| P2 — UW student who photographs Seattle parks on weekends | Can tell us whether the weather and map help compare viewpoints | Dec. 1 (tentative, time to be confirmed) |
| P3 — UW student who mainly takes phone photos and is unfamiliar with Seattle viewpoints | Can tell us whether the photos and recommendation reasons make sense without local knowledge | Dec. 1 (tentative, time to be confirmed) |

Each participant will use the app to find a spot for a one-hour photo outing from UW, locate it on the map, explain why they would choose it, and save and reopen it in Favorites. We will track time to choose a spot, whether they need help, and which information influenced their choice. Our targets are for at least two of three participants to find a viable spot within three minutes without help and identify it on the map, and for all three to save and reopen a favorite without help. We plan to review the findings and make revisions on Dec. 2–4.
