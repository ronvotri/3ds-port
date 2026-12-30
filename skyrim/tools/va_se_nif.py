# Doc luoi Skyrim SE (BSTriShape, bsver 100) - duoc va_se.py goi
N = "tools/oskc/nif.cpp"


def apply(edit):
    edit(N, 'return t == "NiTriShape" || t == "NiTriStrips" || t == "BSLODTriShape" || t == "BSSegmentedTriShape";',
         'return t == "NiTriShape" || t == "NiTriStrips" || t == "BSLODTriShape" || t == "BSSegmentedTriShape" || is_bs_type(t);')
    edit(N, "    static bool is_geom_type(const std::string &t) {",
         '''    static bool is_bs_type(const std::string &t) {  // Special Edition shapes
        return t == "BSTriShape" || t == "BSDynamicTriShape" || t == "BSMeshLODTriShape";
    }
    static bool is_geom_type(const std::string &t) {''')
    edit(N, """        s32 data = r.s32_();
        s32 skin = r.s32_();
        u32 nmat = r.u32_();
        if (nmat > 1000) throw ParseError("bad material count");
        r.skip((size_t)nmat * 8);
        r.s32_();  // active material
        r.u8_();   // needs update (20.2.0.7)
        s32 shader = -1, alpha = -1;
        if (out_.bs_version > 34) {
            shader = r.s32_();
            alpha = r.s32_();
        }
""", """        const bool bs = is_bs_type(type(b));
        GeomData bsd;
        s32 data = -1, skin = -1, shader = -1, alpha = -1;
        if (bs) {
            read_bs_shape(r, type(b) == "BSDynamicTriShape", bsd, skin, shader, alpha);
        } else {
            data = r.s32_();
            skin = r.s32_();
            u32 nmat = r.u32_();
            if (nmat > 1000) throw ParseError("bad material count");
            r.skip((size_t)nmat * 8);
            r.s32_();  // active material
            r.u8_();   // needs update (20.2.0.7)
            if (out_.bs_version > 34) {
                shader = r.s32_();
                alpha = r.s32_();
            }
        }
""")
    edit(N, """        if (!valid(data)) { out_.stats.geom_no_data++; return; }
        GeomData gd;
        const std::string &dt = type(data);
        if (dt == "NiTriShapeData") read_tri_shape_data(data, gd);
        else if (dt == "NiTriStripsData") read_tri_strips_data(data, gd);
        else { out_.stats.unhandled[dt]++; return; }
""", """        GeomData gd;
        if (bs) {
            if (bsd.pos.empty()) { out_.stats.geom_no_data++; return; }
            gd = std::move(bsd);
        } else {
            if (!valid(data)) { out_.stats.geom_no_data++; return; }
            const std::string &dt = type(data);
            if (dt == "NiTriShapeData") read_tri_shape_data(data, gd);
            else if (dt == "NiTriStripsData") read_tri_strips_data(data, gd);
            else { out_.stats.unhandled[dt]++; return; }
        }
""")
    edit(N, "    // NiGeometryData common part. Returns number of vertices.", r'''    // ---- Special Edition: packed vertex buffers ----
    static f32 half_(u16 h) {
        const u32 s = (u32)(h & 0x8000) << 16, e = (h >> 10) & 31, m = h & 1023;
        u32 v;
        if (e == 0) {
            f32 f = (f32)m * (1.0f / 16777216.0f);
            return s ? -f : f;
        }
        v = e == 31 ? s | 0x7f800000u | (m << 13) : s | ((e + 112) << 23) | (m << 13);
        f32 f;
        std::memcpy(&f, &v, 4);
        return f;
    }
    static f32 nbyte_(u8 b) { return (f32)b / 255.0f * 2.0f - 1.0f; }

    struct BsSkinData { std::vector<f32> w; std::vector<u8> i; };

    void read_bs_vertices(Reader &r, u32 nv, u64 desc, GeomData &g, BsSkinData *sk) {
        const u32 flags = (u32)(desc >> 44) & 0xfff;
        const u32 stride = (u32)(desc & 15) * 4;
        const bool uv = flags & 0x2, nrm = flags & 0x8, tan = nrm && (flags & 0x10), col = flags & 0x20,
                   skin = flags & 0x40, eye = flags & 0x100;
        const u32 need = ((flags & 1) ? 16 : 0) + (uv ? 4 : 0) + (nrm ? 4 : 0) + (tan ? 4 : 0) + (col ? 4 : 0) +
                         (skin ? 12 : 0) + (eye ? 4 : 0);
        if (need > stride) throw ParseError("unknown vertex layout");
        g.pos.resize(nv * 3);
        if (uv) g.uv.resize(nv * 2);
        if (nrm) g.nrm.resize(nv * 3);
        if (tan) g.tan.resize(nv * 3), g.bitan.resize(nv * 3);
        if (col) g.col.resize(nv * 4);
        if (skin && sk) sk->w.resize(nv * 4), sk->i.resize(nv * 4);
        for (u32 v = 0; v < nv; v++) {
            f32 bx = 0;
            if (flags & 1) {
                for (int k = 0; k < 3; k++) g.pos[v * 3 + k] = r.f32_();
                bx = r.f32_();
            }
            if (uv) for (int k = 0; k < 2; k++) g.uv[v * 2 + k] = half_(r.u16_());
            if (nrm) {
                for (int k = 0; k < 3; k++) g.nrm[v * 3 + k] = nbyte_(r.u8_());
                const f32 by = nbyte_(r.u8_());
                if (tan) {
                    for (int k = 0; k < 3; k++) g.tan[v * 3 + k] = nbyte_(r.u8_());
                    const f32 bz = nbyte_(r.u8_());
                    g.bitan[v * 3] = bx, g.bitan[v * 3 + 1] = by, g.bitan[v * 3 + 2] = bz;
                }
            }
            if (col) for (int k = 0; k < 4; k++) g.col[v * 4 + k] = (f32)r.u8_() / 255.0f;
            if (skin) {
                for (int k = 0; k < 4; k++) { const f32 w = half_(r.u16_()); if (sk) sk->w[v * 4 + k] = w; }
                for (int k = 0; k < 4; k++) { const u8 i = r.u8_(); if (sk) sk->i[v * 4 + k] = i; }
            }
            if (eye) r.skip(4);
            r.skip(stride - need);
        }
    }

    void read_bs_tris(Reader &r, u32 nt, u32 nv, GeomData &g) {
        for (u32 i = 0; i < nt; i++) {
            u32 a = r.u16_(), bb = r.u16_(), c = r.u16_();
            if (a >= nv || bb >= nv || c >= nv) throw ParseError("triangle index out of range");
            g.raw.insert(g.raw.end(), {a, bb, c});
            if (a == bb || bb == c || a == c) { g.degenerate++; continue; }
            g.tris.insert(g.tris.end(), {a, bb, c});
        }
    }

    void read_bs_shape(Reader &r, bool dynamic, GeomData &g, s32 &skin, s32 &shader, s32 &alpha) {
        for (f32 &v : g.bound) v = r.f32_();
        skin = r.s32_();
        shader = r.s32_();
        alpha = r.s32_();
        const u64 desc = r.u64_();
        const u32 nt = r.u16_();
        const u32 nv = r.u16_();
        const u32 size = r.u32_();
        if (size) {
            read_bs_vertices(r, nv, desc, g, nullptr);
            read_bs_tris(r, nt, nv, g);
        }
        const u32 particles = r.u32_();
        if (particles) r.skip((size_t)nv * 6 + (size_t)nv * 6 + (size_t)nt * 6);
        std::vector<f32> dyn;
        if (dynamic) {
            const u32 n = r.u32_() / 16;
            dyn.resize((size_t)n * 3);
            for (u32 i = 0; i < n; i++) {
                for (int k = 0; k < 3; k++) dyn[i * 3 + k] = r.f32_();
                r.f32_();
            }
        }
        // skinned shapes keep their buffers in the skin partition
        if (!size && skin >= 0 && valid(skin)) {
            Reader ir = block(skin);
            ir.s32_();
            const s32 part = ir.s32_();
            if (valid(part) && type(part) == "NiSkinPartition") {
                Reader pr = block(part);
                pr.u32_();
                const u32 bytes = pr.u32_(), vsize = pr.u32_();
                const u64 pdesc = pr.u64_();
                if (vsize && bytes) {
                    const u32 count = bytes / vsize;
                    BsSkinData sd;
                    read_bs_vertices(pr, count, pdesc, g, &sd);
                    read_bs_partition_tris(skin, part, count, g);
                }
            }
        }
        if (!dyn.empty() && (g.pos.empty() || dyn.size() == g.pos.size())) g.pos = std::move(dyn);
    }

    // The triangles of a skinned shape: each partition's copy, in the shape's own vertex numbering.
    void read_bs_partition_tris(s32 inst, s32 part, u32 nv, GeomData &g) {
        (void)inst;
        std::vector<NifSkinPartition> parts;
        read_partitions(part, nv, 0xffffffffu, parts, &g);
    }

    void read_partitions(s32 part, u32 nv, u32 nb, std::vector<NifSkinPartition> &out, GeomData *tris) {
        Reader pr = block(part);
        const u32 np = pr.u32_();
        if (np > 4096) throw ParseError("bad skin partition count");
        const bool se = out_.bs_version == 100;
        if (se) {
            const u32 bytes = pr.u32_();
            pr.u32_();
            pr.u64_();
            pr.skip(bytes);
        }
        for (u32 p = 0; p < np; p++) {
            NifSkinPartition sp;
            u32 pnv = pr.u16_(), pnt = pr.u16_(), pnb = pr.u16_(), pns = pr.u16_(), pnw = pr.u16_();
            sp.weights_per_vertex = pnw;
            sp.bones.resize(pnb);
            for (auto &v : sp.bones) {
                v = pr.u16_();
                if (v >= nb) throw ParseError("partition bone out of range");
            }
            if (pr.u8_()) {
                sp.vmap.resize(pnv);
                for (auto &v : sp.vmap) {
                    v = pr.u16_();
                    if (v >= nv) throw ParseError("partition vertex map out of range");
                }
            } else {
                for (u32 i = 0; i < pnv; i++) sp.vmap.push_back((u16)i);
            }
            if (pr.u8_()) {
                sp.weights.resize((size_t)pnv * pnw);
                pr.bytes(sp.weights.data(), sp.weights.size() * 4);
            }
            std::vector<u16> lens(pns);
            for (auto &l : lens) l = pr.u16_();
            if (pr.u8_()) {
                if (pns) {
                    for (u32 s = 0; s < pns; s++) {
                        std::vector<u32> st(lens[s]);
                        for (auto &v : st) v = pr.u16_();
                        for (size_t i = 2; i < st.size(); i++) {
                            u32 a = st[i - 2], bb = st[i - 1], c = st[i];
                            if (i & 1) std::swap(bb, c);
                            if (a == bb || bb == c || a == c) { sp.degenerate++; continue; }
                            sp.tris.insert(sp.tris.end(), {a, bb, c});
                        }
                    }
                } else {
                    for (u32 i = 0; i < pnt; i++) {
                        u32 a = pr.u16_(), bb = pr.u16_(), c = pr.u16_();
                        if (a == bb || bb == c || a == c) { sp.degenerate++; continue; }
                        sp.tris.insert(sp.tris.end(), {a, bb, c});
                    }
                }
            }
            // SE writes these in the shape's numbering, with a second copy after them
            auto range = [&] {
                for (u32 t : sp.tris)
                    if (t >= pnv) throw ParseError("partition triangle index out of range");
            };
            if (!se) range();
            if (pr.u8_()) {
                sp.bone_idx.resize((size_t)pnv * pnw);
                pr.bytes(sp.bone_idx.data(), sp.bone_idx.size());
            }
            pr.u16_();  // unknown short (20.2.0.7: present per partition, verified via the block size table)
            if (se) {
                pr.u64_();
                GeomData copy;
                read_bs_tris(pr, pnt, nv, copy);
                if (tris) {
                    tris->tris.insert(tris->tris.end(), copy.tris.begin(), copy.tris.end());
                    tris->raw.insert(tris->raw.end(), copy.raw.begin(), copy.raw.end());
                    tris->degenerate += copy.degenerate;
                }
                if (sp.tris == copy.tris) {
                    std::vector<u32> back(nv, 0xffffffffu);
                    for (u32 i = 0; i < pnv; i++) back[sp.vmap[i]] = i;
                    for (u32 &t : sp.tris) t = t < nv ? back[t] : 0xffffffffu;
                }
                range();
            }
            out.push_back(std::move(sp));
        }
        check_consumed(pr, part);
    }

    // NiGeometryData common part. Returns number of vertices.''')
    # phan doc partition cu trong read_skin dung chung ham moi
    p = N
    import va_se
    with open(f"{va_se.T}/{p}", encoding="utf-8") as f:
        s = f.read()
    a = s.find("        // NiSkinPartition\n        if (valid(part)")
    z = s.find("    void resolve_skin_bones() {")
    if a >= 0 and "read_partitions(part, nv, nb, got, nullptr)" not in s:
        s = s[:a] + """        // NiSkinPartition
        if (valid(part) && type(part) == "NiSkinPartition") {
            std::vector<NifSkinPartition> got;
            read_partitions(part, nv, nb, got, nullptr);
            for (size_t p = 0; p < got.size(); p++) {
                if (p < dism.size()) {
                    got[p].part_flags = dism[p].first;
                    got[p].body_part = dism[p].second;
                }
                sk.parts.push_back(std::move(got[p]));
            }
        }
    }

""" + s[z:]
        with open(f"{va_se.T}/{p}", "w", encoding="utf-8", newline="\n") as f:
            f.write(s)


