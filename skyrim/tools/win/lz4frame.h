/* Phan toi thieu cua LZ4 frame ma bsa.cpp dung (BSA ban SE). Giai nen tron khung trong mot lan goi. */
#pragma once
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef struct LZ4F_dctx_s LZ4F_dctx;
#define LZ4F_VERSION 100
unsigned LZ4F_isError(size_t code);
size_t LZ4F_createDecompressionContext(LZ4F_dctx **ctx, unsigned version);
size_t LZ4F_freeDecompressionContext(LZ4F_dctx *ctx);
size_t LZ4F_decompress(LZ4F_dctx *ctx, void *dst, size_t *dstSize, const void *src, size_t *srcSize,
                       const void *options);
#ifdef __cplusplus
}
#endif
