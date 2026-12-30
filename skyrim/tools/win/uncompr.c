/* uncompress() cua zlib: ban zlib kem trong StormLib khong co uncompr.c. */
#include <string.h>
#include "zlib.h"

int uncompress(Bytef *dest, uLongf *destLen, const Bytef *source, uLong sourceLen) {
    z_stream s;
    int rc;
    memset(&s, 0, sizeof s);
    s.next_in = (Bytef *)source;
    s.avail_in = (uInt)sourceLen;
    s.next_out = dest;
    s.avail_out = (uInt)*destLen;
    if ((rc = inflateInit(&s)) != Z_OK) return rc;
    rc = inflate(&s, Z_FINISH);
    *destLen = s.total_out;
    inflateEnd(&s);
    return rc == Z_STREAM_END ? Z_OK : rc == Z_NEED_DICT || (rc == Z_BUF_ERROR && !s.avail_in) ? Z_DATA_ERROR : rc;
}
