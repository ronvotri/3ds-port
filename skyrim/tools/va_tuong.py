"""Tuong thap Helgen: rong lam xong dong tac ma tuong chua vo thi lam vo; ghi nhat ky.
python3 -I va_tuong.py <cay_ma>"""
import re
import sys
from pathlib import Path

p = Path(sys.argv[1]) / "engine/quest/quest_ai.c"
s = p.read_text(encoding="utf-8")
if "va_wall_left" in s:
    sys.exit(0)


def doi(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f"quest_ai.c: khong thay dung 1 cho: {old[:60]!r} ({s.count(old)})")
    s = s.replace(old, new)


# 1. hen gio lam vo tuong: chay trong vong cap nhat hoat hinh
mark = s.index("        g->left -= dt;\n        if (g->left > 0.f) continue;")
head = [m for m in re.finditer(r"^[A-Za-z][^\n;]*\([^;]*?\)\s*\{[^\n]*\n", s[:mark], re.M)][-1]
if "dt" not in head.group(0):
    sys.exit("quest_ai.c: ham cap nhat khong co dt: " + head.group(0))
s = (s[:head.start()] + "static u32 va_wall;\nstatic f32 va_wall_left;\nstatic int va_tries;\n" + head.group(0)
     + "    if (va_wall && (va_wall_left -= dt) <= 0.f) {\n"
       '        OSK_LOGI("va: tuong %08x het gio, da vo san=%d", (unsigned)va_wall, osk_quest_door_open(qs, va_wall));\n'
       "        osk_q_door_swing(qs, va_wall);\n"
       "        va_wall = 0;\n"
       "    }\n" + s[head.end():])

# 2. dong tac can: khong bi ket vi rong dau lech cho, va hen gio
doi("if (live_pos(qs, self, &cur) && perch_spot(qs, a->perch, ppos, &ph) && dist3d(cur.pos, ppos) > 256.f) {",
    "if (live_pos(qs, self, &cur) && perch_spot(qs, a->perch, ppos, &ph) && dist3d(cur.pos, ppos) > 256.f && ++va_tries < 6) {\n"
    '                    OSK_LOGI("va: rong con cach cho can %.0f, thu lai %d", dist3d(cur.pos, ppos), va_tries);')
doi("            if (!a->live) osk_q_door_swing(qs, a->perch);\n",
    '            OSK_LOGI("va: rong can tuong %08x live=%d", (unsigned)a->perch, a->live != 0);\n'
    "            va_wall = a->perch, va_wall_left = 2.2f, va_tries = 0;\n"
    "            if (!a->live) osk_q_door_swing(qs, a->perch);\n")
doi("    if (a->flags & OSK_DOORF_WALL) { /* a dragon at the wall it breaks through (its furniture): that comes down, once */\n",
    "    if (a->flags & OSK_DOORF_WALL) { /* a dragon at the wall it breaks through (its furniture): that comes down, once */\n"
    '        OSK_LOGI("va: lam vo tuong %08x (da vo=%d)", (unsigned)ref, osk_quest_door_open(qs, ref));\n')
p.write_text(s, encoding="utf-8", newline="\n")
print("da va tuong:", head.group(0).strip()[:100])
