#!/usr/bin/env python3
"""bnktool.py - small Wwise SoundBank helper for Dead by Daylight 6.7.2 (Wwise 2021.1, bank version 140).

Needs only Python 3.8+. No other installs.

  python bnktool.py info     BANK.bnk                    version, bank id, project id, media/object counts
  python bnktool.py list     BANK.bnk                    every embedded sound: media id, size, channels, rate
                                                         (+ original file name if BANK.xml sits next to it)
  python bnktool.py extract  BANK.bnk OUT_FOLDER         write every embedded sound as OUT_FOLDER/<id>.wem
  python bnktool.py find     WWISE_FOLDER TEXT           search every bank's .xml (event names, file names, ids)
  python bnktool.py event    WWISE_FOLDER EVENT_NAME     every sound one event can play, and where each one is
  python bnktool.py replace  IN.bnk OUT.bnk ID NEW.wem [ID NEW.wem ...]
                                                         swap embedded sound(s) by media id, write OUT.bnk
  python bnktool.py striphash IN.wem OUT.wem             make a newer-Wwise (2023+) .wem playable in 2021.1
  python bnktool.py fixheader CUSTOM.bnk GAME.bnk        copy the game bank's project id into your custom bank
"""
import os, re, struct, sys


def u32(b, o): return struct.unpack_from("<I", b, o)[0]


class Bank:
    def __init__(self, path):
        self.path = path
        d = open(path, "rb").read()
        self.order, self.raw, o = [], {}, 0
        while o + 8 <= len(d):
            tag, n = d[o:o + 4].decode("latin1"), u32(d, o + 4)
            self.order.append(tag); self.raw[tag] = bytearray(d[o + 8:o + 8 + n]); o += 8 + n
        if "BKHD" not in self.raw: sys.exit(f"{path}: not a Wwise SoundBank")
        self.version, self.bank_id = struct.unpack_from("<II", self.raw["BKHD"], 0)
        self.media = {}                                   # id -> bytes, in DIDX order
        if "DIDX" in self.raw:
            dx, da = self.raw["DIDX"], self.raw["DATA"]
            for i in range(0, len(dx), 12):
                mid, off, sz = struct.unpack_from("<III", dx, i)
                self.media[mid] = bytes(da[off:off + sz])
        self.objs = []                                    # [type, id, bytearray body]
        if "HIRC" in self.raw:
            h = self.raw["HIRC"]; p = 4
            for _ in range(u32(h, 0)):
                t, sz, oid = h[p], u32(h, p + 1), u32(h, p + 5)
                self.objs.append([t, oid, bytearray(h[p + 9:p + 5 + sz])]); p += 5 + sz

    def save(self, path):
        if "HIRC" in self.raw:
            self.raw["HIRC"] = bytearray(struct.pack("<I", len(self.objs)) + b"".join(
                struct.pack("<BII", t, len(b) + 4, i) + b for t, i, b in self.objs))
        if self.media:
            dx, da = bytearray(), bytearray()
            for mid, data in self.media.items():
                while len(da) % 16: da += b"\0"            # Wwise aligns each sound to 16 bytes
                dx += struct.pack("<III", mid, len(da), len(data)); da += data
            self.raw["DIDX"], self.raw["DATA"] = dx, da
        out = b"".join(t.encode("latin1") + struct.pack("<I", len(self.raw[t])) + self.raw[t] for t in self.order)
        open(path, "wb").write(out)


def wem_fmt(w):
    """(codec, channels, sample rate) from a .wem RIFF header, or None"""
    if w[:4] not in (b"RIFF", b"RIFX"): return None
    p = 12
    while p + 8 <= len(w):
        tag, n = w[p:p + 4], u32(w, p + 4)
        if tag == b"fmt ":
            codec, ch, rate = struct.unpack_from("<HHI", w, p + 8)
            return {0xFFFF: "vorbis", 0x0002: "adpcm", 0xFFFE: "pcm", 0x0001: "pcm", 0x3041: "opus"}.get(codec, hex(codec)), ch, rate
        p += 8 + n + (n & 1)
    return None


def xml_names(bank_path):
    x = os.path.splitext(bank_path)[0] + ".xml"
    if not os.path.exists(x): return {}
    t = open(x, encoding="utf-8", errors="ignore").read()
    return {int(i): n for i, n in re.findall(r'<File Id="(\d+)"[^>]*>\s*<ShortName>([^<]+)</ShortName>', t)}


