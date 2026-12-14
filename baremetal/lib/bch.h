#pragma once
#include <stdint.h>

/* Software BCH encoder that gives the same parity as the NAND ECC engine:
 * GF(2^13), polynomial 0x201b, t = 4. See docs/eboot/nand-driver.md. No MMIO,
 * so a host can run it. */

#define BCH_PARITY_BYTES 7u

/* Builds the encoder table. Call it once before bch_encode(). */
void bch_init(void);

/* parity gets 52 bits, most significant first. The low 4 bits of the last
 * byte are 0. */
void bch_encode(const uint8_t *msg, uint32_t len, uint8_t parity[BCH_PARITY_BYTES]);
