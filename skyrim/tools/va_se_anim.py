# Hoat hinh SE: goi BSA v105 cho osk-anim, hkReferencedObject 64 bit dai 16 byte
from pathlib import Path


def apply(edit, tree):
    edit("tools/oskc/hkx.h", "u32 refobj_size() const { return ptr_ + 4; }", "u32 refobj_size() const { return ptr_ * 2; }")
    h = "tools/oskc/hkx_bsa.h"
    edit(h, "#include <osk/types.h>\n", "#include <osk/types.h>\n\n#include \"bsa.h\"\n\n#include <memory>\n")
    edit(h, """    std::vector<u8> blob_;  // whole archive (Animations.bsa is ~42 MB; fine for a desktop tool)
    u32 flags_ = 0;
""", """    std::shared_ptr<oska::BsaArchive> bsa_;  // LE and SE archives alike
""")
    c = Path(tree) / "tools/oskc/hkx_bsa.cpp"
    s = c.read_text(encoding="utf-8")
    if "bsa_->" not in s:
        a = s.index("static u32 rd32(")
        s = s[:a] + """bool HkxBsa::open(const std::string &path, std::string *err) {
    bsa_ = std::make_shared<oska::BsaArchive>();
    if (!bsa_->open(path)) {
        if (err) *err = path + ": " + bsa_->error();
        return false;
    }
    for (const auto &f : bsa_->files()) {
        HkxBsaFile e;
        e.path = hkx_norm_path(f.path);
        e.offset = files_.size();  // index into bsa_->files()
        index_[e.path] = files_.size();
        files_.push_back(std::move(e));
    }
    return true;
}

const HkxBsaFile *HkxBsa::find(const std::string &path) const {
    auto it = index_.find(hkx_norm_path(path));
    return it == index_.end() ? nullptr : &files_[it->second];
}

bool HkxBsa::extract(const HkxBsaFile &f, std::vector<u8> &out, std::string *err) const {
    return bsa_->extract(bsa_->files()[(size_t)f.offset], out, err);
}

}  // namespace oskanim
"""
        c.write_text(s, encoding="utf-8", newline="\n")
    # SE gop hoat hinh cua Update.bsa vao Animations.bsa
    edit("scripts/convert_all.py", 'self.data + "/Update.bsa", S + "/fight.osk"', 'A, S + "/fight.osk"')
