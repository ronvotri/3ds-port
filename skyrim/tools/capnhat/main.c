/* Skyrim 3DS Viet Hoa: tai file CIA moi tu GitHub va cai luon tren may.
 * Khong tai du lieu game (3ds/OpenSK): phan do day tu PC bang tools/wifi. Chu khong dau vi man console. */
#include <3ds.h>
#include <curl/curl.h>
#include <malloc.h>
#include <mbedtls/sha256.h>
#include <mbedtls/ssl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

#define DIR "sdmc:/3ds/OpenSK/"
#define PHIEN_BAN DIR "capnhat.version"
#define LUU "sdmc:/cias/OpenSK-Skyrim-New3DS.cia"
#define KENH "https://raw.githubusercontent.com/ronvotri/3ds-port/main/skyrim/capnhat.txt"
#define GAME_TID 0x000400000F738000ULL
#define TOI_DA (32u << 20)

typedef struct {
    uint8_t *data;
    size_t len;
} buf;

/* In ra man hinh va ghi vao dich.log de tim loi. */
static void noi(const char *fmt, ...)
{
    char line[400];
    va_list a;
    va_start(a, fmt);
    vsnprintf(line, sizeof line, fmt, a);
    va_end(a);
    puts(line);
    FILE *f = fopen(DIR "capnhat.log", "a");
    if (f) {
        fprintf(f, "%s\n", line);
        fclose(f);
    }
}

static size_t ghi(char *p, size_t s, size_t n, void *u)
{
    buf *b = (buf *)u;
    size_t add = s * n;
    if (b->len + add > TOI_DA)
        return 0;
    uint8_t *d = (uint8_t *)realloc(b->data, b->len + add + 1);
    if (!d)
        return 0;
    memcpy(d + b->len, p, add);
    b->data = d;
    b->len += add;
    d[b->len] = 0;
    return add;
}

/* Dong ho may 3DS hay sai: bo qua han dung cua chung chi, van kiem chuoi va ten mien. */
static int bo_han(void *u, mbedtls_x509_crt *c, int depth, uint32_t *flags)
{
    *flags &= ~(uint32_t)(MBEDTLS_X509_BADCERT_EXPIRED | MBEDTLS_X509_BADCERT_FUTURE);
    return 0;
}
static CURLcode cau_hinh(CURL *c, void *ssl, void *u)
{
    mbedtls_ssl_conf_verify((mbedtls_ssl_config *)ssl, bo_han, NULL);
    return CURLE_OK;
}

static int tai(const char *url, buf *b)
{
    CURL *c = curl_easy_init();
    if (!c)
        return 0;
    b->data = NULL;
    b->len = 0;
    curl_easy_setopt(c, CURLOPT_URL, url);
    curl_easy_setopt(c, CURLOPT_WRITEFUNCTION, ghi);
    curl_easy_setopt(c, CURLOPT_WRITEDATA, b);
    curl_easy_setopt(c, CURLOPT_FOLLOWLOCATION, 1L);
    curl_easy_setopt(c, CURLOPT_FAILONERROR, 1L);
    curl_easy_setopt(c, CURLOPT_CONNECTTIMEOUT, 20L);
    curl_easy_setopt(c, CURLOPT_TIMEOUT, 300L);
    curl_easy_setopt(c, CURLOPT_USERAGENT, "skyrimvh");
    curl_easy_setopt(c, CURLOPT_CAINFO, "romfs:/cacert.pem");
    curl_easy_setopt(c, CURLOPT_SSL_CTX_FUNCTION, cau_hinh);
    CURLcode r = curl_easy_perform(c);
    curl_easy_cleanup(c);
    if (r != CURLE_OK || !b->data) {
        noi("Loi mang: %s", curl_easy_strerror(r));
        free(b->data);
        b->data = NULL;
        return 0;
    }
    return 1;
}

/* "khoa=giatri" moi dong trong file kenh. */
static int muc(const char *text, const char *khoa, char *out, size_t max)
{
    size_t k = strlen(khoa);
    for (const char *p = text; p; p = strchr(p, '\n'), p = p ? p + 1 : NULL)
        if (!strncmp(p, khoa, k) && p[k] == '=') {
            size_t n = strcspn(p + k + 1, "\r\n");
            if (n >= max)
                return 0;
            memcpy(out, p + k + 1, n);
            out[n] = 0;
            return 1;
        }
    return 0;
}

