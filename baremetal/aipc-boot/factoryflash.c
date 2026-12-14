#include <string.h>
#include "bch.h"
#include "block0.h"
#include "ff.h"
#include "log.h"
#include "nand.h"
#include "nandbackup.h"
#include "nandfw.h"
#include "factoryflash.h"
#include "storage.h"
#include "sysinfo.h"

#define DIR_PATH    "/factory"
#define NBOOT_NAME  "nboot.bin"
#define EBOOT_NAME  "eboot.nb0"
#define XIP_NAME    "xip.nb0"

#define EBOOT_BUF   ((uint8_t *)(uintptr_t)0x31000000u)
#define EBOOT_MAX   0x00200000u
#define EBOOT_SCAN  16384u
#define NBOOT_BUF   ((uint8_t *)(uintptr_t)0x31200000u)
#define NBOOT_MAX   0x00004000u
/* NAND and the card share pins, so xip.nb0 comes in chunks between NAND
 * writes. */
#define XIP_BUF     ((uint8_t *)(uintptr_t)0x31400000u)
#define XIP_CHUNK   0x01000000u

static uint32_t eboot_len, nboot_len;
static struct nandfw_chip chip;

static struct {
    FIL f;
    uint32_t size;
    uint32_t chunk_off, chunk_len;
    int card_error;
    uint32_t done, total;
    void (*progress)(uint32_t);
} s;

static int has_file(const char *name)
{
    char path[48];
    FILINFO info;

    strcpy(path, DIR_PATH "/");
    strcat(path, name);
    return f_stat(path, &info) == FR_OK && !(info.fattrib & AM_DIR);
}

static int load(const char *name, void *dst, uint32_t max, uint32_t *size)
{
    char path[48];

    strcpy(path, DIR_PATH "/");
    strcat(path, name);
    return storage_load(path, dst, max, size) ? FACTORY_ECARD : FACTORY_OK;
}

int factory_find(struct factory_pkg *pkg)
{
    FIL f;

    pkg->version[0] = 0;
    pkg->layout = -1;
    if (!has_file(NBOOT_NAME) || !has_file(EBOOT_NAME) || !has_file(XIP_NAME))
        return FACTORY_EMISSING;
    if (f_open(&f, DIR_PATH "/" EBOOT_NAME, FA_READ) == FR_OK) {
        FSIZE_t sz = f_size(&f);
        uint32_t n = sz < EBOOT_SCAN ? (uint32_t)sz : EBOOT_SCAN;

        if (n && !storage_read(&f, EBOOT_BUF, n))
            sysinfo_parse_version(EBOOT_BUF, n, pkg->version,
                                  sizeof(pkg->version));
        f_close(&f);
    }
    return FACTORY_OK;
}

static int layout_of(const char *version)
{
    if (!strncmp(version, "1.58", 4))
        return NANDFW_V158;
    if (!strncmp(version, "1.8", 3))
        return NANDFW_V18X;
    if (!strncmp(version, "1.9", 3))
        return NANDFW_V19X;
    return -1;
}

int factory_identify(struct factory_pkg *pkg)
{
    uint32_t id;
    int rc;

    if ((rc = load(EBOOT_NAME, EBOOT_BUF, EBOOT_MAX, &eboot_len)) ||
        (rc = load(NBOOT_NAME, NBOOT_BUF, NBOOT_MAX, &nboot_len)))
        return rc;
    if (sysinfo_parse_version(EBOOT_BUF, eboot_len, pkg->version, sizeof(pkg->version)) ||
        (pkg->layout = layout_of(pkg->version)) < 0)
        return FACTORY_EVERSION;
    if (nboot_len < 2u * NAND_PAGE_DATA || block0_check(NBOOT_BUF))
        return FACTORY_ENBOOT;

    nandtool_nand_select();
    rc = nand_read_id(&id);
    if (nandtool_card_select())
        return FACTORY_ECARD;
    if (rc || nandfw_find_chip(EBOOT_BUF, eboot_len, id, &chip)) {
        log_puts("factoryflash: EBOOT does not support NAND ");
        log_hex32(id);
        log_putc('\n');
        return FACTORY_EPART;
    }
    return FACTORY_OK;
}

