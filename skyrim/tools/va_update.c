/* Tu cap nhat luc mo game: hoi GitHub, co ban moi thi tai CIA, cai de va mo lai.
 * Loi gi cung bo qua de vao game. Giu B luc mo game de khong kiem tra. */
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

#ifndef VA_BAN
#define VA_BAN 1
#endif
#define KENH "https://raw.githubusercontent.com/ronvotri/3ds-port/main/skyrim/capnhat.txt"
#define LUU "sdmc:/cias/OpenSK-Skyrim-New3DS.cia"
#define TOI_DA (32u << 20)

typedef struct {
    u8 *data;
    size_t len;
} Goi;

static void noi(const char *fmt, ...)
{
    char dong[300];
    va_list a;
    va_start(a, fmt);
    vsnprintf(dong, sizeof dong, fmt, a);
    va_end(a);
    puts(dong);
    FILE *f = fopen("sdmc:/OpenSK-capnhat.txt", "a");
    if (f) {
        fprintf(f, "%s\n", dong);
        fclose(f);
    }
    gfxFlushBuffers();
    gfxSwapBuffers();
}

static size_t nhan(char *p, size_t s, size_t n, void *u)
{
    Goi *g = u;
    size_t them = s * n;
    if (g->len + them > TOI_DA)
        return 0;
    u8 *d = realloc(g->data, g->len + them + 1);
    if (!d)
        return 0;
    memcpy(d + g->len, p, them);
    g->data = d;
    g->len += them;
    d[g->len] = 0;
    return them;
}

/* Dong ho may 3DS hay sai: bo qua han dung chung chi, van kiem chuoi va ten mien. */
static int bo_han(void *u, mbedtls_x509_crt *c, int depth, uint32_t *co)
{
    *co &= ~(uint32_t)(MBEDTLS_X509_BADCERT_EXPIRED | MBEDTLS_X509_BADCERT_FUTURE);
    return 0;
}

static CURLcode cau_hinh(CURL *c, void *ssl, void *u)
{
    mbedtls_ssl_conf_verify((mbedtls_ssl_config *)ssl, bo_han, NULL);
    return CURLE_OK;
}

static int tai(const char *url, Goi *g, long giay)
{
    CURL *c = curl_easy_init();
    if (!c)
        return 0;
    g->data = NULL;
    g->len = 0;
    curl_easy_setopt(c, CURLOPT_URL, url);
    curl_easy_setopt(c, CURLOPT_WRITEFUNCTION, nhan);
    curl_easy_setopt(c, CURLOPT_WRITEDATA, g);
    curl_easy_setopt(c, CURLOPT_FOLLOWLOCATION, 1L);
    curl_easy_setopt(c, CURLOPT_FAILONERROR, 1L);
    curl_easy_setopt(c, CURLOPT_CONNECTTIMEOUT, 5L);
    curl_easy_setopt(c, CURLOPT_TIMEOUT, giay);
    curl_easy_setopt(c, CURLOPT_USERAGENT, "skyrimvh");
    curl_easy_setopt(c, CURLOPT_CAINFO, "romfs:/cacert.pem");
    curl_easy_setopt(c, CURLOPT_SSL_CTX_FUNCTION, cau_hinh);
    CURLcode r = curl_easy_perform(c);
    curl_easy_cleanup(c);
    if (r != CURLE_OK || !g->data) {
        noi("Khong tai duoc: %s", curl_easy_strerror(r));
        free(g->data);
        g->data = NULL;
        return 0;
    }
    return 1;
}

/* Dong "khoa=giatri" trong file kenh. */
static int muc(const char *text, const char *khoa, char *ra, size_t max)
{
    size_t k = strlen(khoa);
    for (const char *p = text; p; p = strchr(p, '\n'), p = p ? p + 1 : NULL)
        if (!strncmp(p, khoa, k) && p[k] == '=') {
            size_t n = strcspn(p + k + 1, "\r\n");
            if (n >= max)
                return 0;
            memcpy(ra, p + k + 1, n);
            ra[n] = 0;
            return 1;
        }
    return 0;
}

