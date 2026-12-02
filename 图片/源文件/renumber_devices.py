"""Renumber chapter-3 device figure folders/files to a gapless sequence.

Each device keeps a folder; within it the photo and the parameter sheet get
consecutive figure numbers, and the datasheet PDF follows the parameter sheet.
"""
import os, re, subprocess, sys

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "素材原始")

# old folder no, new folder no, device, {file-name tail: new number}
PLAN = [
    ("18", "18", "主控", {"照片": "18", "参数": "19", "datasheet": "19"}),
    ("20", "21", "真空泵", {"照片": "21", "参数": "22", "datasheet": "22"}),
    ("22", "24", "吸盘", {"照片": "24", "参数": "25", "datasheet": "25"}),
    ("24", "27", "电磁阀", {"照片": "27", "参数": "28", "datasheet": "28"}),
    ("26", "29", "压力", {"照片": "29", "参数": "30", "datasheet": "30"}),
    ("28", "31", "称重", {"照片": "31", "参数": "32", "datasheet": "32", "称重传感器": "32"}),
    ("30", "33", "IMU", {"照片": "33", "参数": "34", "datasheet": "34"}),
    ("32", "35", "电流", {"照片": "35", "参数": "36", "datasheet": "36"}),
    ("34", "37", "OLED", {"照片": "37", "参数": "38", "datasheet": "38"}),
    ("36", "39", "RS485", {"照片": "39", "参数": "40", "datasheet": "40"}),
    ("38", "41", "WiFi", {"照片": "41", "参数": "42", "datasheet": "42"}),
    ("40", "43", "电池", {"照片": "43", "参数": "44", "datasheet": "44"}),
    ("42", "45", "DCDC", {"照片": "45", "参数": "46", "datasheet": "46"}),
    ("44", "47", "继电器", {"照片": "47", "参数": "48", "datasheet": "48"}),
    ("46", "49", "制动", {"": "49", "参数": "49"}),
]


def sh(*a):
    r = subprocess.run(a, capture_output=True)
    if r.returncode:
        print("FAIL", a, r.stderr.decode("utf-8", "replace").strip())
        sys.exit(1)


def main(dry=False):
    for old_d, new_d, dev, mapping in sorted(PLAN, key=lambda x: int(x[0]), reverse=True):
        od, nd = "3-%s_%s" % (old_d, dev), "3-%s_%s" % (new_d, dev)
        op = os.path.join(BASE, od)
        dst = os.path.join(BASE, nd)
        if not os.path.isdir(op):
            if not os.path.isdir(dst):
                print("SKIP missing dir", od)
                continue
            print("RESUME", nd)
            op, dst = dst, dst
        if od != nd and os.path.isdir(os.path.join(BASE, od)):
            print("dir %s -> %s" % (od, nd))
            if not dry:
                sh("git", "mv", op, dst)
        elif od == nd:
            dst = op
        names = sorted(os.listdir(op if dry else dst))
        for name in names:
            m = re.match(r'^3-\d{1,2}_(.+)$', name)
            if not m:
                continue
            stem, ext = os.path.splitext(m.group(1))
            if stem == dev:
                key = ""
            elif stem.startswith(dev + "_"):
                key = stem[len(dev) + 1:]
            else:
                continue
            if key not in mapping:
                print("  ?? unmapped", name)
                continue
            target = "3-%s_%s%s" % (mapping[key], stem, ext)
            if target == name:
                continue
            print("  %s -> %s" % (name, target))
            if not dry:
                os.rename(os.path.join(dst, name), os.path.join(dst, target))


if __name__ == "__main__":
    main("--dry" in sys.argv)
