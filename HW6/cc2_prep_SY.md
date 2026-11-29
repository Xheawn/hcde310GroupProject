# CC2 Practice — Campus Events Example

## What the function does

The save route receives an event ID from the results page. It reads the bookmark file, adds the event if it is new, and writes the updated list. On the diagram, this is the Save route box and its two arrows to the JSON file.

## What if the file is missing?

The read function returns an empty list. The first successful save then creates the JSON file with one entry.

## One change I could make by hand

I would change the success message to show a link back to the event. I would edit the return statement in the save route and use the event ID already submitted by the form. In my project prep, I would list the actual file and line numbers here.

## Last code change

[Link to the commit that last changed this function.]

## HW5 look-back

Example finding: The practice app added a duplicate record whenever someone clicked Save twice. I would catch this by submitting the same ID twice and checking how many records the file contains. In my project prep, I would use a real finding from my own HW5 and point to the relevant behavior in my project.