"""Va cay ma OpenSK-New3DS de doc duoc Skyrim Special Edition:  python3 va_se.py <cay_port>"""
import sys

T = sys.argv[1]


def edit(path, old, new, count=1):
    p = f"{T}/{path}"
    with open(p, encoding="utf-8") as f:
        s = f.read()
    if new in s:
        return
    if s.count(old) != count:
        sys.exit(f"{path}: thay {s.count(old)} cho thay vi {count}: {old!r}")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s.replace(old, new))


H, C = "tools/oskc/bsa.h", "tools/oskc/bsa.cpp"
# --- BSA v105 (LZ4) va goi bi chia nhieu phan (Meshes0/1, Textures0..8)
edit(H, "    bool compressed = false;\n};", "    bool compressed = false;\n    u16 part = 0;  // 1.. : entry of a split (SE) archive\n};")
edit(H, "    bool parse();\n", "    bool parse();\n    bool open_one(const std::string &path);\n    std::vector<std::unique_ptr<BsaArchive>> parts_;\n")
edit(C, "#include <zlib.h>\n", "#include <zlib.h>\n#include <lz4frame.h>\n")
edit(C, """bool BsaArchive::open(const std::string &path) {
    path_ = path;""", """bool BsaArchive::open(const std::string &path) {
    struct stat probe;
    if (::stat(path.c_str(), &probe) == 0 || path.size() < 4) return open_one(path);
    // Special Edition: "X.bsa" is shipped as "X0.bsa", "X1.bsa" ...
    const std::string stem = path.substr(0, path.size() - 4);
    for (int i = 0; i < 10; i++) {
        const std::string p = stem + std::to_string(i) + ".bsa";
        if (::stat(p.c_str(), &probe) != 0) break;
        auto a = std::make_unique<BsaArchive>();
        if (!a->open_one(p)) { err_ = a->error(); return false; }
        parts_.push_back(std::move(a));
    }
    if (parts_.empty()) return open_one(path);
    path_ = path;
    version_ = parts_[0]->version_;
    flags_ = parts_[0]->flags_;
    files_.clear();
    index_.clear();
    for (size_t k = 0; k < parts_.size(); k++)
        for (BsaFile f : parts_[k]->files_) {
            f.part = (u16)(k + 1);
            index_[osk_path_key(f.path.c_str())] = (u32)files_.size();
            files_.push_back(f);
        }
    return true;
}

bool BsaArchive::open_one(const std::string &path) {
    path_ = path;""")
edit(C, "if (version_ != 103 && version_ != 104)", "if (version_ != 103 && version_ != 104 && version_ != 105)")
edit(C, "u64 dir_end = folder_off + (u64)folder_count * 16 +", "const u64 frec = version_ == 105 ? 24 : 16;\n        u64 dir_end = folder_off + (u64)folder_count * frec +")
edit(C, "struct Folder { u32 count, offset; };", "struct Folder { u32 count; u64 offset; };")
edit(C, """            f.offset = r.u32_();
        }""", """            if (version_ == 105) {
                r.u32_();
                f.offset = r.u64_();
            } else {
                f.offset = r.u32_();
            }
        }""")
edit(C, """        if (err) *err = path_ + ":" + f.path + ": " + m;
        return false;
    };""", """        if (err) *err = path_ + ":" + f.path + ": " + m;
        return false;
    };
    if (f.part) {
        BsaFile g = f;
        g.part = 0;
        return parts_[f.part - 1]->extract(g, out, err);
    }""")
edit(C, "if (version_ == 104 && (flags_ & BSA_F_EMBED_NAMES))", "if (version_ >= 104 && (flags_ & BSA_F_EMBED_NAMES))")
edit(C, """    if (orig / 1032 > raw.size() - p)""", """    if (version_ == 105) {
        out.resize(orig);
        LZ4F_dctx *ctx = nullptr;
        if (LZ4F_isError(LZ4F_createDecompressionContext(&ctx, LZ4F_VERSION))) return fail("lz4 context");
        size_t done = 0, at = p, rc = 1;
        while (rc && at < raw.size() && done <= orig) {
            size_t dn = orig - done, sn = raw.size() - at;
            rc = LZ4F_decompress(ctx, out.data() + done, &dn, raw.data() + at, &sn, nullptr);
            if (LZ4F_isError(rc) || (!dn && !sn)) break;
            done += dn;
            at += sn;
        }
        LZ4F_freeDecompressionContext(ctx);
        if (done != orig) return fail("lz4 error");
        return true;
    }
    if (orig / 1032 > raw.size() - p)""")
print("da va BSA")
edit("tools/oskc/CMakeLists.txt", "target_link_libraries(oskc_lib PUBLIC ZLIB::ZLIB)", "target_link_libraries(oskc_lib PUBLIC ZLIB::ZLIB lz4)")
edit("tools/ctr-converter/unix/CMakeLists.txt", "target_link_libraries(converter PUBLIC ZLIB::ZLIB Threads::Threads)", "target_link_libraries(converter PUBLIC ZLIB::ZLIB Threads::Threads lz4)")
print("da va lien ket lz4")
import re
for cm in ("CMakeLists.txt", "tools/ctr-converter/unix/CMakeLists.txt"):
    with open(f"{T}/{cm}", encoding="utf-8") as f:
        s = f.read()
    if "link_libraries(lz4)" not in s.split("\n"):
        s = re.sub(r"(?m)^(project\(.*\)\n)", r"\1link_libraries(lz4)\n", s, count=1)
        with open(f"{T}/{cm}", "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
print("da them lz4 toan cuc")
sys.modules["va_se"] = sys.modules[__name__]
import va_se_nif
va_se_nif.apply(edit)
va_se_nif.apply_psys(edit)
print("da va NIF")
import va_se_py
va_se_py.apply(edit, T)
va_se_py.apply_title(edit)
print("da va Python")
import va_se_anim
va_se_anim.apply(edit, T)
print("da va hoat hinh")
