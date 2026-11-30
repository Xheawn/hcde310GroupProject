# CC2 Prep — Photo Window

## What the function does

I chose `storage.update()` in `PhotoWindowV2/storage.py`. It loads the existing favorites, adds or removes a viewpoint by its ID, and writes the updated list to `favorites.json`. On our flow diagram, it sits between the save route and the JSON file, where the app reads the current list and writes it back after making a change.

## What happens if something goes wrong?

- **The JSON file is missing.** `storage.read()` returns an empty list. The first successful save creates `favorites.json` with the viewpoint ID and save time.
- **The form has no valid viewpoint ID.** The save route rejects the request before it calls `storage.update()`.
- **The Seattle Viewpoints API fails during the save.** The route checks that the viewpoint exists before calling `storage.update()`. If that lookup fails, the route shows an error and the saved list stays as it was.
- **Someone saves the same viewpoint twice.** The function checks whether the ID is already in the list before adding it, so the second click does not create another entry.

In our walkthrough, I saved West Montlake Park and saw its entry appear in `favorites.json`. After I restarted Flask and reopened Favorites, the app read the file again and showed the same park.

## One change I could make by hand

I would shorten the saved timestamp to show seconds without fractional seconds. On line 15 of `PhotoWindowV2/storage.py`, I would change `.isoformat()` to `.isoformat(timespec='seconds')` where the function sets `saved_at`. I would save a new viewpoint and check that its timestamp still includes the time-zone offset.

## Last code change

[V2 commit — 4e8c78d]
