#include <string.h>
#include "nandfw.h"
#include "bch.h"
#include "nand.h"

#define CHUNK_DATA  512u
#define CHUNK_RAW   528u
#define TAG_FF      0xFFFFFFFFu
#define TAG_RESERVE 0xFFFFFFFEu     /* OEM byte 0xFE: block is reserved */
#define TAG_SECTOR  0xFFFBFFFDu     /* OEM byte 0xFD: read-only, write completed */
#define TAG_CAP     0x20706143u     /* "Cap " */

#define IMG_HEADER  44u
#define BINFS_BYTES (64u << 20)
#define FAL_SPARE_BLOCKS 5u

enum { P_NBT, P_IPL, P_BAK, P_UDR, P_NK, P_DSK, P_CFG, P_END, P_COUNT };

struct part {
    char id[4];
    char name[16];
    uint32_t type;
    uint32_t launch;
    uint32_t start;
    uint32_t count;
};

static const struct part part_init[P_COUNT] = {
    { "NBT", "nboot.bin",  0x0000Fu, 0x00000000u, 0, 0 },
    { "IPL", "eboot.nb0",  0x00007u, 0x80038000u, 0, 0 },
    { "BAK", "eboot.bak",  0x00007u, 0x80038000u, 0, 0 },
    { "UDR", "nk.nb0",     0x01006u, 0x80200000u, 0, 0 },
    { "NK",  "nk.nb0",     0xB3004u, 0x80200000u, 0, 0 },
    { "DSK", "disk.img",   0xB1000u, 0xFFFFFFFFu, 0, 0 },
    { "CFG", "config.txt", 0x00003u, 0xFFFFFFFFu, 0, 0 },
    { "END", "end.txt",    0x00013u, 0xFFFFFFFFu, 0, 0 },
};

struct layout_param {
    uint32_t nk_bytes;
    uint32_t bbl_max;
    uint32_t bbl_sig;
};

static const struct layout_param params[] = {
    [NANDFW_V158] = { 100u << 20, 128u, 0u },
    [NANDFW_V18X] = { 120u << 20, 400u, 0u },
    [NANDFW_V19X] = { 120u << 20, 400u, 0x004C4242u },  /* "BBL\0" */
};

/* OOB byte 8 that the v1.58.2 flasher writes on the pages that do not take
 * it from the page address. */
#define V158_OOB8_IPL_MARK 0xC8u
#define V158_OOB8_MARK     0xF0u
#define V158_OOB8_CAP      0x98u
#define V158_OOB8_DATA     0x100u   /* page & 0xC0 */

static const struct nandfw_pkg *pkg;
static uint32_t ppb, nblocks;
static const struct nandfw_io *io;
static struct part parts[P_COUNT];
static uint32_t bad[400];         /* blocks to skip */
static uint32_t bad_count;
static uint32_t bbl[400];         /* the bad block list of the PTB */
static uint32_t bbl_count;

/* nand.c stores words. */
static uint8_t raw[NAND_PAGE_RAW] __attribute__((aligned(4)));
static uint8_t readback[NAND_PAGE_RAW] __attribute__((aligned(4)));
static uint8_t data[NAND_PAGE_DATA];
static uint8_t cap[NAND_PAGE_DATA];
static uint8_t mbr[NAND_PAGE_DATA];

static void put32(uint8_t *p, uint32_t v)
{
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
    p[2] = (uint8_t)(v >> 16);
    p[3] = (uint8_t)(v >> 24);
}

static int program(uint32_t page, const uint8_t *src, const uint32_t tag[4],
                   uint32_t oob8)
{
    for (uint32_t c = 0; c < 4u; ++c) {
        uint8_t *chunk = raw + c * CHUNK_RAW;
        uint8_t *oob = chunk + CHUNK_DATA;

        memcpy(chunk, src + c * CHUNK_DATA, CHUNK_DATA);
        put32(oob, tag[c]);
        if (pkg->layout == NANDFW_V158) {
            put32(oob + 4, 0);
            oob[8] = (uint8_t)(oob8 == V158_OOB8_DATA ? page & 0xC0u : oob8);
        } else {
            memcpy(oob + 4, chunk + 4, 5);
        }
        bch_encode(chunk, CHUNK_DATA + 9u, oob + 9);
    }
    return io->program(io->ctx, page, raw) ? NANDFW_EIO : 0;
}