static Result cai(const uint8_t *d, u32 n)
{
    Handle h;
    Result r = AM_StartCiaInstall(MEDIATYPE_SD, &h);
    if (R_FAILED(r))
        return r;
    for (u32 o = 0; o < n && R_SUCCEEDED(r);) {
        u32 khoi = n - o > 0x20000 ? 0x20000 : n - o, ghi_duoc = 0;
        r = FSFILE_Write(h, &ghi_duoc, o, d + o, khoi, FS_WRITE_FLUSH);
        if (R_SUCCEEDED(r) && !ghi_duoc)
            r = -1;
        o += ghi_duoc;
    }
    if (R_FAILED(r)) {
        AM_CancelCIAInstall(h);
        return r;
    }
    return AM_FinishCiaInstall(h);
}

static void cap_nhat(void)
{
    char ver[16], url[300], sha[80], hex[65];
    buf tin = {0}, goi = {0};
    int da_co = 0, moi;
    FILE *k = fopen(PHIEN_BAN, "r");
    if (k) {
        if (fscanf(k, "%d", &da_co) != 1)
            da_co = 0;
        fclose(k);
    }
    noi("Ban da cai bang app nay: %d\nDang kiem tra...", da_co);
    gfxFlushBuffers();
    gfxSwapBuffers();
    if (!tai(KENH, &tin))
        return;
    int ok = muc((char *)tin.data, "version", ver, sizeof ver) && muc((char *)tin.data, "url", url, sizeof url) &&
             muc((char *)tin.data, "sha256", sha, sizeof sha);
    free(tin.data);
    if (!ok) {
        noi("Kenh cap nhat bi loi.");
        return;
    }
    moi = atoi(ver);
    if (moi <= da_co) {
        noi("Dang dung ban moi nhat.");
        return;
    }
    noi("Co ban %d. Dang tai...", moi);
    gfxFlushBuffers();
    gfxSwapBuffers();
    if (!tai(url, &goi))
        return;
    uint8_t dg[32];
    mbedtls_sha256_ret(goi.data, goi.len, dg, 0);
    for (int i = 0; i < 32; i++)
        sprintf(hex + i * 2, "%02x", dg[i]);
    if (strcmp(hex, sha)) {
        noi("File tai ve bi loi, giu nguyen ban cu.");
        free(goi.data);
        return;
    }
    /* giu mot ban tren the de cai tay bang FBI neu cai tu dong khong duoc */
    mkdir("sdmc:/cias", 0777);
    FILE *f = fopen(LUU, "wb");
    if (!f || fwrite(goi.data, 1, goi.len, f) != goi.len || fclose(f)) {
        noi("Khong ghi duoc vao the (day?). Giu nguyen ban cu.");
        free(goi.data);
        return;
    }
    noi("Dang cai... dung tat may.");
    gfxFlushBuffers();
    gfxSwapBuffers();
    Result r = cai(goi.data, goi.len);
    if (R_FAILED(r)) {   /* cung so phien ban: go ban cu roi cai lai (save nam tren the, khong mat) */
        AM_DeleteTitle(MEDIATYPE_SD, GAME_TID);
        r = cai(goi.data, goi.len);
    }
    free(goi.data);
    if (R_FAILED(r)) {
        noi("Cai loi 0x%08lX.\nMo FBI, cai " LUU, (unsigned long)r);
        return;
    }
    k = fopen(PHIEN_BAN, "w");
    if (k) {
        fprintf(k, "%d\n", moi);
        fclose(k);
    }
    noi("XONG. Da cai ban %d.", moi);
}

int main(void)
{
    osSetSpeedupEnable(true);
    gfxInitDefault();
    consoleInit(GFX_TOP, NULL);
    puts("SKYRIM VIET HOA - CAP NHAT GAME\nVotri Valley\n");
    u32 *soc = (u32 *)memalign(0x1000, 0x100000);
    if (R_FAILED(amInit()) || R_FAILED(romfsInit()) || !soc || R_FAILED(socInit(soc, 0x100000)) || R_FAILED(sslcInit(0)))
        noi("Khong mo duoc mang. Bat WiFi roi thu lai.");
    else {
        curl_global_init(CURL_GLOBAL_DEFAULT);
        cap_nhat();
        curl_global_cleanup();
    }
    puts("\nBam START de thoat.");
    while (aptMainLoop()) {
        hidScanInput();
        if (hidKeysDown() & KEY_START)
            break;
        gfxFlushBuffers();
        gfxSwapBuffers();
        gspWaitForVBlank();
    }
    sslcExit();
    amExit();
    socExit();
    romfsExit();
    gfxExit();
    return 0;
}
