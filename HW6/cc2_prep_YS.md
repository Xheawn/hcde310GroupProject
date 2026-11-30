# CC2 Preparation — Photo Window

## What the function does

The `planned_time()` function in `app.py` reads the user's planned departure time from the search form. It converts the input into a Python datetime object using Seattle's time zone. On our flow diagram, it belongs to the search route in `app.py`.

## What if something goes wrong?

- If the input is empty, the function returns `None`.
- If the API fails, this function is not directly affected because it does not call external APIs.
- If the JSON file is missing, this function is not affected because it does not access saved data.

## One change I could make by hand

I could remove unnecessary spaces from the user's time input by adding `.strip()` to the statement that reads `planned_at` on line 13 of `app.py`.

## Last code change

[Insert the commit link.]

## HW5 look-back

In HW5, searching for a nonexistent artist returned unrelated artworks. I would catch this problem by testing both valid and invalid inputs and checking the results.

Photo Window could have a similar problem if recommended locations do not match the selected photography theme. I would test different themes and check whether the recommendations are relevant.
