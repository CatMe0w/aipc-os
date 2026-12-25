# Linux kernel

Linux v7.3.11 (`5e357b17c0c27529e0b1b9f1cf9abac3050b4d6f`) patches and configuration for the AIPC netbook.

## Limitations

`CONFIG_MODULES` is disabled (module tables cost about 370 KB out of 64 MB RAM). All drivers are built in, so driver changes require rebuilding `zImage`.

## Building

Run `make kernel` from the repository root (wraps `./kernel/build.sh`), producing `kernel/build/zImage` with the device tree appended.

## Working on patches

```sh
./kernel/build.sh --firmware-only

cd kernel/build
git clone --depth 1 --branch v7.3.11 --single-branch https://github.com/gregkh/linux
cd linux
git am ../../patches/*.patch

make ARCH=arm CROSS_COMPILE=arm-linux-gnueabi- aipc_defconfig
make ARCH=arm CROSS_COMPILE=arm-linux-gnueabi- -j"$(nproc)"
cat arch/arm/boot/zImage arch/arm/boot/dts/anyka/ak7802-netbook.dtb > ../zImage
```

`--firmware-only` places blobs in `kernel/build/firmware`, which must remain a sibling directory (`../firmware`) of the Linux source tree.

To re-export the patch series:

```sh
rm -f ../../patches/*.patch
git format-patch --no-numbered --zero-commit --no-signature -o ../../patches v7.3.11..HEAD
```

## License

Kernel patches are GPLv2 ([COPYING](COPYING)). Bundled Wi-Fi firmware is licensed separately ([LICENCE.atheros_firmware](LICENCE.atheros_firmware), [LICENCE.ralink-firmware.txt](LICENCE.ralink-firmware.txt)).
