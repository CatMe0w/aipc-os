# HaRET

Build recipe and boot script for HaRET, which loads [aipc-boot](../../baremetal/aipc-boot/README.md) (`BOOT.BIN`) from stock Windows CE.

Pinned upstream commit: `ef3a2d0b0791cd733627ebf3c2d1e5232527764b`. Toolchain: cegcc release `2026-04-14-154823` from [Brain Hackers](https://github.com/brain-hackers/cegcc-build).

## Building

`make sdcard` builds HaRET automatically. To build it standalone on Linux (`x86_64` or `aarch64`):

```sh
./sdcard/haret/build.sh
```

Requires `curl`, `file`, `make`, `patch`, `python3`, `sha256sum`, `tar`, and `unzip`. Set `BUILD_DIR` to change the output directory, or `CEGCC_ARCH` (`x86_64` or `aarch64`) to override host detection. Produces `sdcard/build/haret/dist/haret.exe`.

## Patches

`patches/` adapts the 2011 HaRET codebase to GCC 9 and binutils 2.34:

| Patch | Reason | Consequence if omitted |
| --- | --- | --- |
| 0001 | cegcc 9 omits the Win32 `min()` declaration | Build fails |
| 0002 | GCC 9 dropped `-march=armv5` | Build fails |
| 0003 | binutils 2.34 emits negative section offsets rejected by `checkrelocs` | Build fails |
| 0004 | GCC 9 jump table places absolute addresses in the relocated preloader | Build fails |
| 0005 | GCC 9 emits sized `operator delete`, adding an import of `libstdc++-6.dll` | Fails to launch on device (missing DLL) |
| 0006 | Default PE linker script collects `*(.text.*)` before `haret.lds` groups them | Runs, fails to boot Linux |

To edit and re-export the series from `sdcard/build/haret/`:

```sh
mkdir -p work && tar -xzf download/haret-*.tar.gz -C work --strip-components=1
cd work
git init -q . && git add -A && git commit -qm upstream && git tag upstream
git am ../../../haret/patches/v1-*.patch

rm -f ../../../haret/patches/v1-*.patch
git format-patch -v1 --zero-commit --no-signature -o ../../../haret/patches upstream..HEAD
```

## Versioning

`HARET_VERSION` in `sources.lock` sets the startup and `haretlog.txt` version string. Increment its trailing serial number whenever `patches/` or the upstream commit changes. It is versioned independently of AIPC OS releases.

## License

GPLv2 ([COPYING](COPYING)).
