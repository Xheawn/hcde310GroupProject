A user can enter a starting point, time budget, and photography theme, find a Seattle viewpoint using live location and weather data, and reopen a saved viewpoint after restarting Photo Window.

# Photo Window — HW6 Build Progress

## What works now

The Flask app starts locally. The search form accepts a starting point, a time budget, and a photography theme. Python retrieves locations from Seattle Viewpoints, filters and ranks candidates, and requests Open-Meteo forecasts for shortlisted locations. The results page shows viewpoint photos, forecast information when available, recommendation reasons, and a map. The interface also has messages for empty results and unavailable data.

Users can save and remove locations from Favorites. The app stores `spot_id` and `saved_at` in `favorites.json`, following the saved data model in P2. A new installation can start with an empty list. The project includes a README, `requirements.txt`, and `.env.example`.

### Live walkthrough

- Search used: [starting point, time budget, and theme]
- Result checked: [viewpoint name and forecast hour shown on the page]
- Persistence check: [viewpoint saved, Flask stopped and restarted, and the same viewpoint found in Favorites]
- Empty or error state checked: [input or condition and the message the app showed]

[1. Search inputs](media/01-search.png) ·
[2. Live recommendations](media/02-results.png) ·
[3. Newly saved viewpoint](media/03-saved.png) ·
[4. Favorites after restarting Flask](media/04-restarted.png)

## Flow diagram

![Team diagram of the search and favorites flow](media/flow-diagram.jpg)

## Design decision since P2

In P2, the mockups showed a photo on each recommendation card. In V2, we require a photo that shows the named viewpoint or its view. When we can verify the location but cannot verify a match to the requested theme, we label the image as a location reference. We chose this because a student deciding where to spend a short break needs a realistic sense of what they can see from that spot. This can reduce the number of results, so the empty state suggests widening the search.

## Priorities for P3

1. **Verify the core flow on both teammates' machines.** Check live Seattle Viewpoints and Open-Meteo results, an empty search, and Favorites after restarting Flask. Confirm the README and configuration match the setup steps we actually use.
2. **Test with three people and revise.** Observe each person's search, map use, and saving flow. Fix the highest-priority issue we observe and rerun the affected task.
3. **Check accessibility.** Test keyboard navigation and visible focus, form labels and photo descriptions, and text contrast. Record the findings and fixes.
4. **Validate our place-specific feature.** Check that users can locate a recommendation on the map, understand the straight-line distance, and explain whether the location works for their plans.
5. **Improve recommendation explanations and fallback behavior.** Use details that helped rank each spot, such as distance and rain probability, to explain the recommendation. Check whether Favorites can give a more helpful response when the location service is unavailable.
6. **Prepare the final demo and handoff.** Verify the demo scenario from a fresh setup and record the changes made after user testing.

## P3 usability test plan

We plan to recruit three UW Seattle students through personal invitations. The roles and target date carry forward from P2. We will confirm individual times before testing.

| Participant | Why they fit our audience | Target session |
| --- | --- | --- |
| P1 — UW student who takes photos between classes | Can tell us whether the time budget helps them find somewhere nearby | Dec. 1, [time/status] |
| P2 — UW student who photographs Seattle parks on weekends | Can tell us whether the weather and map help compare viewpoints | Dec. 1, [time/status] |
| P3 — UW student who mainly takes phone photos and is unfamiliar with Seattle viewpoints | Can tell us whether the photos and recommendation reasons make sense without local knowledge | Dec. 1, [time/status] |

Each participant will use the app to find a spot for a one-hour photo outing from UW, locate it on the map, explain why they would choose it, and save and reopen it in Favorites. We will track time to choose a spot, whether they need help, and which information influenced their choice. Our targets are for at least two of three participants to find a viable spot within three minutes without help and identify it on the map, and for all three to save and reopen a favorite without help. We plan to review the findings and make revisions on Dec. 2–4.