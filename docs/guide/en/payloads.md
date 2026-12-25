# Running other payloads

In addition to Linux and Windows CE, AIPC OS can run bare-metal programs directly. In the boot menu, these are called _payloads_.

These programs take control of the hardware directly and run without an operating system. The port of [DOOM](doom.md) that comes with AIPC OS is one example.

## Adding payloads

The AIPC OS boot menu automatically lists the files in the `aipc-boot/payloads` directory on the `AIPCBOOT` partition of your SD card. You don't need to create boot entries for them.

By default, you'll find two programs in this directory:

- `doom.elf`: A bare-metal port of DOOM.
- `gdbstub.elf`: A debugging tool that lets you connect to your device over USB using GDB. Intended primarily for developers.

If you have another bare-metal program built for the AIPC, all you need to do is copy it into this directory.

## Running a payload

On the `Payloads` page of the AIPC OS boot menu, select the program you want to run and press Enter.

## Returning to the boot menu

While a bare-metal program is running, it has full control of the device. How you exit depends on the program itself.

For example, selecting `Quit Game` in DOOM automatically takes you back to the AIPC OS boot menu.

If a program doesn't provide a way to exit, make sure no reads or writes are in progress, then turn your device off and back on.

## Writing your own payloads

If you'd like to write your own programs for the AIPC, the existing bare-metal programs in the AIPC OS project are a good place to start.

- [DOOM](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/doom): See how to draw graphics, read keyboard input, and keep track of time on the AIPC.
- [gdbstub](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/gdbstub): Communicate with GDB running on another computer over USB.
- [Bare-metal library](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/lib): Hardware drivers and common routines shared by several bare-metal programs in AIPC OS.

For details on the memory layout, how payloads are loaded, and the conventions for returning to the boot menu, see the [developer documentation](https://github.com/CatMe0w/aipc-os/tree/master/baremetal/aipc-boot#payload-abi).
