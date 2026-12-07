# Photo Window — P3 Testing

## Tests and Verification

### Manual Testing

Testing date: December 6, 2026

| Test | Expected Result | Actual Result | Status |
|---|---|---|---|
| Homepage loading | Display the search form | All input fields were displayed correctly. | Pass |
| Citywide search | Return photography recommendations across Seattle | Recommended locations were displayed successfully. | Pass |
| Walking budget search | Recommend nearby photography locations | Locations near UW Seattle were displayed for a 60-minute time budget. | Pass |
| Optional planned time | Allow searching without a planned start time | The search worked with the date and time left empty. | Pass |
| Location photos | Display location photos and source information | Photos, author information, dates, and licenses were displayed. | Pass |
| Weather information | Display weather forecasts | Temperature, rain probability, and cloud cover were displayed. | Pass |
| Interactive map display | Display recommended locations on a map | The Leaflet map and location markers were displayed. | Pass |
| Daylight warning | Warn users when the planned time is outside daylight hours | The daylight warning was displayed correctly. | Pass |
| Add favorites | Save a selected photography location | West Montlake Park was successfully added to favorites. | Pass |
| Remove favorites | Remove a selected favorite | The selected favorite was removed without affecting other saved locations. | Pass |
| JSON storage | Save favorite records in a local JSON file | The location ID and saved time were successfully written to favorites.json. | Pass |
| Unavailable favorite | Handle unavailable saved locations | The application displayed an unavailable-location message and allowed the user to remove the record. | Pass |
| Empty state | Display a helpful message when no locations match | A one-minute search displayed a no-results message and suggested increasing the time budget or changing the search area. | Pass |
| Date input validation | Accept valid dates in MM/DD/YYYY format | Valid dates and times were accepted during subsequent testing. The earlier intermittent issue remains unexplained. | Pass on retest |

### Automated Testing

We ran the following command in the PhotoWindowV2 directory:

    python3 -m pytest -v

| Test File | Number of Tests | Result |
|---|---:|---|
| tests/test_app.py | 8 | Pass |
| tests/test_photos.py | 9 | Pass |
| tests/test_weather.py | 1 | Pass |
| Total | 18 | Pass |

Final result: 18 passed in 0.15 seconds.

The automated tests cover the application workflow, error handling, corrupted data, custom inputs, photography theme matching, photo verification, fallback behavior, and planned weather forecasts.

### Failure Case Testing

We tested the application with a one-minute time budget, Scenic views as the photography theme, and UW Seattle as the starting location.

The application correctly displayed a no-results message instead of crashing or returning unsuitable recommendations. It also suggested increasing the available time or searching all Seattle viewpoints.

### Verification Summary

We used both manual testing and automated testing to verify the application. We checked the actual search results, location photos, weather forecasts, map display, and JSON storage instead of relying only on AI-generated code.

All 18 automated tests passed. Most manual checks also passed, although the date input validation requires further investigation.

## Testing with People

### Target Audience

Our target audience is UW students who enjoy photography and want to explore Seattle during their limited free time.

### Testing Tasks

We asked participants to search for photography locations, review photos and weather information, explore the map, and use the favorites feature.

### Participant 1

- Background: A UW student who enjoys outdoor photography during breaks between classes.
- Observation: The participant was able to search for nearby photography spots and view the recommended locations.
- Feedback: The application was useful, but the difference between "Within walking budget" and "All Seattle viewpoints" could be explained more clearly.

### Participant 2

- Background: A UW student who enjoys exploring Seattle and taking landscape photos.
- Observation: The participant explored the recommended locations, photos, and weather information.
- Feedback: Combining location photos and weather information was helpful. However, entering the planned date and time could be more convenient.

### Participant 3

- Background: A UW student interested in discovering new photography locations during weekends.
- Observation: The participant explored the map and tried the favorites feature.
- Feedback: The interactive map and favorites feature were useful, but the saved date and time could be displayed in a more readable format.

## Design Iteration

### Problem

The original search area instructions combined multiple explanations in one paragraph, making the difference between the two search modes less clear. Participant 1 identified this issue during user testing.

### Change

We updated `PhotoWindowV2/templates/index.html` by adding separate explanations for "Within walking budget" and "All Seattle viewpoints."

We also clarified that distances are straight-line estimates rather than actual walking routes.

### Rationale

This improvement helps users understand both search modes and choose an appropriate option based on their available time.

### Verification

After the modification, we manually tested both search modes and confirmed that they worked correctly.

We also reran the automated test suite, and all 18 tests passed.

## Run Check


### Local Installation Verification

Date: December 6, 2026

We created a new virtual environment to verify that the application could run without relying on previously installed packages.

- Created a clean Python virtual environment.
- Installed all dependencies using requirements.txt.
- Verified the configuration in .env.example.
- Successfully started the Flask application.
- Tested photography recommendations, planned date and time, weather information, location photographs, and the interactive map.

### Issues and Improvements

Port 8082 was already occupied by another running server. We resolved this issue by using an alternative port.

We also moved the updated README.md to the repository root so that installation instructions could be easily accessed.

### Result

The local installation and application verification passed.

### Independent Run Check

- **Tester:** A friend of a team member with limited programming experience.
- **Device:** MacBook Pro.
- **Task:** Clone the repository and run Photo Window using only the README instructions.
- **Result:** She downloaded the project, started Photo Window, and used the app in her browser.
- **Issues encountered:** She was unsure what “clone the repository” meant and installed VS Code because she thought she needed it. She suggested giving the download command and the command to enter the app folder separate steps and copyable code blocks. She also wanted to see How to Run before Design Choices and Technical Choices.
- **Improvements made:** We moved How to Run directly below the project introduction, explained cloning in plain language, and put each of the first two commands in its own numbered step. The instructions now explain how to open Terminal on a Mac and clarify that VS Code is optional.
