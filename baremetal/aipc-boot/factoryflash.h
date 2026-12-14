#pragma once
#include <stdint.h>

/* A factory package is three files in /factory on the SD card: nboot.bin,
 * eboot.nb0 and xip.nb0. */

enum {
    FACTORY_OK = 0,
    FACTORY_EMISSING,   /* a file of the package is not in /factory */
    FACTORY_EVERSION,   /* eboot.nb0 has no version that this code knows */
    FACTORY_ECARD,      /* a read from the card failed */
    FACTORY_ENBOOT,     /* nboot.bin is not an nboot image */
    FACTORY_EPART,      /* EBOOT does not support the NAND part */
    FACTORY_ESIZE,      /* a file is too large for its partition */
    FACTORY_EBAD,       /* the NAND has too many bad blocks */
    FACTORY_ENAND,      /* an erase or a program failed in block 0 */
    FACTORY_EVERIFY,    /* block 0, IPL or BAK does not read back as written */
};

struct factory_pkg {
    char version[16];   /* from eboot.nb0, after factory_identify() */
    int layout;         /* enum nandfw_layout */
};

/* Finds the files of the package in /factory, and reads the version from
 * eboot.nb0 into pkg->version if one is present. The card must be mounted. */
int factory_find(struct factory_pkg *pkg);

/* Reads the version from eboot.nb0 and finds the NAND part of this device in
 * the part table of eboot.nb0. */
int factory_identify(struct factory_pkg *pkg);

/* Erases the NAND and writes the package that factory_identify() loaded. It
 * cannot be cancelled. progress() gets the part done in permille. */
int factory_flash(const struct factory_pkg *pkg, void (*progress)(uint32_t permille));