static void step(void)
{
    uint32_t permille = ++s.done * 1000u / s.total;

    if (permille > 999u)
        permille = 999u;
    if (s.progress && s.done % 64u == 0)
        s.progress(permille);
}

static int cb_bad(void *ctx, uint32_t block)
{
    return nand_block_bad(block * chip.pages_per_block);
}

static int cb_erase(void *ctx, uint32_t block)
{
    uint32_t status;
    int rc = nand_erase_block(block * chip.pages_per_block, &status);

    step();
    if (rc) {
        log_puts("factoryflash: erase failed at block ");
        log_dec(block);
        log_rc(rc);
    }
    return rc;
}

static int cb_program(void *ctx, uint32_t page, const uint8_t *raw)
{
    uint32_t status;
    int rc = nand_program_page(page, raw, NAND_PAGE_RAW, &status);

    step();
    if (rc) {
        log_puts("factoryflash: program failed at page ");
        log_dec(page);
        log_rc(rc);
    }
    return rc;
}

static int cb_read_page(void *ctx, uint32_t page, uint8_t *raw)
{
    return nand_read_page_raw(page, raw);
}

/* xip.nb0 is read in order, so a miss loads the next chunk. A block that
 * fails restarts at an earlier offset, and that loads the chunk again. */
static int cb_read(void *ctx, enum nandfw_file file, uint32_t off, void *dst,
                   uint32_t len)
{
    if (file == NANDFW_EBOOT) {
        memcpy(dst, EBOOT_BUF + off, len);
        return 0;
    }
    if (off < s.chunk_off || off + len > s.chunk_off + s.chunk_len) {
        s.chunk_off = off;
        s.chunk_len = s.size - off < XIP_CHUNK ? s.size - off : XIP_CHUNK;
        if (nandtool_card_select() || f_lseek(&s.f, off) != FR_OK ||
            storage_read(&s.f, XIP_BUF, s.chunk_len)) {
            s.card_error = 1;
            return -1;
        }
        nandtool_nand_select();
    }
    memcpy(dst, XIP_BUF + (off - s.chunk_off), len);
    return 0;
}

int factory_flash(const struct factory_pkg *pkg, void (*progress)(uint32_t permille))
{
    struct nandfw_pkg fw = {
        .layout = (enum nandfw_layout)pkg->layout,
        .chip = &chip,
        .nboot = NBOOT_BUF,
        .nboot_len = nboot_len,
        .eboot_len = eboot_len,
    };
    static const struct nandfw_io io = { 0, cb_bad, cb_erase, cb_program, cb_read_page, cb_read };
    int rc;

    memset(&s, 0, sizeof(s));
    if (f_open(&s.f, DIR_PATH "/" XIP_NAME, FA_READ) != FR_OK)
        return FACTORY_ECARD;
    s.size = (uint32_t)f_size(&s.f);
    fw.xip_len = s.size;
    s.progress = progress;
    s.total = chip.blocks + s.size / (NAND_PAGE_DATA - NAND_PAGE_DATA / chip.pages_per_block) +
              2u * (eboot_len / NAND_PAGE_DATA) + 64u;

    bch_init();
    nandtool_nand_select();
    rc = nandfw_write(&fw, &io);
    nandtool_nand_select();
    sysinfo_read();
    if (nandtool_card_select()) {
        s.card_error = 1;
        if (!rc)
            rc = NANDFW_EIO;
    }
    f_close(&s.f);

    switch (rc) {
    case 0:
        progress(1000);
        return FACTORY_OK;
    case NANDFW_EGEOMETRY:
        return FACTORY_EPART;
    case NANDFW_ESIZE:
        return FACTORY_ESIZE;
    case NANDFW_EBAD:
        return FACTORY_EBAD;
    case NANDFW_EVERIFY:
        return FACTORY_EVERIFY;
    default:
        return s.card_error ? FACTORY_ECARD : FACTORY_ENAND;
    }
}
