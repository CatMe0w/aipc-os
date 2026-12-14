#include "bch.h"

#define GF_BITS 13u
#define GF_POLY 0x201Bu
#define DEGREE  52u
#define MASK    ((1ull << DEGREE) - 1u)

static uint64_t table[256];

static uint32_t gf_mul(uint32_t a, uint32_t b)
{
    uint32_t r = 0;

    while (b) {
        if (b & 1u)
            r ^= a;
        b >>= 1;
        a <<= 1;
        if (a & (1u << GF_BITS))
            a ^= GF_POLY;
    }
    return r;
}

static uint32_t gf_pow(uint32_t e)
{
    uint32_t r = 1;

    while (e--)
        r = gf_mul(r, 2u);
    return r;
}

/* The minimal polynomial of alpha^i. Its coefficients are 0 or 1, so the
 * result is a bit mask. */
static uint64_t minimal_poly(uint32_t i)
{
    uint32_t c[GF_BITS + 1u] = { 1u };
    uint32_t deg = 0;
    uint32_t e = i;
    uint64_t r = 0;

    do {
        uint32_t root = gf_pow(e);

        /* c *= (x + root) */
        for (uint32_t k = deg + 1u; k > 0; --k)
            c[k] = c[k - 1u] ^ gf_mul(c[k], root);
        c[0] = gf_mul(c[0], root);
        ++deg;
        e = (e * 2u) % ((1u << GF_BITS) - 1u);
    } while (e != i);

    for (uint32_t k = 0; k <= deg; ++k)
        if (c[k])
            r |= 1ull << k;
    return r;
}

static uint64_t clmul(uint64_t a, uint64_t b)
{
    uint64_t r = 0;

    for (uint32_t k = 0; k < 64u; ++k)
        if (b & (1ull << k))
            r ^= a << k;
    return r;
}

void bch_init(void)
{
    uint64_t g = 1;

    for (uint32_t i = 1; i <= 7u; i += 2u)
        g = clmul(g, minimal_poly(i));
    g &= MASK;

    for (uint32_t v = 0; v < 256u; ++v) {
        uint64_t r = (uint64_t)v << (DEGREE - 8u);

        for (uint32_t k = 0; k < 8u; ++k)
            r = (r & (1ull << (DEGREE - 1u))) ? ((r << 1) & MASK) ^ g : (r << 1) & MASK;
        table[v] = r;
    }
}

void bch_encode(const uint8_t *msg, uint32_t len, uint8_t parity[BCH_PARITY_BYTES])
{
    uint64_t r = 0;

    for (uint32_t i = 0; i < len; ++i)
        r = ((r << 8) & MASK) ^ table[((r >> (DEGREE - 8u)) ^ msg[i]) & 0xFFu];

    for (uint32_t k = 0; k < 6u; ++k)
        parity[k] = (uint8_t)(r >> (DEGREE - 8u - 8u * k));
    parity[6] = (uint8_t)((r & 0xFu) << 4);
}
