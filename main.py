import atexit
import base64
import ctypes
import hashlib
import json
import os
import queue
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
from tkinter import filedialog


def _unblock_bundled_files():
    if os.name != "nt" or not getattr(sys, "frozen", False):
        return
    roots = {os.path.dirname(sys.executable)}
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        roots.add(meipass)
    for base in roots:
        for root, _, files in os.walk(base):
            for name in files:
                if name.lower().endswith((".dll", ".pyd", ".exe")):
                    try:
                        os.remove(os.path.join(root, name) + ":Zone.Identifier")
                    except OSError:
                        pass


_unblock_bundled_files()

ZARCHIVE_MAGIC = 0x169F52D6
ZARCHIVE_VERSION = 0x61BF3A01
ZARCHIVE_FOOTER_SIZE = 144

ELF_MAGIC = b"\x7fELF"
PS4_SELF_MAGIC = b"\x4f\x15\x3d\x1d"
PS5_SELF_MAGIC = b"\x54\x14\xf5\xee"
PS3_SELF_MAGIC = b"SCE\x00"

PRIORITY_FLAGS = {
    "below_normal": 0x00004000,
    "normal": 0x00000020,
    "high": 0x00000080,
}


class _DialogWorker:
    def __init__(self):
        self._req_q = queue.Queue()
        self._busy = threading.Lock()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        root = None
        while True:
            kind, kwargs, reply_q = self._req_q.get()
            try:
                if root is None:
                    root = tk.Tk()
                    root.withdraw()
                    root.overrideredirect(True)
                    root.geometry("0x0+0+0")
                root.attributes("-topmost", True)
                root.update_idletasks()
                if kind == "folder":
                    res = filedialog.askdirectory(parent=root, **kwargs)
                elif kind == "open":
                    res = filedialog.askopenfilename(parent=root, **kwargs)
                elif kind == "save":
                    res = filedialog.asksaveasfilename(parent=root, **kwargs)
                else:
                    res = ""
                root.attributes("-topmost", False)
                root.update_idletasks()
                reply_q.put((True, os.path.normpath(res) if res else ""))
            except Exception as exc:
                reply_q.put((False, str(exc)))

    def ask(self, kind, **kwargs):
        if not self._busy.acquire(blocking=False):
            return ""
        try:
            reply_q = queue.Queue(maxsize=1)
            self._req_q.put((kind, kwargs, reply_q))
            ok, val = reply_q.get()
            if not ok:
                raise RuntimeError(val)
            return val
        finally:
            self._busy.release()


class IO_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("ReadOperationCount", ctypes.c_ulonglong),
        ("WriteOperationCount", ctypes.c_ulonglong),
        ("OtherOperationCount", ctypes.c_ulonglong),
        ("ReadTransferCount", ctypes.c_ulonglong),
        ("WriteTransferCount", ctypes.c_ulonglong),
        ("OtherTransferCount", ctypes.c_ulonglong),
    ]


def _get_process_io(proc):
    if os.name != "nt" or proc is None:
        return None
    try:
        counters = IO_COUNTERS()
        ok = ctypes.windll.kernel32.GetProcessIoCounters(
            int(proc._handle), ctypes.byref(counters)
        )
        if ok:
            return counters.ReadTransferCount, counters.WriteTransferCount
    except Exception:
        pass
    return None


def _resource_path(*parts):
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            p = os.path.join(meipass, *parts)
            if os.path.exists(p):
                return p
        return os.path.join(os.path.dirname(sys.executable), *parts)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), *parts)


