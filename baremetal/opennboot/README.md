# openNBOOT

Drop-in replacement for stock nboot in NAND block 0. When an SD card is present, openNBOOT loads `BOOT.BIN` (typically [aipc-boot](../aipc-boot/)) to `0x33000000`. Without a card, it boots stock Windows CE from NAND.

Build from the repository root with `make` (requires `arm-none-eabi-gcc` and a host C compiler for the unit tests).

- DDR memory map and log window (`0x301F0000`): [baremetal/README.md](../README.md)
- Host installer: [tools/opennboot](../../tools/opennboot/)
- Standalone SD boot test payload: [test/bootbin](test/bootbin/README.md)
