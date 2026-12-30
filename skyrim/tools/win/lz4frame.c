#include "lz4frame.h"
#include <stdint.h>
#include <string.h>

#define LOI ((size_t)-1)

unsigned LZ4F_isError(size_t c) { return c == LOI; }
size_t LZ4F_createDecompressionContext(LZ4F_dctx **ctx, unsigned v) { (void)v; *ctx = 0; return 0; }
size_t LZ4F_freeDecompressionContext(LZ4F_dctx *ctx) { (void)ctx; return 0; }

static uint32_t le32(const uint8_t *p) { return p[0] | p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24; }

/* Mot khoi LZ4; match co the tro nguoc sang khoi truoc (khoi phu thuoc). */
static int khoi(const uint8_t *s, size_t n, uint8_t *goc, size_t *o, size_t cap) {
    size_t i = 0, w = *o;
    while (i < n) {
        unsigned t = s[i++];
        size_t lit = t >> 4, len = t & 15, off;
        if (lit == 15) { unsigned b; do { if (i >= n) return 0; b = s[i++]; lit += b; } while (b == 255); }
        if (lit > n - i || lit > cap - w) return 0;
        memcpy(goc + w, s + i, lit);
        i += lit, w += lit;
        if (i >= n) break;
        if (n - i < 2) return 0;
        off = s[i] | s[i + 1] << 8;
        i += 2;
        if (len == 15) { unsigned b; do { if (i >= n) return 0; b = s[i++]; len += b; } while (b == 255); }
        len += 4;
        if (!off || off > w || len > cap - w) return 0;
        for (; len; len--, w++) goc[w] = goc[w - off];
    }
    *o = w;
    return 1;
}

size_t LZ4F_decompress(LZ4F_dctx *ctx, void *dst, size_t *dstSize, const void *src, size_t *srcSize,
                       const void *options) {
    const uint8_t *s = (const uint8_t *)src;
    size_t n = *srcSize, cap = *dstSize, i, o = 0;
    unsigned flg;
    (void)ctx, (void)options;
    if (n < 7 || le32(s) != 0x184D2204u) return LOI;
    flg = s[4];
    i = 6 + ((flg & 8) ? 8 : 0) + ((flg & 1) ? 4 : 0) + 1;
    for (;;) {
        uint32_t size, raw;
        if (i > n || n - i < 4) return LOI;
        size = le32(s + i);
        i += 4;
        if (!size) break;
        raw = size & 0x80000000u;
        size &= 0x7fffffffu;
        if (size > n - i) return LOI;
        if (raw) {
            if (size > cap - o) return LOI;
            memcpy((uint8_t *)dst + o, s + i, size);
            o += size;
        } else if (!khoi(s + i, size, (uint8_t *)dst, &o, cap)) {
            return LOI;
        }
        i += size + ((flg & 16) ? 4 : 0);
    }
    if (flg & 4) i += 4;
    *dstSize = o;
    *srcSize = i < n ? i : n;
    return 0;
}
