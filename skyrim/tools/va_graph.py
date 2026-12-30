"""Do thi hoat hinh Havok 64 bit cua ban SE (tools/oskc/prop_graph.cpp): python3 -I va_graph.py <cay_ma>"""
import re
import sys
from pathlib import Path

p = Path(sys.argv[1]) / "tools/oskc/prop_graph.cpp"
s = p.read_text(encoding="utf-8")
if "const bool wide" in s:
    sys.exit(0)


def doi(old, new, so=1):
    global s
    if s.count(old) != so:
        sys.exit(f"prop_graph.cpp: can {so} cho, thay {s.count(old)}: {old[:60]!r}")
    s = s.replace(old, new)


# vi tri cac truong: ban 32 bit (2011) va 64 bit (SE)
a = s.index("// Fields of the 32-bit layout")
b = s.index("struct Graph {")
s = s[:a] + "enum : u32 { ALLOW_SELF = 512 };\n\n" + s[b:]
fields = [("NODE_NAME", 32, 56), ("GENERATOR", 40, 72), ("SM_START", 56, 104), ("ST_ENTER", 40, 64), ("ST_TO", 48, 80),
          ("ST_PLAYS", 52, 88), ("ST_ID", 60, 104), ("TO_EVENT", 40, 48), ("TO_STATE", 44, 52), ("TO_FLAGS", 58, 66),
          ("TO_SIZE", 60, 72), ("CLIP_TRIGGERS", 44, 80), ("CLIP_SPEED", 60, 100), ("CLIP_AT", 68, 108),
          ("CLIP_MODE", 74, 114), ("TRIGGER_SIZE", 16, 32), ("TRIGGER_EVENT", 4, 8), ("TRIGGER_PAY", 8, 16),
          ("TRIGGER_END", 12, 24), ("BODY", 8, 16), ("PROP_SIZE", 8, 16), ("PTR", 4, 8), ("ARRAY", 12, 16)]
doi("    std::vector<std::string> events;\n    const char *plays_what",
    "    std::vector<std::string> events;\n    const bool wide = pk.ptr_size() == 8;\n"
    + "".join(f"    const u32 {n} = wide ? {y} : {x};\n" for n, x, y in fields) + "    const char *plays_what", 1)
doi("pk.array(list + 8, d, n)) return r;", "pk.array(list + BODY, d, n)) return r;")
doi("pk.array(list + 8, d, n)) return \"\";", "pk.array(list + BODY, d, n)) return \"\";")
doi("at + 12 <= e && pk.array(at, d, n)", "at + ARRAY <= e && pk.array(at, d, n)", 2)
doi("pk.ptr(d + i * 4)", "pk.ptr(d + i * PTR)", 2)
doi("pk.s32_at(d + i * 8)", "pk.s32_at(d + i * PROP_SIZE)")
doi("pk.ptr(d + i * 8 + 4)", "pk.ptr(d + i * PROP_SIZE + PTR)")
doi("pk.str(p + 8)", "pk.str(p + BODY)")
doi('        if (p.ptr_size() != 4) { report = f + ": not a 32-bit file"; continue; }\n', "")
doi("p.array(names[0] + 8, at, n)", "p.array(names[0] + look.BODY, at, n)")
doi("p.str(at + i * 4)", "p.str(at + i * look.PTR)")
for n in ("CLIP_MODE", "CLIP_SPEED", "CLIP_AT", "CLIP_TRIGGERS", "TRIGGER_SIZE"):
    s = re.sub(rf"(?<=o \+ ){n}\b|(?<=k \* ){n}\b", "g." + n, s)
doi("p.array(t + 8, d, n)", "p.array(t + g.BODY, d, n)")
doi("p.ptr(d + k * g.TRIGGER_SIZE + 8)", "p.ptr(d + k * g.TRIGGER_SIZE + g.TRIGGER_PAY)")
doi("p.s32_at(d + k * g.TRIGGER_SIZE + 4)", "p.s32_at(d + k * g.TRIGGER_SIZE + g.TRIGGER_EVENT)")
doi("p.u8_at(d + k * g.TRIGGER_SIZE + 12)", "p.u8_at(d + k * g.TRIGGER_SIZE + g.TRIGGER_END)")
doi("p.str(q + 8)", "p.str(q + g.BODY)")
p.write_text(s, encoding="utf-8", newline="\n")
print("da va do thi 64 bit")
