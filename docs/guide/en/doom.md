# Running DOOM

AIPC OS comes with a bare-metal port of DOOM. It runs directly on your device's hardware, without booting Linux or Windows CE.

The SD card image includes the shareware version of DOOM, which lets you play the first episode, *Knee-Deep in the Dead*, for free.

::: details What is bare-metal DOOM?

Normally, you'd expect a computer to need an operating system to run a game.

This port of DOOM takes control of the AIPC's hardware directly, handling the display, keyboard input, and timing on its own. There's no operating system running underneath it.

This port is based on [doomgeneric](https://github.com/ozkl/doomgeneric).

:::

## Starting the game

On the `Payloads` page of the AIPC OS boot menu, select `doom.elf` and press Enter to start the game.

> [!NOTE]
> Bare-metal DOOM currently has no filesystem support, so you can't save your progress.

## Controls

| Action | Key |
| --- | --- |
| Move forward and backward | ↑ ↓ |
| Turn left and right | ← → |
| Fire | Left or right Ctrl |
| Open doors and interact | Space |
| Run | Hold Shift |
| Strafe left and right | Hold Alt and press ← or → |
| Switch weapons | 1 through 7 |
| Toggle the automap | Tab |
| Open the menu and pause | Esc |

## Quitting the game

Press Esc to open the game menu, select `Quit Game`, and press Y to confirm.

When you quit, your device will automatically return to the AIPC OS boot menu.
