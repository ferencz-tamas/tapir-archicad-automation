# Script Manager: filter the Scripts tab by Source

## Problem

The Scripts tab of the Tapir Script Manager lists every script in the Tapir Palette together: built-in scripts, installed marketplace scripts, my own scripts, and scripts from added folders or repositories. Right now I can only narrow the list by category and by search text. Each script's Source shows only in its details pane. Once I have a few dozen scripts, I can't easily see only my own scripts or only the marketplace ones.

## Proposal

Add a **Source** filter to the Scripts tab, next to the category filter. It works alongside category and search:

- **All sources** (default)
- **Built-in**
- **Marketplace**
- **My scripts**
- one entry for each added folder or repository, using the name already shown as its Source

## Details

- The values come from the existing `LocalScript::source` field (`archicad-addon/Sources/LocalScripts.hpp`), so no new data is needed.
- The filter applies together with category and search. The category list (and its counts, if any) should show only categories that still have scripts after the Source filter.
- Narrow (single-column) layout: show it as a pop-up, like `categoryPopUp`.
- Remember the selected source while the window is open. Keeping it across sessions would be nice too.
- Optional: a Source column in the script list, sortable, so the filter isn't the only place the source appears.

## Why

- Lets me find and maintain my own scripts quickly.
- Makes it easy to review which marketplace scripts are installed.
- Fits the existing three-column layout: one more filter, no new concepts.
