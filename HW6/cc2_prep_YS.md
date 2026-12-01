# CC2 Preparation — Photo Window

## What the function does

The `get_spots()` function in `parks.py` retrieves photography locations from the Seattle Viewpoints API. It extracts the location ID, name, address, latitude, and longitude, and returns a list of valid photography spots. On our flow diagram, it belongs to the Seattle Viewpoints API section.

## What if something goes wrong?

- If the API returns no locations, the function returns an empty list.
- If the API request fails, the function raises an exception.
- If a location has invalid data, the function skips that location.
- If the JSON file is missing, this function is not directly affected because it does not access the local favorites file.

## One change I could make by hand

I could change the API cache duration from 15 minutes to 5 minutes.

In line 6 of `parks.py`, I would change `900` to `300`.

This would allow the app to refresh its location data more frequently, although it could increase the number of API requests.

## Last code change

## Last code change

[V2 commit — 4e8c78d](https://github.com/Xheawn/hcde310GroupProject/commit/4e8c78d5bd64c90980bfa798867015912dc0e6a9)

## HW5 look-back

In HW5, searching for a nonexistent artist returned unrelated artworks. I learned that API responses should be checked rather than accepted directly.

Photo Window could have a similar problem if the API returns invalid location data or if recommendations do not match the user's theme. Our `get_spots()` function checks location names and coordinates before returning the data. I would also test different photography themes to check recommendation accuracy.