/* Programs a page with no ECC, as the boot ROM reads block 0. */
static int program_plain(uint32_t page, const uint8_t *src)
{
    memcpy(raw, src, NAND_PAGE_DATA);
    memset(raw + NAND_PAGE_DATA, 0xFF, NAND_PAGE_RAW - NAND_PAGE_DATA);
    return io->program(io->ctx, page, raw) ? NANDFW_EIO : 0;
}

static int is_bad(uint32_t block)
{
    for (uint32_t i = 0; i < bad_count; ++i)
        if (bad[i] == block)
            return 1;
    return 0;
}

static int insert(uint32_t *list, uint32_t *count, uint32_t max, uint32_t block)
{
    uint32_t i = *count;

    if (i == max)
        return NANDFW_EBAD;
    while (i > 0 && list[i - 1u] > block) {
        list[i] = list[i - 1u];
        --i;
    }
    list[i] = block;
    ++*count;
    return 0;
}

/* A failed write to the marker column is ignored, because the lists already
 * hold the block. */
static int mark_bad(uint32_t block)
{
    int rc;

    if (block == 0)
        return NANDFW_EIO;
    if ((rc = insert(bad, &bad_count, sizeof(bad) / sizeof(bad[0]), block)) ||
        (rc = insert(bbl, &bbl_count, params[pkg->layout].bbl_max, block)))
        return rc;
    memset(raw, 0xFF, sizeof(raw));
    raw[0x411] = 0;
    io->program(io->ctx, block * ppb, raw);
    return 0;
}

/* ECC pages pass when each chunk has at most 4 bit flips. */
static int verify(uint32_t page, int ecc)
{
    if (io->read_page(io->ctx, page, readback))
        return NANDFW_EVERIFY;
    if (!ecc)
        return memcmp(readback, raw, NAND_PAGE_RAW) ? NANDFW_EVERIFY : 0;
    for (uint32_t c = 0; c < 4u; ++c) {
        uint32_t flips = 0;

        for (uint32_t i = c * CHUNK_RAW; i < (c + 1u) * CHUNK_RAW; ++i) {
            uint32_t x = readback[i] ^ raw[i];

            while (x) {
                flips += x & 1u;
                x >>= 1;
            }
        }
        if (flips > 4u)
            return NANDFW_EVERIFY;
    }
    return 0;
}

static int mark_reserved(uint32_t block, uint32_t oob8)
{
    static const uint32_t tag[4] = { TAG_FF, TAG_RESERVE, TAG_FF, TAG_FF };

    if (is_bad(block))
        return 0;
    memset(data, 0xFF, sizeof(data));
    if (program(block * ppb, data, tag, oob8))
        return mark_bad(block);
    return 0;
}

static int set_layout(void)
{
    uint32_t block_bytes = ppb * NAND_PAGE_DATA;
    uint32_t next = 0;

    memcpy(parts, part_init, sizeof(parts));
    parts[P_NBT].count = 2u;
    parts[P_IPL].count = (2u << 20) / block_bytes;
    parts[P_BAK].count = parts[P_IPL].count;
    parts[P_UDR].count = (256u << 10) / block_bytes ? (256u << 10) / block_bytes : 1u;
    parts[P_NK].count = params[pkg->layout].nk_bytes / block_bytes;
    parts[P_CFG].count = 3u;
    parts[P_END].count = 4u;

    for (uint32_t i = P_NBT; i <= P_NK; ++i) {
        parts[i].start = next;
        next += parts[i].count;
    }
    if (nblocks <= next + parts[P_CFG].count + parts[P_END].count)
        return NANDFW_EGEOMETRY;
    parts[P_END].start = nblocks - parts[P_END].count;
    parts[P_CFG].start = parts[P_END].start - parts[P_CFG].count;
    parts[P_DSK].start = next;
    parts[P_DSK].count = parts[P_CFG].start - next;
    return 0;
}

/* Blocks 0 and 1 are always erased. Only 1.58.x records factory bad blocks in
 * the PTB. 1.8x and 1.9x record only blocks that fail during the write. */
