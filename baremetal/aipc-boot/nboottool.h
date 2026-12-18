#pragma once
#include <stdint.h>

enum {
    NBOOTTOOL_OK = 0,
    NBOOTTOOL_ENAND,        /* block 0 could not be read */
    NBOOTTOOL_EBLOCK0,      /* block0.c rejects the block or the image */
    NBOOTTOOL_ECARD,
    NBOOTTOOL_ENOBACKUP,    /* /backup has no valid stock bootloader backup */
    NBOOTTOOL_EAMBIGUOUS,   /* /backup has two candidates with different contents */
    NBOOTTOOL_EWRITE,       /* the write failed. Block 0 is as it was before */
    NBOOTTOOL_EROLLBACK,    /* the write failed, and block 0 is not valid */
};

struct nboot_restore_check {
    int checksum_ok;        /* contents match the checksum in a standard name */
    int name_ok;            /* the file name contains the checksum */
    int device_ok;          /* NAND ID and header page match this device */
};

/* The card must be mounted for all of these. Only nboot_write() changes NAND.
 *
 * A prepare function reads block 0 and makes the image that nboot_write()
 * writes. nboot_prepare_install() takes the openNBOOT in this aipc-boot.
 * nboot_prepare_restore() picks a stock bootloader backup in /backup, prefers
 * an exact match for this device, and reports any mismatches in check. */
int nboot_prepare_install(void);
int nboot_prepare_restore(char *name, uint32_t size,
                          struct nboot_restore_check *check);

/* Saves the block that the prepare function read to /backup, in the format
 * of `opennboot install`. name gets the file name, without the directory. */
int nboot_backup(char *name, uint32_t size);

/* Writes the prepared image to block 0 and verifies it. After a failure it
 * writes the block that the prepare function read back. */
int nboot_write(void);

/* The banner of the openNBOOT in this aipc-boot, in the form of
 * sysinfo_nboot_name(). */
const char *nboot_bundled_name(void);
