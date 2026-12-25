# Getting started with AIPC OS

Congratulations! Your device is now ready to run AIPC OS.

On the `Launch` page of the AIPC OS boot menu, you can choose between Linux, Windows CE with custom firmware (`Windows CE (CFW)`), and stock Windows CE (`Windows CE (unmodified)`).

On the `Payloads` page, you'll find other programs that come with AIPC OS, including DOOM.

Select the system or program you want to run and press Enter.

## Adjusting the boot menu settings

Go to `Settings` in the boot menu. Use the up and down arrow keys to select an option and the left and right arrow keys to change it.

![The Settings page](../images/settings.png)

- `Default entry`: The operating system to boot by default.
- `Auto boot after`: The length of the autoboot countdown, which defaults to 15 seconds.
- `Brightness`: The brightness of the screen backlight.
- `Theme`: Switch between light and dark themes.

Your settings are saved to the SD card automatically.

> [!NOTE]
> The autoboot countdown only applies when booting from the SD card with openNBOOT installed. If you enter the boot menu using HaRET or USB, it will wait for your input indefinitely.

## What's next?

- [Using Linux](linux.md): Log in for the first time, connect to a network, and set up SSH.
- [Using Windows CE](wince.md): Explore the features of the Windows CE custom firmware.
- [Running DOOM](doom.md): Play the bare-metal port of DOOM on your device.

## Updates and recovery

- [Updating AIPC OS](updating.md): Update AIPC OS on your SD card to the latest version.
- [Restoring the stock firmware](restore-wince.md): Restore a NAND backup or reinstall stock Windows CE.

## Advanced topics

- [Custom boot entries](custom-entries.md): Change Linux kernel parameters or keep multiple kernel versions on the same SD card.
- [Running other payloads](payloads.md): Add other bare-metal programs to the boot menu or learn how to write your own.