static int erase_all(void)
{
    int rc;

    bad_count = 0;
    bbl_count = 0;
    for (uint32_t b = 0; b < nblocks; ++b) {
        if (b > 1u && io->bad(io->ctx, b)) {
            if ((rc = insert(bad, &bad_count, sizeof(bad) / sizeof(bad[0]), b)))
                return rc;
            if (pkg->layout == NANDFW_V158 &&
                (rc = insert(bbl, &bbl_count, params[pkg->layout].bbl_max, b)))
                return rc;
            continue;
        }
        if (io->erase(io->ctx, b) && (rc = mark_bad(b)))
            return rc;
    }
    return 0;
}

/* nboot code starts at page 1. Each layout keeps its NAND parameters at
 * NBOOT_PARAM, see docs/nboot/boot-flow.md. */
#define NBOOT_CODE   0x800u
#define NBOOT_PARAM  0x864u
#define NBOOT_MAX    0x4000u
#define NF_TIMING_A  0x000F5AD1u
#define NF_TIMING_B  0x000F5C5Cu
#define FLASH_HZ     124000000u     /* ASIC clock that the vendor flasher records */

static uint8_t nboot[NBOOT_MAX];

static uint32_t get32(const uint8_t *p)
{
    return p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

static void put16(uint8_t *p, uint32_t v)
{
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
}

static void fill_nboot(void)
{
    const struct nandfw_chip *c = pkg->chip;
    uint32_t chunks = c->page_size / CHUNK_DATA;
    uint8_t *h = nboot + 0x0C;
    uint8_t *p = nboot + NBOOT_PARAM;

    h[0] = (uint8_t)chunks;
    h[1] = (uint8_t)(pkg->nboot_len / c->page_size + 1u);
    h[2] = 2;
    h[3] = (uint8_t)c->col_cycles;
    h[4] = (uint8_t)c->row_cycles;
    h[5] = 0;
    h[6] = 0x30;
    h[7] = 0;
    put32(h + 8, NF_TIMING_A);
    put32(h + 12, NF_TIMING_B);
    put16(h + 16, 5);
    put16(h + 18, 5);

    if (pkg->layout == NANDFW_V158) {
        memcpy(p, c->record, sizeof(c->record));
        put32(p + 0x18, NF_TIMING_A);
        put32(p + 0x1C, NF_TIMING_B);
        put32(p + 0x20, 0);
        return;
    }

    static const uint32_t ecc0[] = { 4u, 4u, 7u };  /* errors, tag bytes, parity bytes */
    uint32_t v[23] = {
        1u, chunks, c->page_size, ecc0[1] * chunks, c->pages_per_block,
        c->plane_blocks, c->blocks / c->plane_blocks, c->blocks,
        c->row_cycles, c->col_cycles, 0, 0xFFu, c->id, 0xFFFFFFFFu, 1u,
        FLASH_HZ, NF_TIMING_A, NF_TIMING_B, 0, ecc0[0], c->spare / chunks,
        ecc0[1], ecc0[2],
    };
    for (uint32_t i = 0; i < 23u; ++i)
        put32(p + 4u * i, v[i]);
}

/* Page 0 holds only the first 512 bytes, which the boot ROM reads. */
static int write_nbt(void)
{
    uint32_t pages = (pkg->nboot_len - NBOOT_CODE + NAND_PAGE_DATA - 1u) / NAND_PAGE_DATA;
    int rc;

    memcpy(nboot, pkg->nboot, pkg->nboot_len);
    fill_nboot();

    memset(data, 0xFF, sizeof(data));
    memcpy(data, nboot, CHUNK_DATA);
    if ((rc = program_plain(0, data)) || (rc = verify(0, 0)))
        return rc;
    for (uint32_t k = 0; k < pages; ++k) {
        uint32_t off = NBOOT_CODE + k * NAND_PAGE_DATA;
        uint32_t n = pkg->nboot_len - off < NAND_PAGE_DATA ? pkg->nboot_len - off : NAND_PAGE_DATA;

        memset(data, 0xFF, sizeof(data));
        memcpy(data, nboot + off, n);
        if ((rc = program_plain(1u + k, data)) || (rc = verify(1u + k, 0)))
            return rc;
    }
    return mark_reserved(1, V158_OOB8_MARK);
}

static int write_eboot(const struct part *p)
{
    static const uint32_t tag[4] = { TAG_FF, TAG_RESERVE, TAG_FF, TAG_FF };
    uint32_t total = IMG_HEADER + pkg->eboot_len;
    uint32_t pages = (total + NAND_PAGE_DATA - 1u) / NAND_PAGE_DATA;
    uint32_t done = 0;
    int rc;

    for (uint32_t b = p->start; b < p->start + p->count; ++b) {
        uint32_t first = done;

        if (is_bad(b))
            continue;
        if (done == pages) {
            if ((rc = mark_reserved(b, V158_OOB8_IPL_MARK)))
                return rc;
            continue;
        }
        for (uint32_t k = 0; k < ppb && done < pages; ++k, ++done) {
            uint32_t off = done * NAND_PAGE_DATA;
            uint32_t pos = 0;

            memset(data, 0xFF, sizeof(data));
            if (done == 0) {
                memset(data, 0, IMG_HEADER);
                memcpy(data, "IMG", 4);
                memcpy(data + 4, p->id, 4);
                memcpy(data + 8, p->name, 16);
                put32(data + 0x1C, pkg->eboot_len);
                put32(data + 0x20, p->launch);
                pos = IMG_HEADER;
            } else {
                off -= IMG_HEADER;
            }
            uint32_t n = NAND_PAGE_DATA - pos;
            if (off + n > pkg->eboot_len)
                n = pkg->eboot_len - off;
            if (io->read(io->ctx, NANDFW_EBOOT, off, data + pos, n))
                return NANDFW_EIO;
            if (program(b * ppb + k, data, tag, V158_OOB8_DATA)) {
                if ((rc = mark_bad(b)))
                    return rc;
                done = first;
                break;
            }
            if ((rc = verify(b * ppb + k, 1)))
                return rc;
        }
    }
    return done == pages ? 0 : NANDFW_EBAD;
}

static void mbr_entry(uint8_t *e, uint32_t boot, uint32_t type, uint32_t lba,
                      uint32_t count, uint32_t spb)
{
    uint32_t track = parts[P_NK].count * spb;
    uint32_t addr[2] = { lba, lba + count - 1u };

    e[0] = (uint8_t)boot;
    e[4] = (uint8_t)type;
    for (uint32_t i = 0; i < 2u; ++i) {
        uint32_t cyl = addr[i] / track;
        uint32_t rem = addr[i] % track;
        uint8_t *chs = e + 1 + 4u * i;

        chs[0] = (uint8_t)(rem / spb);
        chs[1] = (uint8_t)(((rem % spb) + 1u) & 0x3Fu) | (uint8_t)((cyl & 0x300u) >> 2);
        chs[2] = (uint8_t)cyl;
    }
    put32(e + 8, lba);
    put32(e + 12, count);
}

/* The FAT size counts the bad blocks of the NK partition at the start of the
 * write, as the vendor flasher does when it creates the partition. */
static int build_mbr(uint32_t spb)
{
    uint32_t usable = parts[P_NK].count;
    uint32_t binfs = BINFS_BYTES / NAND_PAGE_DATA;
    uint32_t need = 1u + binfs + FAL_SPARE_BLOCKS * spb;

    for (uint32_t i = 0; i < bad_count; ++i)
        if (bad[i] >= parts[P_NK].start && bad[i] < parts[P_NK].start + parts[P_NK].count)
            --usable;
    if (usable * spb <= need)
        return NANDFW_EBAD;

    memset(mbr, 0xFF, sizeof(mbr));
    mbr[0] = 0xE9;
    mbr[1] = 0xFD;
    mbr[2] = 0xFF;
    memset(mbr + 0x1BE, 0, 64);
    mbr_entry(mbr + 0x1BE, 0x03, 0x21, 1, binfs, spb);
    mbr_entry(mbr + 0x1CE, 0x00, 0x04, 1 + binfs, usable * spb - need, spb);
    mbr[0x1FE] = 0x55;
    mbr[0x1FF] = 0xAA;
    return 0;
}

/* One 0xFF sector follows xip.nb0, and the last page of each block holds the
 * Cap page. */
static int write_nk(void)
{
    static const uint32_t cap_tag[4] = { TAG_CAP, TAG_FF, TAG_FF, TAG_FF };
    uint32_t spb = ppb - 1u;
    uint32_t xip_sectors = (pkg->xip_len + NAND_PAGE_DATA - 1u) / NAND_PAGE_DATA;
    uint32_t total = xip_sectors + 2u;
    uint32_t s = 0;
    int rc;

    if ((rc = build_mbr(spb)))
        return rc;

    for (uint32_t b = parts[P_NK].start; s < total; ++b) {
        uint32_t first = s;
        int failed = 0;

        if (b == parts[P_NK].start + parts[P_NK].count)
            return NANDFW_EBAD;
        if (is_bad(b))
            continue;
        memset(cap, 0xFF, sizeof(cap));
        for (uint32_t k = 0; k < spb && !failed; ++k, ++s) {
            uint32_t tag[4] = { TAG_FF, TAG_FF, TAG_FF, TAG_FF };

            memset(data, 0xFF, sizeof(data));
            if (s == 0) {
                memcpy(data, mbr, sizeof(mbr));
            } else if (s <= xip_sectors) {
                uint32_t off = (s - 1u) * NAND_PAGE_DATA;
                uint32_t n = pkg->xip_len - off < NAND_PAGE_DATA ? pkg->xip_len - off : NAND_PAGE_DATA;

                if (io->read(io->ctx, NANDFW_XIP, off, data, n))
                    return NANDFW_EIO;
            }
            if (s < total) {
                tag[0] = s;
                tag[1] = TAG_SECTOR;
            }
            for (uint32_t c = 0; c < 4u; ++c)
                put32(cap + 16u * k + 4u * c, tag[c]);
            failed = program(b * ppb + k, data, tag, V158_OOB8_DATA);
        }
        if (!failed)
            failed = program(b * ppb + spb, cap, cap_tag, V158_OOB8_CAP);
        if (failed) {
            if ((rc = mark_bad(b)))
                return rc;
            s = first;
        }
    }
    return 0;
}

static uint32_t bbl_index(uint32_t block)
{
    uint32_t i = 0;

    while (i < bbl_count && bbl[i] < block)
        ++i;
    return i;
}

static void build_ptb(uint32_t page, uint32_t change_count, int final)
{
    const struct layout_param *lp = &params[pkg->layout];
    uint8_t *e = data + 0x34u + 4u * lp->bbl_max;

    memset(data, 0xFF, sizeof(data));
    memcpy(data, "PTB\0" "01\0\0", 8);
    put32(data + 0x08, page);
    put32(data + 0x0C, change_count);
    put32(data + 0x10, 0x0B00A8C0u);   /* 192.168.0.11 */
    put32(data + 0x14, 0x00FFFFFFu);
    memset(data + 0x18, 0, 0x2C - 0x18);
    put32(data + 0x24, 4u);             /* default boot: NK */

    memset(data + 0x2C, 0, 8u + 4u * lp->bbl_max);
    put32(data + 0x2C, lp->bbl_sig);
    for (uint32_t i = 0; i < bbl_count; ++i)
        put32(data + 0x30 + 4u * i, bbl[i]);
    put32(data + 0x30 + 4u * lp->bbl_max, bbl_count);

    for (uint32_t i = 0; i < P_COUNT; ++i, e += 0x30) {
        const struct part *p = &parts[i];
        uint32_t first = bbl_index(p->start);

        memset(e, 0, 0x30);
        memcpy(e, p->id, 4);
        memcpy(e + 4, p->name, 16);
        put32(e + 0x18, p->type);
        put32(e + 0x1C, p->start);
        put32(e + 0x20, p->count);
        put32(e + 0x24, p->launch);
        if (!final)
            continue;
        if (first >= bbl_count) {
            put32(e + 0x28, 0xFFFFu);
        } else {
            put32(e + 0x28, first);
            put32(e + 0x2C, bbl_index(p->start + p->count) - first);
        }
    }
}

/* If the PTB block fails, the next lower CFG block must be erased again,
 * because the loop above wrote a reserved marker to it. */
static int write_reserved(void)
{
    static const uint32_t tag[4] = { TAG_FF, TAG_RESERVE, TAG_FF, TAG_FF };
    const struct part *cfg = &parts[P_CFG];
    uint32_t ptb = cfg->start + cfg->count;
    int rc;

    do {
        if (ptb == cfg->start)
            return NANDFW_EBAD;
        --ptb;
    } while (is_bad(ptb));

    for (uint32_t i = P_UDR; i < P_COUNT; ++i) {
        const struct part *p = &parts[i];

        if (i == P_NK || i == P_DSK)
            continue;
        for (uint32_t b = p->start; b < p->start + p->count; ++b)
            if (b != ptb && (rc = mark_reserved(b, V158_OOB8_MARK)))
                return rc;
    }

    for (;;) {
        uint32_t k;

        for (k = 0; k < 2u; ++k) {
            uint32_t page = ptb * ppb + k;

            build_ptb(page, k + 1u, k == 1u);
            if (program(page, data, tag, V158_OOB8_DATA))
                break;
        }
        if (k == 2u)
            return 0;
        if ((rc = mark_bad(ptb)))
            return rc;
        for (;;) {
            if (ptb == cfg->start)
                return NANDFW_EBAD;
            --ptb;
            if (is_bad(ptb))
                continue;
            if (!io->erase(io->ctx, ptb))
                break;
            if ((rc = mark_bad(ptb)))
                return rc;
        }
    }
}

static int check_sizes(void)
{
    uint32_t block_bytes = ppb * NAND_PAGE_DATA;
    uint32_t xip_sectors = (pkg->xip_len + NAND_PAGE_DATA - 1u) / NAND_PAGE_DATA;

    if (pkg->nboot_len <= NBOOT_PARAM + 0x5Cu || pkg->nboot_len > NBOOT_MAX ||
        IMG_HEADER + pkg->eboot_len > parts[P_IPL].count * block_bytes ||
        xip_sectors + 1u > BINFS_BYTES / NAND_PAGE_DATA)
        return NANDFW_ESIZE;
    return 0;
}

int nandfw_write(const struct nandfw_pkg *p, const struct nandfw_io *callbacks)
{
    int rc;

    pkg = p;
    io = callbacks;
    ppb = pkg->chip->pages_per_block;
    nblocks = pkg->chip->blocks;
    if (pkg->chip->page_size != NAND_PAGE_DATA || ppb < 32u || ppb > 128u)
        return NANDFW_EGEOMETRY;
    if ((rc = set_layout()) || (rc = check_sizes()) || (rc = erase_all()) ||
        (rc = write_nbt()) ||
        (rc = write_eboot(&parts[P_IPL])) || (rc = write_eboot(&parts[P_BAK])) ||
        (rc = write_nk()) || (rc = write_reserved()))
        return rc;
    return 0;
}

/* Each record is 36 bytes, and the trailing name pointer is unused. */
int nandfw_find_chip(const uint8_t *eboot, uint32_t len, uint32_t id,
                     struct nandfw_chip *c)
{
    for (uint32_t off = 0; off + 36u <= len; off += 4u) {
        const uint8_t *r = eboot + off;

        if (get32(r) != id)
            continue;
        c->id = id;
        c->page_size = r[4] | (uint32_t)r[5] << 8;
        c->pages_per_block = r[6] | (uint32_t)r[7] << 8;
        c->blocks = r[8] | (uint32_t)r[9] << 8;
        c->plane_blocks = r[12] | (uint32_t)r[13] << 8;
        c->spare = r[14];
        c->col_cycles = r[15];
        c->row_cycles = r[17];
        c->flag = get32(r + 20);
        if (c->page_size != NAND_PAGE_DATA || c->pages_per_block < 32u ||
            c->pages_per_block > 128u || (c->pages_per_block & (c->pages_per_block - 1u)) ||
            !c->blocks || !c->plane_blocks || c->blocks % c->plane_blocks ||
            c->col_cycles < 1u || c->col_cycles > 3u ||
            c->row_cycles < 2u || c->row_cycles > 3u)
            continue;
        if ((c->flag >> 4) & 0xFu)
            return NANDFW_ECHIP;    /* 8-bit ECC: another page layout */
        memcpy(c->record, r, sizeof(c->record));
        return 0;
    }
    return NANDFW_ECHIP;
}