static Result cai(const u8 *d, u32 n)
{
    Handle h;
    Result r = AM_StartCiaInstall(MEDIATYPE_SD, &h);
    if (R_FAILED(r))
        return r;
    for (u32 o = 0; o < n && R_SUCCEEDED(r);) {
        u32 khoi = n - o > 0x20000 ? 0x20000 : n - o, xong = 0;
        r = FSFILE_Write(h, &xong, o, d + o, khoi, FS_WRITE_FLUSH);
        if (R_SUCCEEDED(r) && !xong)
            r = -1;
        o += xong;
    }
    if (R_FAILED(r)) {
        AM_CancelCIAInstall(h);
        return r;
    }
    return AM_FinishCiaInstall(h);
}

static u32 doi_phim(u32 phim)
{
    while (aptMainLoop()) {
        hidScanInput();
        u32 k = hidKeysDown() & phim;
        if (k)
            return k;
        gspWaitForVBlank();
    }
    return 0;
}

static int cap_nhat(void)
{
    char ver[16], url[300], sha[80], hex[65];
    Goi tin = {0}, goi = {0};
    if (!tai(KENH, &tin, 8L))
        return 0;
    int ok = muc((char *)tin.data, "version", ver, sizeof ver) && muc((char *)tin.data, "url", url, sizeof url) &&
             muc((char *)tin.data, "sha256", sha, sizeof sha);
    free(tin.data);
    if (!ok || atoi(ver) <= VA_BAN) {
        noi(ok ? "Dang dung ban moi nhat (%d)." : "Kenh cap nhat loi (%d).", VA_BAN);
        return 0;
    }
    noi("\nCo ban moi %s (dang dung %d).\n  A: cap nhat     B: bo qua", ver, VA_BAN);
    if (doi_phim(KEY_A | KEY_B) != KEY_A)
        return 0;
    noi("Dang tai...");
    if (!tai(url, &goi, 300L))
        return 0;
    unsigned char dg[32];
    mbedtls_sha256(goi.data, goi.len, dg, 0);
    for (int i = 0; i < 32; i++)
        sprintf(hex + i * 2, "%02x", dg[i]);
    if (strcmp(hex, sha)) {
        noi("File tai ve bi loi, giu ban cu.");
        free(goi.data);
        return 0;
    }
    mkdir("sdmc:/cias", 0777);   /* giu mot ban tren the de cai tay neu can */
    FILE *f = fopen(LUU, "wb");
    if (f) {
        fwrite(goi.data, 1, goi.len, f);
        fclose(f);
    }
    noi("Dang cai, dung tat may...");
    Result r = -1;
    if (R_SUCCEEDED(amInit())) {
        r = cai(goi.data, goi.len);
        amExit();
    }
    free(goi.data);
    if (R_FAILED(r)) {
        noi("Cai loi 0x%08lX. Mo FBI, cai " LUU "\nBam A de vao game.", (unsigned long)r);
        doi_phim(KEY_A);
        return 0;
    }
    noi("Xong! Dang mo lai game...");
    u64 id = 0;
    if (R_SUCCEEDED(APT_GetProgramID(&id)))
        aptSetChainloader(id, MEDIATYPE_SD);
    return 1;
}

/* Tra ve 1 neu vua cai ban moi: main() phai thoat ngay de may mo lai. */
int va_update(void)
{
    u32 wifi = 0;
    int moi = 0;
    hidScanInput();
    if (hidKeysHeld() & KEY_B)
        return 0;
    if (R_FAILED(acInit()))
        return 0;
    if (R_FAILED(ACU_GetWifiStatus(&wifi)))
        wifi = 0;
    acExit();
    if (!wifi)
        return 0;
    u32 *soc = memalign(0x1000, 0x100000);
    if (!soc || R_FAILED(socInit(soc, 0x100000))) {
        free(soc);
        return 0;
    }
    if (R_SUCCEEDED(romfsInit())) {
        noi("Dang kiem tra ban moi... (giu B luc mo de bo qua)");
        curl_global_init(CURL_GLOBAL_DEFAULT);
        moi = cap_nhat();
        curl_global_cleanup();
        romfsExit();
    }
    socExit();
    free(soc);
    return moi;
}
