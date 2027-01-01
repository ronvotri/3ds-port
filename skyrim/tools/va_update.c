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
#ifndef KENH   /* ban thu doi kenh */
#define KENH "https://raw.githubusercontent.com/ronvotri/3ds-port/main/skyrim/capnhat.txt"
#endif
#define LUU "sdmc:/cias/OpenSK-Skyrim-New3DS.cia"
#define TOI_DA (32u << 20)
#define DO LUU ".tai"        /* phan da tai, giu qua cac lan mo game */
#define MA LUU ".ma"         /* sha256 cua ban dang tai do */
#define SO_LAN 6             /* bo cuoc sau chung nay lan lien khong them byte nao */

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

static void chung(CURL *c, const char *url)
{
    curl_easy_setopt(c, CURLOPT_URL, url);
    curl_easy_setopt(c, CURLOPT_FOLLOWLOCATION, 1L);
    curl_easy_setopt(c, CURLOPT_FAILONERROR, 1L);
    curl_easy_setopt(c, CURLOPT_CONNECTTIMEOUT, 5L);
    curl_easy_setopt(c, CURLOPT_LOW_SPEED_LIMIT, 1L);   /* 15 giay khong co du lieu la dut */
    curl_easy_setopt(c, CURLOPT_LOW_SPEED_TIME, 15L);
    curl_easy_setopt(c, CURLOPT_USERAGENT, "skyrimvh");
    curl_easy_setopt(c, CURLOPT_CAINFO, "romfs:/cacert.pem");
    curl_easy_setopt(c, CURLOPT_SSL_CTX_FUNCTION, cau_hinh);
}

static int tai(const char *url, Goi *g)
{
    CURL *c = curl_easy_init();
    if (!c)
        return 0;
    g->data = NULL;
    g->len = 0;
    chung(c, url);
    curl_easy_setopt(c, CURLOPT_WRITEFUNCTION, nhan);
    curl_easy_setopt(c, CURLOPT_WRITEDATA, g);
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

static curl_off_t da_co;

static int xem(void *u, curl_off_t tong, curl_off_t nay, curl_off_t a, curl_off_t b)
{
    static curl_off_t truoc;
    hidScanInput();
    if (hidKeysHeld() & KEY_B)
        return 1;   /* nguoi choi huy */
    curl_off_t mb = (da_co + nay) >> 20;
    if (tong > 0 && mb != truoc) {
        truoc = mb;
        printf("\r  %ld / %ld MB   ", (long)mb, (long)((da_co + tong) >> 20));
        gfxFlushBuffers();
        gfxSwapBuffers();
    }
    return 0;
}

static long co_file(const char *p)
{
    struct stat st;
    return stat(p, &st) ? 0 : (long)st.st_size;
}

/* Tai vao file DO, noi tiep phan da co. 0: xong. 1: mat mang. 2: nguoi choi bam B. 3: khong ghi duoc the. */
static int tai_tiep(const char *url)
{
    int hong = 0, kq = 1;
    aptSetSleepAllowed(false);   /* gap may la mat WiFi */
    for (;;) {
        const long truoc = co_file(DO);
        FILE *f = fopen(DO, "ab");
        CURL *c = f ? curl_easy_init() : NULL;
        if (!c) {
            if (f)
                fclose(f);
            kq = 3;
            break;
        }
        da_co = truoc;
        chung(c, url);
        curl_easy_setopt(c, CURLOPT_WRITEDATA, f);
        curl_easy_setopt(c, CURLOPT_RESUME_FROM_LARGE, (curl_off_t)truoc);
        curl_easy_setopt(c, CURLOPT_MAXFILESIZE_LARGE, (curl_off_t)TOI_DA);
        curl_easy_setopt(c, CURLOPT_NOPROGRESS, 0L);
        curl_easy_setopt(c, CURLOPT_XFERINFOFUNCTION, xem);
        CURLcode r = curl_easy_perform(c);
        long http = 0;
        curl_easy_getinfo(c, CURLINFO_RESPONSE_CODE, &http);
        curl_easy_cleanup(c);
        const int dong = fclose(f);
        if (r == CURLE_ABORTED_BY_CALLBACK) {
            kq = 2;
            break;
        }
        if (r == CURLE_WRITE_ERROR || dong) {
            kq = 3;
            break;
        }
        /* 416: da du tu lan truoc */
        if (r == CURLE_OK || (truoc && http == 416)) {
            kq = 0;
            break;
        }
        if (r == CURLE_RANGE_ERROR)   /* may chu khong cho tai tiep: lam lai tu dau */
            remove(DO);
        const long nay = co_file(DO);
        noi("\nMat mang o %ld KB (%s).", nay >> 10, curl_easy_strerror(r));
        hong = nay > truoc ? 0 : hong + 1;
        if (hong >= SO_LAN)
            break;
        noi("Dang noi lai...");
        svcSleepThread(2000000000LL);
    }
    aptSetSleepAllowed(true);
    return kq;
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
    if (!tai(KENH, &tin))
        return 0;
    int ok = muc((char *)tin.data, "version", ver, sizeof ver) && muc((char *)tin.data, "url", url, sizeof url) &&
             muc((char *)tin.data, "sha256", sha, sizeof sha);
    free(tin.data);
    if (!ok || atoi(ver) <= VA_BAN) {
        noi(ok ? "Dang dung ban moi nhat (%d)." : "Kenh cap nhat loi (%d).", VA_BAN);
        return 0;
    }
    noi("\nCo ban moi %s (dang dung %d).\n  A: cap nhat     B: bo qua", ver, VA_BAN);
#ifndef VA_THU   /* ban thu tu dong y */
    if (doi_phim(KEY_A | KEY_B) != KEY_A)
        return 0;
#endif
    mkdir("sdmc:/cias", 0777);
    /* phan tai do chi dung lai khi dung ban dang phat hanh */
    char cu[80] = "";
    FILE *f = fopen(MA, "rb");
    if (f) {
        if (fread(cu, 1, 64, f) != 64)
            cu[0] = 0;
        fclose(f);
    }
    if (strcmp(cu, sha)) {
        remove(DO);
        if ((f = fopen(MA, "wb"))) {
            fputs(sha, f);
            fclose(f);
        }
    }
    for (;;) {
        noi("Dang tai... (giu B de huy)");
        int kq = tai_tiep(url);
        if (!kq) {
            const long n = co_file(DO);
            goi.data = n > 0 && n <= (long)TOI_DA ? malloc(n) : NULL;
            f = goi.data ? fopen(DO, "rb") : NULL;
            goi.len = f ? fread(goi.data, 1, n, f) : 0;
            if (f)
                fclose(f);
            unsigned char dg[32];
            mbedtls_sha256(goi.data, goi.len, dg, 0);
            for (int i = 0; i < 32; i++)
                sprintf(hex + i * 2, "%02x", dg[i]);
            if (goi.len == (size_t)n && !strcmp(hex, sha))
                break;
            free(goi.data);
            goi.data = NULL;
            remove(DO);
            noi("\nFile tai ve bi loi, phai tai lai.");
        } else if (kq == 2) {
            noi("\nDa huy. Phan da tai van con.");
        } else if (kq == 3) {
            noi("\nKhong ghi duoc the SD (the day?).");
        } else {
            noi("\nTAI CHUA XONG. Phan da tai van con.");
        }
        noi("A: tai tiep     B: vao game, lan sau tai tiep");
        if (doi_phim(KEY_A | KEY_B) != KEY_A)
            return 0;
    }
    remove(LUU);
    if (!rename(DO, LUU))   /* giu mot ban tren the de cai tay neu can */
        remove(MA);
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