def cmd_info(bank):
    b = Bank(bank); h = b.raw["BKHD"]
    proj = u32(h, 16) if len(h) >= 20 else None
    print(f"bank version {b.version}  (6.7.2 = 140)\nbank id      {b.bank_id}\nproject id   {proj}  (6.7.2 = 1796)")
    print(f"embedded sounds {len(b.media)}\nHIRC objects    {len(b.objs)}")
    if b.version != 140: print("WARNING: not version 140 -> 6.7.2 will refuse to load this bank")


def cmd_list(bank):
    b = Bank(bank); names = xml_names(bank)
    for mid, data in b.media.items():
        f = wem_fmt(data); f = f"{f[0]} {f[1]}ch {f[2]}Hz" if f else "?"
        print(f"{mid:>10}  {len(data):>9} B  {f:<22} {names.get(mid, '')}")
    print(f"{len(b.media)} embedded sounds")


def cmd_extract(bank, out):
    b = Bank(bank); os.makedirs(out, exist_ok=True)
    for mid, data in b.media.items(): open(os.path.join(out, f"{mid}.wem"), "wb").write(data)
    print(f"{len(b.media)} .wem files -> {out}")


def didx_ids(bank_path):
    if not os.path.exists(bank_path): return set()
    d = open(bank_path, "rb").read(); o = 0
    while o + 8 <= len(d):
        tag, n = d[o:o + 4], u32(d, o + 4)
        if tag == b"DIDX": return {u32(d, o + 8 + i) for i in range(0, n, 12)}
        o += 8 + n
    return set()


def cmd_find(folder, text):
    """folder = the WwiseAudio/Windows folder you unpacked (banks + .xml + streamed .wem)"""
    text_l = text.lower(); events, sounds = {}, {}
    loose = {}                                            # id -> path of a streamed .wem
    for root, _, files in os.walk(folder):
        for f in files:
            if f.endswith(".wem") and f[:-4].isdigit(): loose[int(f[:-4])] = os.path.relpath(os.path.join(root, f), folder)
    for root, _, files in os.walk(folder):
        for f in sorted(files):
            if not f.endswith(".xml") or f == "SoundbanksInfo.xml": continue
            bank = os.path.join(root, f[:-4] + ".bnk"); rel = os.path.relpath(bank, folder)
            x = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
            emb = didx_ids(bank)
            for m in re.finditer(r'<Event Id="(\d+)" Name="([^"]+)"', x):
                if text_l in m.group(2).lower() or text == m.group(1):
                    events.setdefault(m.group(2), set()).add(rel)
            for m in re.finditer(r'<File Id="(\d+)" Language="([^"]+)">\s*<ShortName>([^<]+)</ShortName>', x):
                mid = int(m.group(1))
                if not (text_l in m.group(3).lower() or text == m.group(1)): continue
                s = sounds.setdefault(mid, [m.group(3), set()])
                if mid in emb: s[1].add(f"embedded in {rel}")
                elif mid in loose: s[1].add(f"streamed file {loose[mid]}")
    for name, banks in sorted(events.items()):
        print(f"EVENT  {name}   bank: {', '.join(sorted(banks))}")
    for mid, (name, where) in sorted(sounds.items(), key=lambda kv: kv[1][0]):
        print(f"SOUND  {mid}  {name}   {'; '.join(sorted(where)) or 'not found in this folder'}")
    print(f"{len(events)} event(s), {len(sounds)} sound(s)")


