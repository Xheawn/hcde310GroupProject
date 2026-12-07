# P3 AI Use Log

## AI Tools and Purpose

We used ChatGPT to assist with debugging, interface improvements, code explanations, testing, and documentation.

## Spec First

Before modifying the interface, we defined our goal: clarify the two search area options while preserving the existing layout and search functionality.

## Human Contributions

Our team made the final design decisions, reviewed AI suggestions, and manually applied changes to the application.

## Verification

We verified AI-assisted work through:

- 18 successful automated tests before the final interface update.
- Manual testing of both search modes.
- Testing favorites, JSON storage, and empty-result handling.
- Checking the updated search area instructions.
- Installing and running the app in a clean virtual environment.

## Reflection

AI improved our development efficiency, but human review and practical testing were necessary to ensure reliable functionality. Our team remains responsible for the final implementation.

## Problems and Fixes

- Flask initially failed to start because the terminal was using the wrong Python environment. We resolved this by activating the correct virtual environment.
- Port 8082 was already occupied. We used an alternative port to continue testing.
- The search area instructions were unclear. We added separate explanations for both search modes without changing the backend logic.
- We encountered an intermittent date-validation issue. Later searches worked correctly, but the exact cause remains unconfirmed.

After the interface changes, we manually tested both search modes and reran all 18 automated tests successfully.