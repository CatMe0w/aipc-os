#pragma once
#include <stdint.h>

/* Writes a WinCE firmware package to NAND in the layout of the vendor
 * flasher. No MMIO: the caller supplies erase, program and the reads of the
 * package files, so a host can build a full NAND image with it. */

enum nandfw_layout {
    NANDFW_V158,    /* firmware v1.58.2 */
    NANDFW_V18X,    /* firmware v1.8x */
    NANDFW_V19X,    /* firmware v1.9x (writes "BBL\0" in the PTB) */
};

enum nandfw_file {
    NANDFW_EBOOT,
    NANDFW_XIP,
};

enum {
    NANDFW_EGEOMETRY = -40, /* the layout does not fit the chip */
    NANDFW_EBAD      = -41, /* too many bad blocks */
    NANDFW_ESIZE     = -42, /* a file does not fit its partition */
    NANDFW_EIO       = -43, /* a callback failed */
    NANDFW_ECHIP     = -44, /* EBOOT does not support the NAND part */
    NANDFW_EVERIFY   = -45, /* block 0, IPL or BAK does not read back as written */
};

/* A record of the NAND part table in EBOOT */
struct nandfw_chip {
    uint8_t record[32];         /* without the name pointer */
    uint32_t id;
    uint32_t page_size;
    uint32_t pages_per_block;
    uint32_t blocks;
    uint32_t plane_blocks;
    uint32_t spare;
    uint32_t col_cycles;
    uint32_t row_cycles;
    uint32_t flag;
};

struct nandfw_io {
    void *ctx;
    int (*bad)(void *ctx, uint32_t block);
    int (*erase)(void *ctx, uint32_t block);
    /* raw holds NAND_PAGE_RAW bytes, with the ECC parity in place */
    int (*program)(void *ctx, uint32_t page, const uint8_t *raw);
    /* raw gets NAND_PAGE_RAW bytes, with no ECC */
    int (*read_page)(void *ctx, uint32_t page, uint8_t *raw);
    int (*read)(void *ctx, enum nandfw_file file, uint32_t offset, void *dst,
                uint32_t len);
};

struct nandfw_pkg {
    enum nandfw_layout layout;
    const struct nandfw_chip *chip;
    const uint8_t *nboot;       /* nboot file: header page, then the code */
    uint32_t nboot_len;
    uint32_t eboot_len;
    uint32_t xip_len;
};

/* Finds the record of NAND part id in an EBOOT image. */
int nandfw_find_chip(const uint8_t *eboot, uint32_t len, uint32_t id,
                     struct nandfw_chip *chip);

/* Erases every good block and writes the package. Call bch_init() first.
 * NANDFW_EGEOMETRY and NANDFW_ESIZE return before the first erase. As in the
 * vendor flasher, a block that fails an erase or a program is marked bad and
 * skipped, and a failed read-back of block 0, IPL or BAK stops the write. */
int nandfw_write(const struct nandfw_pkg *pkg, const struct nandfw_io *io);