def _find_zarchive_exe():
    candidates = [
        _resource_path("bin", "zarchive.exe"),
        os.path.join(os.path.dirname(sys.executable), "bin", "zarchive.exe"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin", "zarchive.exe"),
        shutil.which("zarchive.exe") or "",
        shutil.which("zarchive") or "",
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def _sanitize_filename(name):
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", (name or "")).strip(" .")
    return cleaned or "game"


def _parse_param_sfo(sfo_path):
    result = {}
    try:
        with open(sfo_path, "rb") as f:
            data = f.read()
        if len(data) < 20 or data[:4] != b"\x00PSF":
            return result
        key_table_start, data_table_start, entry_count = struct.unpack_from("<III", data, 8)
        for i in range(entry_count):
            off = 20 + i * 16
            if off + 16 > len(data):
                break
            key_off, data_fmt, data_len, _, data_off = struct.unpack_from("<HHIII", data, off)
            k_start = key_table_start + key_off
            k_end = data.find(b"\x00", k_start)
            if k_end == -1:
                continue
            key = data[k_start:k_end].decode("utf-8", errors="ignore")
            v_start = data_table_start + data_off
            v_end = v_start + data_len
            if data_fmt == 0x0204 and v_end <= len(data):
                result[key] = data[v_start:v_end].rstrip(b"\x00").decode("utf-8", errors="ignore")
    except OSError:
        pass
    return result


def _parse_param_json(json_path):
    info = {}
    try:
        with open(json_path, "r", encoding="utf-8", errors="ignore") as f:
            data = json.load(f)
        info["title_id"] = data.get("titleId") or ""
        info["version"] = data.get("contentVersion") or data.get("masterVersion") or ""
        info["sdk"] = data.get("sdkVersion") or ""
        loc = data.get("localizedParameters") or {}
        default_lang = loc.get("defaultLanguage") or "en-US"
        title = ""
        if isinstance(loc.get(default_lang), dict):
            title = loc[default_lang].get("titleName") or ""
        if not title:
            for val in loc.values():
                if isinstance(val, dict) and val.get("titleName"):
                    title = val["titleName"]
                    break
        info["title"] = title
    except (OSError, ValueError):
        pass
    return info


def _inspect_eboot(folder):
    for rel in ("eboot.bin", os.path.join("app0", "eboot.bin")):
        path = os.path.join(folder, rel)
        if os.path.isfile(path):
            try:
                with open(path, "rb") as f:
                    magic = f.read(4)
                if magic == ELF_MAGIC:
                    return {"status": "decrypted", "kind": "ELF", "path": rel}
                if magic == PS5_SELF_MAGIC:
                    return {"status": "encrypted", "kind": "PS5 SELF", "path": rel}
                if magic == PS4_SELF_MAGIC:
                    return {"status": "encrypted", "kind": "PS4 SELF", "path": rel}
                if magic == PS3_SELF_MAGIC:
                    return {"status": "encrypted", "kind": "PS3 SELF", "path": rel}
                return {"status": "unknown", "kind": magic.hex().upper(), "path": rel}
            except OSError:
                return {"status": "unreadable", "kind": "", "path": rel}
    return {"status": "missing", "kind": "", "path": ""}


def _read_icon_data_uri(folder):
    for rel in (os.path.join("sce_sys", "icon0.png"), os.path.join("app0", "sce_sys", "icon0.png")):
        path = os.path.join(folder, rel)
        if os.path.isfile(path):
            try:
                if os.path.getsize(path) <= 5 * 1024 * 1024:
                    with open(path, "rb") as f:
                        b64 = base64.b64encode(f.read()).decode("ascii")
                    return f"data:image/png;base64,{b64}"
            except OSError:
                pass
    return ""


def inspect_game_folder(folder_path):
    if not folder_path or not os.path.isdir(folder_path):
        return {"ok": False, "error": "INVALID_FOLDER"}

    total_bytes = 0
    file_count = 0
    dir_count = 0
    largest = []

    for root, dirs, files in os.walk(folder_path):
        dir_count += len(dirs)
        for name in files:
            file_count += 1
            full = os.path.join(root, name)
            try:
                sz = os.path.getsize(full)
                total_bytes += sz
                if len(largest) < 5 or sz > largest[-1][0]:
                    largest.append((sz, os.path.relpath(full, folder_path)))
                    largest.sort(key=lambda x: x[0], reverse=True)
                    largest = largest[:5]
            except OSError:
                pass

    meta = {"title": "", "title_id": "", "version": "", "sdk": "", "param_type": "missing"}
    for rel in (os.path.join("sce_sys", "param.json"), os.path.join("app0", "sce_sys", "param.json")):
        p = os.path.join(folder_path, rel)
        if os.path.isfile(p):
            parsed = _parse_param_json(p)
            meta.update(parsed)
            meta["param_type"] = "param.json"
            break

    if meta["param_type"] == "missing":
        for rel in (os.path.join("sce_sys", "param.sfo"), os.path.join("app0", "sce_sys", "param.sfo")):
            p = os.path.join(folder_path, rel)
            if os.path.isfile(p):
                sfo = _parse_param_sfo(p)
                meta["title"] = sfo.get("TITLE", "")
                meta["title_id"] = sfo.get("TITLE_ID", "")
                meta["version"] = sfo.get("APP_VER") or sfo.get("VERSION") or ""
                meta["param_type"] = "param.sfo"
                break

    eboot = _inspect_eboot(folder_path)
    icon = _read_icon_data_uri(folder_path)
    folder_name = os.path.basename(os.path.normpath(folder_path))

    if meta["title"] and meta["title_id"]:
        suggested_base = _sanitize_filename(f"{meta['title']} [{meta['title_id']}]")
    elif meta["title"]:
        suggested_base = _sanitize_filename(meta["title"])
    else:
        suggested_base = _sanitize_filename(folder_name)

    parent_dir = os.path.dirname(os.path.normpath(folder_path))
    suggested_zar_auto = os.path.join(parent_dir, f"{suggested_base}.zar")
    suggested_zar_plain = os.path.join(parent_dir, f"{_sanitize_filename(folder_name)}.zar")

    return {
        "ok": True,
        "path": folder_path,
        "folder_name": folder_name,
        "total_bytes": total_bytes,
        "file_count": file_count,
        "dir_count": dir_count,
        "title": meta["title"],
        "title_id": meta["title_id"],
        "version": meta["version"],
        "sdk": meta["sdk"],
        "param_type": meta["param_type"],
        "eboot": eboot,
        "icon": icon,
        "largest_files": [{"size": s, "path": p} for s, p in largest],
        "suggested_zar_auto": suggested_zar_auto,
        "suggested_zar_plain": suggested_zar_plain,
    }


def read_zar_footer(zar_path):
    if not zar_path or not os.path.isfile(zar_path):
        return {"ok": False, "error": "FILE_NOT_FOUND"}
    actual_size = os.path.getsize(zar_path)
    if actual_size < ZARCHIVE_FOOTER_SIZE:
        return {"ok": False, "error": "TOO_SMALL", "size": actual_size}
    try:
        with open(zar_path, "rb") as f:
            f.seek(-ZARCHIVE_FOOTER_SIZE, os.SEEK_END)
            footer = f.read(ZARCHIVE_FOOTER_SIZE)
        sec = struct.unpack_from(">12Q", footer, 0)
        sha256_hex = footer[96:128].hex()
        declared_size, version, magic = struct.unpack_from(">QII", footer, 128)
        if magic != ZARCHIVE_MAGIC:
            return {"ok": False, "error": "BAD_MAGIC", "size": actual_size}
        if version != ZARCHIVE_VERSION:
            return {"ok": False, "error": "BAD_VERSION", "size": actual_size}
        truncated = declared_size != actual_size
        node_count = sec[7] // 16
        return {
            "ok": not truncated,
            "error": "SIZE_MISMATCH" if truncated else "",
            "path": zar_path,
            "name": os.path.basename(zar_path),
            "size": actual_size,
            "declared_size": declared_size,
            "sha256": sha256_hex,
            "sections": {
                "compressed_data": sec[1],
                "offset_records": sec[3],
                "names": sec[5],
                "file_tree": sec[7],
                "meta_dir": sec[9],
                "meta_data": sec[11],
            },
            "node_count": max(0, node_count - 1),
        }
    except OSError as exc:
        return {"ok": False, "error": str(exc), "size": actual_size}


def verify_zar_sha256(zar_path, on_progress=None, is_cancelled=None):
    info = read_zar_footer(zar_path)
    if not info.get("ok"):
        return {"ok": False, "match": False, "error": info.get("error", "INVALID_ZAR"), "info": info}

    total_size = info["size"]
    body_end = total_size - ZARCHIVE_FOOTER_SIZE
    h = hashlib.sha256()
    processed = 0
    chunk_size = 4 * 1024 * 1024
    start_ts = time.monotonic()

    with open(zar_path, "rb") as f:
        while processed < body_end:
            if is_cancelled and is_cancelled():
                return {"ok": False, "cancelled": True, "match": False, "info": info}
            to_read = min(chunk_size, body_end - processed)
            buf = f.read(to_read)
            if not buf:
                break
            h.update(buf)
            processed += len(buf)
            if on_progress:
                elapsed = max(0.001, time.monotonic() - start_ts)
                on_progress(processed, total_size, processed / elapsed)

        footer = bytearray(f.read(ZARCHIVE_FOOTER_SIZE))
        footer[96:128] = b"\x00" * 32
        h.update(footer)
        processed += len(footer)

    computed = h.hexdigest()
    expected = info["sha256"]
    if on_progress:
        elapsed = max(0.001, time.monotonic() - start_ts)
        on_progress(total_size, total_size, total_size / elapsed)

    return {
        "ok": True,
        "match": computed == expected,
        "computed_sha256": computed,
        "expected_sha256": expected,
        "info": info,
    }


class KytyZARApi:
    def __init__(self):
        self._lock = threading.Lock()
        self._proc = None
        self._cancel_flag = False
        self._logs = []
        self._dropped = []
        self._dialogs = _DialogWorker()
        self._state = self._make_idle_state()

    def _make_idle_state(self):
        return {
            "running": False,
            "mode": "",
            "phase": "idle",
            "progress": 0.0,
            "speed_bps": 0,
            "processed_bytes": 0,
            "total_bytes": 0,
            "output_bytes": 0,
            "elapsed": 0.0,
            "eta": -1,
            "source": "",
            "target": "",
            "saved_bytes": 0,
            "saved_pct": 0.0,
            "verified": None,
            "computed_sha256": "",
            "expected_sha256": "",
            "error": "",
            "queue_index": 0,
            "queue_total": 0,
            "queue_items": [],
        }

    def _log(self, msg):
        ts = time.strftime("%H:%M:%S")
        with self._lock:
            self._logs.append(f"[{ts}] {msg}")
            if len(self._logs) > 300:
                self._logs = self._logs[-300:]

    def _update(self, **kwargs):
        with self._lock:
            self._state.update(kwargs)

    def _push_drop(self, paths):
        items = []
        for raw in paths:
            p = os.path.normpath(raw)
            if os.path.exists(p):
                items.append({
                    "path": p,
                    "is_dir": os.path.isdir(p),
                    "is_zar": os.path.isfile(p) and p.lower().endswith(".zar"),
                })
        if items:
            with self._lock:
                self._dropped.extend(items)
            self._log(f"Dropped {len(items)} item(s).")

    def get_env_info(self):
        exe = _find_zarchive_exe()
        return {
            "engine_ok": bool(exe),
            "engine_path": exe or "",
            "version": "0.9.5",
        }

    def get_state(self):
        with self._lock:
            data = dict(self._state)
            data["queue_items"] = [dict(x) for x in self._state["queue_items"]]
            data["logs"] = list(self._logs)
            data["dropped"] = list(self._dropped)
            self._dropped.clear()
            return data

    def clear_logs(self):
        with self._lock:
            self._logs = []
        return {"ok": True}

    def pick_folder(self):
        try:
            return self._dialogs.ask("folder", title="Select Folder", mustexist=True)
        except Exception as exc:
            self._log(f"Folder dialog error: {exc}")
            return ""

    def pick_zar_file(self):
        try:
            return self._dialogs.ask(
                "open",
                title="Select ZArchive (.zar)",
                filetypes=[("ZArchive", "*.zar"), ("All files", "*.*")],
            )
        except Exception as exc:
            self._log(f"Open dialog error: {exc}")
            return ""

    def pick_save_zar(self, suggested_path=""):
        try:
            directory = os.path.dirname(suggested_path) if suggested_path else ""
            filename = os.path.basename(suggested_path) if suggested_path else "game.zar"
            kwargs = {
                "title": "Save ZArchive",
                "defaultextension": ".zar",
                "initialfile": filename,
                "filetypes": [("ZArchive", "*.zar"), ("All files", "*.*")],
            }
            if directory and os.path.isdir(directory):
                kwargs["initialdir"] = directory
            path = self._dialogs.ask("save", **kwargs)
            if path and not path.lower().endswith(".zar"):
                path += ".zar"
            return path
        except Exception as exc:
            self._log(f"Save dialog error: {exc}")
            return ""

    def open_in_explorer(self, path):
        if not path or not os.path.exists(path):
            return {"ok": False}
        try:
            if os.name == "nt":
                if os.path.isfile(path):
                    subprocess.Popen(["explorer", f"/select,{os.path.normpath(path)}"])
                else:
                    os.startfile(os.path.normpath(path))
            return {"ok": True}
        except OSError:
            return {"ok": False}

    def inspect_folder(self, folder_path):
        return inspect_game_folder(folder_path)

    def inspect_zar(self, zar_path):
        return read_zar_footer(zar_path)

    def cancel_job(self):
        with self._lock:
            self._cancel_flag = True
            proc = self._proc
        if proc and proc.poll() is None:
            try:
                proc.terminate()
            except OSError:
                pass
        self._log("Cancel requested.")
        return {"ok": True}

    def shutdown(self):
        with self._lock:
            self._cancel_flag = True
            proc = self._proc
        if proc and proc.poll() is None:
            try:
                proc.kill()
            except OSError:
                pass

    def _run_zarchive(self, src, dst, total_bytes, priority, is_pack):
        exe = _find_zarchive_exe()
        if not exe:
            raise RuntimeError("zarchive.exe not found.")

        creationflags = 0
        if os.name == "nt":
            creationflags = 0x08000000 | PRIORITY_FLAGS.get(priority, PRIORITY_FLAGS["normal"])

        proc = subprocess.Popen(
            [exe, src, dst],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=creationflags,
        )
        with self._lock:
            self._proc = proc

        output_lines = []

        def _drain():
            try:
                for line in proc.stdout:
                    s = line.strip()
                    if s:
                        output_lines.append(s)
                        self._log(f"zarchive: {s}")
            except Exception:
                pass

        reader = threading.Thread(target=_drain, daemon=True)
        reader.start()

        start_ts = time.monotonic()
        prev_read = 0
        prev_ts = start_ts

        while proc.poll() is None:
            now = time.monotonic()
            elapsed = now - start_ts
            io = _get_process_io(proc)
            if io:
                read_bytes, write_bytes = io
                dt = max(0.05, now - prev_ts)
                speed = max(0, (read_bytes - prev_read) / dt)
                prev_read = read_bytes
                prev_ts = now
                pct = min(99.0, (read_bytes / total_bytes) * 100.0) if total_bytes > 0 else 0.0
                eta = int((total_bytes - read_bytes) / speed) if speed > 1024 and total_bytes > read_bytes else -1
                out_sz = os.path.getsize(dst) if (is_pack and os.path.isfile(dst)) else write_bytes
                self._update(
                    progress=round(pct, 1),
                    speed_bps=int(speed),
                    processed_bytes=min(read_bytes, total_bytes),
                    output_bytes=out_sz,
                    elapsed=round(elapsed, 1),
                    eta=eta,
                )
            else:
                self._update(elapsed=round(elapsed, 1))
            time.sleep(0.25)

        reader.join(timeout=2.0)
        rc = proc.returncode
        with self._lock:
            self._proc = None

        if self._cancel_flag:
            if is_pack and os.path.isfile(dst):
                try:
                    os.remove(dst)
                    self._log(f"Removed partial archive: {dst}")
                except OSError:
                    pass
            return "cancelled", ""

        if rc != 0:
            err_msg = output_lines[-1] if output_lines else f"zarchive exited with code {rc}"
            return "error", err_msg
        return "ok", ""

    def start_pack_batch(self, items, options):
        with self._lock:
            if self._state["running"]:
                return {"ok": False, "error": "JOB_ALREADY_RUNNING"}
            if not items:
                return {"ok": False, "error": "EMPTY_QUEUE"}
            self._cancel_flag = False
            q_items = [
                {
                    "source": it["source"],
                    "target": it["target"],
                    "name": os.path.basename(os.path.normpath(it["source"])),
                    "status": "pending",
                    "saved_bytes": 0,
                    "saved_pct": 0.0,
                    "error": "",
                }
                for it in items
            ]
            self._state = self._make_idle_state()
            self._state.update(
                running=True,
                mode="pack",
                phase="preparing",
                queue_total=len(q_items),
                queue_items=q_items,
            )

        t = threading.Thread(target=self._worker_pack_batch, args=(q_items, options or {}), daemon=True)
        t.start()
        return {"ok": True}

    def _worker_pack_batch(self, q_items, options):
        verify_after = bool(options.get("verify_after", True))
        overwrite = bool(options.get("overwrite", False))
        delete_source = bool(options.get("delete_source", False))
        open_when_done = bool(options.get("open_when_done", False))
        priority = options.get("priority", "normal")

        if delete_source:
            verify_after = True

        total_orig_all = 0
        total_out_all = 0
        last_target = ""

        try:
            for idx, item in enumerate(q_items):
                if self._cancel_flag:
                    break

                src = item["source"]
                dst = item["target"]
                item["status"] = "packing"
                self._update(
                    queue_index=idx + 1,
                    queue_items=q_items,
                    source=src,
                    target=dst,
                    phase="packing",
                    progress=0.0,
                    speed_bps=0,
                    eta=-1,
                    verified=None,
                    error="",
                )
                self._log(f"Packing [{idx + 1}/{len(q_items)}]: {src} -> {dst}")

                if not os.path.isdir(src):
                    item["status"] = "error"
                    item["error"] = "Source folder not found."
                    self._log(f"Error: {item['error']}")
                    continue

                if os.path.exists(dst):
                    if overwrite:
                        try:
                            os.remove(dst)
                        except OSError as exc:
                            item["status"] = "error"
                            item["error"] = f"Cannot overwrite target: {exc}"
                            continue
                    else:
                        item["status"] = "error"
                        item["error"] = "Target file already exists."
                        self._log(f"Skipped: target exists ({dst})")
                        continue

                dst_dir = os.path.dirname(dst)
                if dst_dir:
                    os.makedirs(dst_dir, exist_ok=True)

                info = inspect_game_folder(src)
                total_bytes = info.get("total_bytes", 0)
                if total_bytes <= 0:
                    item["status"] = "error"
                    item["error"] = "Source folder is empty."
                    continue

                self._update(total_bytes=total_bytes, processed_bytes=0, output_bytes=0)
                status, err = self._run_zarchive(src, dst, total_bytes, priority, is_pack=True)

                if status == "cancelled":
                    item["status"] = "cancelled"
                    self._update(running=False, phase="cancelled", queue_items=q_items)
                    return

                if status != "ok":
                    item["status"] = "error"
                    item["error"] = err
                    self._log(f"Pack failed: {err}")
                    continue

                out_size = os.path.getsize(dst) if os.path.isfile(dst) else 0
                saved = total_bytes - out_size
                saved_pct = (saved / total_bytes) * 100.0 if total_bytes > 0 else 0.0

                verified = None
                if verify_after:
                    item["status"] = "verifying"
                    self._update(phase="verifying", progress=0.0, queue_items=q_items)
                    self._log(f"Verifying SHA-256: {dst}")

                    def _on_v_prog(done, tot, spd):
                        pct = (done / tot) * 100.0 if tot > 0 else 0.0
                        eta = int((tot - done) / spd) if spd > 1024 and tot > done else -1
                        self._update(
                            progress=round(pct, 1),
                            speed_bps=int(spd),
                            processed_bytes=done,
                            total_bytes=tot,
                            eta=eta,
                        )

                    vres = verify_zar_sha256(dst, on_progress=_on_v_prog, is_cancelled=lambda: self._cancel_flag)
                    if vres.get("cancelled"):
                        item["status"] = "cancelled"
                        self._update(running=False, phase="cancelled", queue_items=q_items)
                        return
                    verified = bool(vres.get("match"))
                    self._update(
                        verified=verified,
                        computed_sha256=vres.get("computed_sha256", ""),
                        expected_sha256=vres.get("expected_sha256", ""),
                    )
                    if not verified:
                        item["status"] = "error"
                        item["error"] = "SHA-256 verification failed."
                        self._log("Verification FAILED.")
                        continue
                    self._log("SHA-256 verified OK.")

                if delete_source and verified:
                    try:
                        shutil.rmtree(src)
                        self._log(f"Deleted verified source folder: {src}")
                    except OSError as exc:
                        self._log(f"Warning: could not delete source folder: {exc}")

                total_orig_all += total_bytes
                total_out_all += out_size
                last_target = dst
                item["status"] = "done"
                item["saved_bytes"] = saved
                item["saved_pct"] = round(saved_pct, 1)
                self._update(
                    progress=100.0,
                    output_bytes=out_size,
                    saved_bytes=saved,
                    saved_pct=round(saved_pct, 1),
                    queue_items=q_items,
                )
                self._log(f"Completed: {os.path.basename(dst)} ({round(saved_pct, 1)}% saved)")

            any_err = any(x["status"] == "error" for x in q_items)
            all_err = all(x["status"] == "error" for x in q_items)
            final_saved = total_orig_all - total_out_all
            final_pct = (final_saved / total_orig_all) * 100.0 if total_orig_all > 0 else 0.0
            final_phase = "error" if all_err else ("done_with_errors" if any_err else "done")
            first_err = next((x["error"] for x in q_items if x["error"]), "")

            self._update(
                running=False,
                phase=final_phase,
                progress=100.0 if not all_err else 0.0,
                saved_bytes=final_saved,
                saved_pct=round(final_pct, 1),
                error=first_err if all_err else "",
                queue_items=q_items,
            )

            if open_when_done and last_target and os.path.exists(last_target):
                self.open_in_explorer(last_target)

        except Exception as exc:
            self._log(f"Unexpected error: {exc}")
            self._update(running=False, phase="error", error=str(exc), queue_items=q_items)

    def start_extract(self, zar_path, output_dir, options):
        with self._lock:
            if self._state["running"]:
                return {"ok": False, "error": "JOB_ALREADY_RUNNING"}
            self._cancel_flag = False
            self._state = self._make_idle_state()
            self._state.update(
                running=True,
                mode="extract",
                phase="preparing",
                source=zar_path,
                target=output_dir,
            )

        t = threading.Thread(
            target=self._worker_extract, args=(zar_path, output_dir, options or {}), daemon=True
        )
        t.start()
        return {"ok": True}

    def _worker_extract(self, zar_path, output_dir, options):
        verify_before = bool(options.get("verify_before", True))
        create_subfolder = bool(options.get("create_subfolder", True))
        open_when_done = bool(options.get("open_when_done", False))
        priority = options.get("priority", "normal")

        try:
            footer = read_zar_footer(zar_path)
            if not footer.get("ok"):
                err = footer.get("error", "Invalid ZArchive file.")
                self._update(running=False, phase="error", error=err)
                return

            if verify_before:
                self._update(phase="verifying", progress=0.0)
                self._log(f"Verifying SHA-256 before extract: {zar_path}")

                def _on_v_prog(done, tot, spd):
                    pct = (done / tot) * 100.0 if tot > 0 else 0.0
                    eta = int((tot - done) / spd) if spd > 1024 and tot > done else -1
                    self._update(
                        progress=round(pct, 1),
                        speed_bps=int(spd),
                        processed_bytes=done,
                        total_bytes=tot,
                        eta=eta,
                    )

                vres = verify_zar_sha256(zar_path, on_progress=_on_v_prog, is_cancelled=lambda: self._cancel_flag)
                if vres.get("cancelled"):
                    self._update(running=False, phase="cancelled")
                    return
                if not vres.get("match"):
                    self._update(
                        running=False,
                        phase="error",
                        verified=False,
                        error="Archive SHA-256 mismatch. File may be corrupted.",
                    )
                    self._log("Extract aborted: SHA-256 mismatch.")
                    return
                self._update(verified=True)
                self._log("SHA-256 verified OK.")

            final_dir = output_dir
            if create_subfolder:
                stem = os.path.splitext(os.path.basename(zar_path))[0]
                final_dir = os.path.join(output_dir, stem)

            os.makedirs(final_dir, exist_ok=True)
            self._update(
                target=final_dir,
                phase="extracting",
                progress=0.0,
                total_bytes=footer["size"],
                processed_bytes=0,
            )
            self._log(f"Extracting: {zar_path} -> {final_dir}")

            status, err = self._run_zarchive(zar_path, final_dir, footer["size"], priority, is_pack=False)
            if status == "cancelled":
                self._update(running=False, phase="cancelled")
                return
            if status != "ok":
                self._update(running=False, phase="error", error=err)
                self._log(f"Extract failed: {err}")
                return

            self._update(running=False, phase="done", progress=100.0)
            self._log(f"Extracted to: {final_dir}")
            if open_when_done:
                self.open_in_explorer(final_dir)

        except Exception as exc:
            self._log(f"Unexpected error: {exc}")
            self._update(running=False, phase="error", error=str(exc))

    def start_verify(self, zar_path):
        with self._lock:
            if self._state["running"]:
                return {"ok": False, "error": "JOB_ALREADY_RUNNING"}
            self._cancel_flag = False
            self._state = self._make_idle_state()
            self._state.update(
                running=True,
                mode="verify",
                phase="verifying",
                source=zar_path,
            )

        t = threading.Thread(target=self._worker_verify, args=(zar_path,), daemon=True)
        t.start()
        return {"ok": True}

    def _worker_verify(self, zar_path):
        try:
            self._log(f"Running full SHA-256 check: {zar_path}")

            def _on_prog(done, tot, spd):
                pct = (done / tot) * 100.0 if tot > 0 else 0.0
                eta = int((tot - done) / spd) if spd > 1024 and tot > done else -1
                self._update(
                    progress=round(pct, 1),
                    speed_bps=int(spd),
                    processed_bytes=done,
                    total_bytes=tot,
                    eta=eta,
                )

            res = verify_zar_sha256(zar_path, on_progress=_on_prog, is_cancelled=lambda: self._cancel_flag)
            if res.get("cancelled"):
                self._update(running=False, phase="cancelled")
                return
            if not res.get("ok"):
                self._update(running=False, phase="error", error=res.get("error", "Verification error"))
                return

            matched = bool(res.get("match"))
            self._update(
                running=False,
                phase="done" if matched else "error",
                progress=100.0,
                verified=matched,
                computed_sha256=res.get("computed_sha256", ""),
                expected_sha256=res.get("expected_sha256", ""),
                error="" if matched else "SHA-256 mismatch.",
            )
            self._log("SHA-256 integrity OK." if matched else "SHA-256 mismatch detected.")
        except Exception as exc:
            self._update(running=False, phase="error", error=str(exc))


def _bind_dnd(window, api):
    if getattr(window, "_dnd_bound", False):
        return
    try:
        from webview.dom import DOMEventHandler
    except Exception as exc:
        api._log(f"Drag & drop unavailable: {exc}")
        return

    def _on_drag(e):
        pass

    def _on_drop(e):
        try:
            dt = e.get("dataTransfer") if isinstance(e, dict) else {}
            files = (dt or {}).get("files") or []
            paths = [
                f["pywebviewFullPath"]
                for f in files
                if isinstance(f, dict) and f.get("pywebviewFullPath")
            ]
            if paths:
                api._push_drop(paths)
        except Exception as exc:
            api._log(f"Drop error: {exc}")

    window.dom.document.events.dragenter += DOMEventHandler(_on_drag, True, False)
    window.dom.document.events.dragover += DOMEventHandler(_on_drag, True, False, debounce=500)
    window.dom.document.events.drop += DOMEventHandler(_on_drop, True, False)
    window._dnd_bound = True


def _run_self_test():
    from webview.dom import DOMEventHandler
    assert DOMEventHandler is not None, "DOMEventHandler missing"
    assert tk.Tcl().eval("info patchlevel"), "Tcl/Tk unavailable"
    exe = _find_zarchive_exe()
    assert exe, "zarchive.exe not found for self-test"
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "game_in")
        os.makedirs(os.path.join(src, "sce_sys"), exist_ok=True)
        with open(os.path.join(src, "eboot.bin"), "wb") as f:
            f.write(ELF_MAGIC + b"\x02\x01\x01" + os.urandom(4096))
        param = {
            "titleId": "PPSA99999",
            "contentVersion": "01.000.000",
            "sdkVersion": "05.000.000",
            "localizedParameters": {
                "defaultLanguage": "en-US",
                "en-US": {"titleName": "Self Test Game"},
            },
        }
        with open(os.path.join(src, "sce_sys", "param.json"), "w", encoding="utf-8") as f:
            json.dump(param, f)
        with open(os.path.join(src, "data.bin"), "wb") as f:
            f.write((b"KYTYZAR_TEST_BLOCK_" * 4096) + os.urandom(65536))

        insp = inspect_game_folder(src)
        assert insp["ok"] and insp["title_id"] == "PPSA99999", f"Inspect failed: {insp}"
        assert insp["eboot"]["status"] == "decrypted", f"eboot inspect failed: {insp['eboot']}"

        zar = os.path.join(tmp, "game.zar")
        subprocess.run([exe, src, zar], check=True)
        assert os.path.isfile(zar), "Archive was not created"

        vres = verify_zar_sha256(zar)
        assert vres["ok"] and vres["match"], f"SHA-256 verify failed: {vres}"

        out = os.path.join(tmp, "game_out")
        os.makedirs(out, exist_ok=True)
        subprocess.run([exe, zar, out], check=True)

        for rel in ("eboot.bin", os.path.join("sce_sys", "param.json"), "data.bin"):
            with open(os.path.join(src, rel), "rb") as f1, open(os.path.join(out, rel), "rb") as f2:
                assert f1.read() == f2.read(), f"Extracted file mismatch: {rel}"

    print("KytyZAR self-test passed.")


def main():
    if "--self-test" in sys.argv:
        _run_self_test()
        return

    import webview

    api = KytyZARApi()
    atexit.register(api.shutdown)

    ui_index = _resource_path("ui", "index.html")
    window = webview.create_window(
        "KytyZAR",
        url=ui_index,
        js_api=api,
        width=920,
        height=680,
        min_size=(780, 560),
        background_color="#F5F6F8",
    )
    window.events.loaded += lambda *args: _bind_dnd(window, api)
    webview.start(debug=False)


if __name__ == "__main__":
    main()
