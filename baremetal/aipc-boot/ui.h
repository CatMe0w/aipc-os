#pragma once

/* Builds the menu and runs it. Never returns: a failed boot attempt shows
 * the reason and goes back to the menu. With start_autoboot set, the
 * autoboot countdown starts if a card is ready. */
void ui_run(int start_autoboot);