def apply_psys(edit):
    edit(N, """        s32 data = r.s32_();
        r.s32_();
        u32 nmat = r.u32_();
        if (nmat > 1000) throw ParseError("bad material count");
        r.skip((size_t)nmat * 8);
        r.s32_();  // active material
        r.u8_();   // dirty flag
        s32 shader = -1, alpha = -1;
        if (out_.bs_version > 34) {
            shader = r.s32_();
            alpha = r.s32_();
        }
        if (out_.bs_version >= 83) r.skip(8);  // far begin / far end / near begin / near end (u16 each)
        ps.world_space""", """        s32 data = -1, shader = -1, alpha = -1;
        if (out_.bs_version == 100) {  // Special Edition: bound, skin, shader, alpha, vertex desc, distances, data
            r.skip(16);
            r.s32_();
            shader = r.s32_();
            alpha = r.s32_();
            r.skip(8 + 8);
            data = r.s32_();
        } else {
            data = r.s32_();
            r.s32_();
            u32 nmat = r.u32_();
            if (nmat > 1000) throw ParseError("bad material count");
            r.skip((size_t)nmat * 8);
            r.s32_();  // active material
            r.u8_();   // dirty flag
            if (out_.bs_version > 34) {
                shader = r.s32_();
                alpha = r.s32_();
            }
            if (out_.bs_version >= 83) r.skip(8);  // far begin / far end / near begin / near end (u16 each)
        }
        ps.world_space""")
