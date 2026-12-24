#pragma once

#define ENTRIES_DIR           "/aipc-boot/"
#define ENTRIES_FILE          "entries.ini"
#define ENTRIES_DEFAULT_FILE  "entries.default.ini"
#define ENTRIES_MAX           8

struct entry {
    char title[48];
    char kernel[96];        /* path from the root of the card */
    char cmdline[256];      /* empty = no command line */
    char description[96];
    char error[64];         /* not empty = the entry cannot boot */
};

extern struct entry entries[ENTRIES_MAX];
extern int entry_count;
extern const char *entries_file;    /* name of the file last read */

/* Reads entries.ini, or entries.default.ini if entries.ini does not exist.
 * See README.md for the format. Without both files, there are no entries.
 * An entries.ini with an error does not fall back. Returns NULL, or a message
 * about the whole file. A problem in one entry goes into its error field. */
const char *entries_load(void);
