#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Helpers for reading Mini World resource packages directly from an APK."""
import json
import os
import posixpath
import re
import shutil
import zipfile


PKG_MEMBER_RE = re.compile(r"(?:^|/)assets/([^/]+\.pkg)$", re.IGNORECASE)


def is_apk(path):
    """Return True when path is a ZIP APK containing assets/*.pkg."""
    try:
        if not zipfile.is_zipfile(path):
            return False
        with zipfile.ZipFile(path) as zf:
            return any(PKG_MEMBER_RE.search(name) for name in zf.namelist())
    except (OSError, zipfile.BadZipFile):
        return False


def _package_priorities(zf):
    """Read game_setting.json from the APK and return name -> priority."""
    priorities = {}
    try:
        raw = zf.read("assets/game_setting.json")
        setting = json.loads(raw.decode("utf-8-sig"))
    except (KeyError, OSError, UnicodeError, ValueError):
        return priorities

    first = setting.get("m_FirstPkg") or {}
    if first.get("pkgFilePath"):
        priorities[first["pkgFilePath"]] = int(first.get("priority", 0))
    for item in setting.get("m_PkgLists") or []:
        name = item.get("pkgFilePath")
        if name:
            priorities[name] = int(item.get("priority", 0))
    return priorities


def apk_pkg_plan(apk):
    """Return package members from an APK in loader-priority order.

    The 32-bit script package is skipped when the 64-bit game_script.pkg is
    present because both use the same output paths.
    """
    with zipfile.ZipFile(apk) as zf:
        priorities = _package_priorities(zf)
        members = []
        for order, name in enumerate(zf.namelist()):
            match = PKG_MEMBER_RE.search(name)
            if match:
                members.append((name, match.group(1), order))

    filenames = {base.lower() for _member, base, _order in members}
    if "game_script.pkg" in filenames:
        members = [item for item in members if item[1].lower() != "game_script32.pkg"]

    def sort_key(item):
        member, base, order = item
        return (priorities.get(base, 1 << 30), order, member)

    return [item[0] for item in sorted(members, key=sort_key)]


def extract_member(zf, member, destdir):
    """Extract one APK member to destdir and return the local path."""
    base = posixpath.basename(member)
    if not base or ".." in base:
        raise ValueError("非法 APK 资源路径: %s" % member)
    dest = os.path.join(destdir, base)
    with zf.open(member) as src, open(dest, "wb") as out:
        shutil.copyfileobj(src, out, 1024 * 1024)
    return dest
