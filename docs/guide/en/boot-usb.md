# Booting over USB

Even if your device no longer boots into Windows CE or the screen stays blank at power-on, you may still be able to bring it back to life with AIPC OS.

The AK7802 has a built-in bootloader (BootROM) that can load and run programs from another computer over USB. It doesn't rely on any data stored in the NAND. As long as the hardware is still working, you can boot your device over USB even if the original bootloader is damaged.

## What you need

- An SD card with the AIPC OS image already written to it
- A computer running Windows or Linux
- A USB-A to USB-A male-to-male data cable
- A pair of metal tweezers or a piece of wire to short two holes on the motherboard
- [uv](https://docs.astral.sh/uv/getting-started/installation/) installed on your computer

Due to a compatibility issue with the AK7802's USB boot mode, macOS can't properly recognize the device.

> [!NOTE]
> If your computer only has USB-C ports, use a hub or an adapter with a USB-A port to connect your device.
>
> Due to the way USB-C works, your computer won't recognize your device if you connect it directly using a standard USB-A to USB-C phone cable.

## Setting up your computer

You'll need to do a little preparation the first time you boot over USB. If you've already done this on the same computer, you can skip this section.

### Windows

Download and run [Zadig](https://zadig.akeo.ie/), then select `Options` > `List All Devices` from the menu bar.

Leave Zadig open for now. You'll install the driver once you've connected your device.

### Linux

1. Create a file named `/etc/udev/rules.d/99-ak7802.rules` with the following contents:

   ```udev
   SUBSYSTEM=="usb", ATTRS{idVendor}=="0471", ATTRS{idProduct}=="0666", MODE="0666", TAG+="uaccess"
   ```

2. Reload the udev rules:

   ```sh
   sudo udevadm control --reload-rules
   ```

## Entering USB boot mode

1. Insert the SD card you prepared earlier into your device.
2. Turn off your device and unplug the power adapter.
3. Open the battery cover on the underside of the device and remove the battery, if present.
4. Near the center of the battery compartment, look for two metal-ringed holes labeled `DL_JUMP` on the exposed part of the motherboard.

   ![Location of DL_JUMP in the battery compartment](../images/dl-jump.webp)

   ![Close-up of the DL_JUMP holes](../images/dl-jump-closeup.webp)

5. Short the two holes by touching the metal of both at once with a pair of metal tweezers or a piece of wire.
6. While keeping the holes shorted, plug one end of the USB cable into the USB port on the **back** of your device and the other end into your computer.
7. Once your computer detects a new USB device, you can remove the tweezers or wire.

> [!WARNING]
> Make sure you use the USB port on the back of your device. Do not use either of the two USB ports on the right side.

Your device is now powered over USB. There's no need to connect the power adapter. Leave the USB cable connected.

## Installing the driver (Windows only)

If you're using Linux or have already installed the driver on this computer, you can skip this section.

1. In Zadig, find the device with the USB ID `0471 0666` in the drop-down list.
2. Double-check the USB ID, then select `WinUSB` on the right.
3. Click `Install Driver` (or `Replace Driver`) and wait for the installation to finish.

## Entering the AIPC OS boot menu

Open a terminal on your computer and run:

```sh
uvx opennboot run
```

This command loads openNBOOT into your device's memory over USB and runs it without modifying any data on the NAND. openNBOOT is a replacement bootloader developed by the AIPC OS project.

When you see `openNBOOT started.` in the terminal, your device should enter the **AIPC OS boot menu** shortly afterward.

![The AIPC OS boot menu](../images/launch.png)

## Next steps

Once you're in the AIPC OS boot menu, continue to [Backing up the NAND](backup-nand.md).