def cmd_event(folder, name):
    loose = {}
    for root, _, files in os.walk(folder):
        for f in files:
            if f.endswith(".wem") and f[:-4].isdigit(): loose[int(f[:-4])] = os.path.relpath(os.path.join(root, f), folder)
    found = {}
    for root, _, files in os.walk(folder):
        for f in sorted(files):
            if not f.endswith(".xml") or f == "SoundbanksInfo.xml": continue
            x = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
            m = re.search(r'<Event Id="\d+" Name="%s"[^>]*?(/>|>(.*?)</Event>)' % re.escape(name), x, re.S | re.I)
            if not m: continue
            for fm in re.finditer(r'<File Id="(\d+)"[^>]*>\s*<ShortName>([^<]+)</ShortName>', m.group(2) or ""):
                found[int(fm.group(1))] = fm.group(2)
    if not found: sys.exit(f"no sounds listed for event {name} (check the spelling with: find)")
    embedded = {}
    for root, _, files in os.walk(folder):
        for f in files:
            if f.endswith(".bnk"):
                for mid in didx_ids(os.path.join(root, f)) & set(found):
                    embedded.setdefault(mid, []).append(os.path.relpath(os.path.join(root, f), folder))
    for mid, n in sorted(found.items(), key=lambda kv: kv[1]):
        where = ("embedded in " + ", ".join(embedded[mid])) if mid in embedded else \
                (f"streamed file {loose[mid]}" if mid in loose else "not in this folder")
        print(f"{mid:>10}  {n}   {where}")
    print(f"{len(found)} sound(s)")


def cmd_replace(bank, out, pairs):
    b = Bank(bank)
    if len(pairs) % 2: sys.exit("replace needs ID NEW.wem pairs")
    for i in range(0, len(pairs), 2):
        mid, new = int(pairs[i]), open(pairs[i + 1], "rb").read()
        if mid not in b.media:
            sys.exit(f"{mid} is not embedded in {bank} (streamed? then replace the loose {mid}.wem file instead)")
        old = b.media[mid]
        fo, fn = wem_fmt(old), wem_fmt(new)
        if fn is None: sys.exit(f"{pairs[i + 1]} is not a .wem file")
        if b"hash" in new[12:200]: print(f"WARNING {pairs[i + 1]}: has a 'hash' chunk (Wwise 2023+): run striphash first")
        if fo and fn and fo[:2] != fn[:2]: print(f"WARNING {mid}: was {fo[0]} {fo[1]}ch, new is {fn[0]} {fn[1]}ch")
        # every sound / music track that plays this media stores its size: stream type 0, media id, size
        pat_old = struct.pack("<BII", 0, mid, len(old)); pat_new = struct.pack("<BII", 0, mid, len(new)); n = 0
        for o in b.objs:
            if o[0] in (2, 11) and pat_old in o[2]:
                o[2] = bytearray(bytes(o[2]).replace(pat_old, pat_new)); n += 1
        b.media[mid] = new
        print(f"{mid}: {len(old)} -> {len(new)} bytes, {n} sound object(s) updated")
    if os.path.dirname(out): os.makedirs(os.path.dirname(out), exist_ok=True)
    b.save(out); print(f"saved {out}")


def cmd_striphash(src, dst):
    w = open(src, "rb").read(); out, p = bytearray(w[:12]), 12
    while p + 8 <= len(w):
        tag, n = w[p:p + 4], u32(w, p + 4)
        if tag != b"hash": out += w[p:p + 8 + n + (n & 1)]
        p += 8 + n + (n & 1)
    struct.pack_into("<I", out, 4, len(out) - 8)
    open(dst, "wb").write(out); print(f"{src}: {len(w)} -> {len(out)} bytes -> {dst}")


def cmd_fixheader(custom, game):
    g, c = open(game, "rb").read(), bytearray(open(custom, "rb").read())
    if g[:4] != b"BKHD" or c[:4] != b"BKHD": sys.exit("both files must be .bnk")
    if u32(c, 8) != 140: print(f"WARNING: your bank is version {u32(c, 8)}, 6.7.2 needs 140 (use Wwise 2021.1.x)")
    old, new = u32(c, 24), u32(g, 24)
    struct.pack_into("<I", c, 24, new); open(custom, "wb").write(c)
    print(f"{custom}: project id {old} -> {new}")


if __name__ == "__main__":
    a = sys.argv[1:]
    cmds = {"info": (cmd_info, 1), "list": (cmd_list, 1), "extract": (cmd_extract, 2), "find": (cmd_find, 2), "event": (cmd_event, 2),
            "striphash": (cmd_striphash, 2), "fixheader": (cmd_fixheader, 2)}
    if a and a[0] == "replace" and len(a) >= 5: cmd_replace(a[1], a[2], a[3:])
    elif a and a[0] in cmds and len(a) - 1 == cmds[a[0]][1]: cmds[a[0]][0](*a[1:])
    else: print(__doc__)
