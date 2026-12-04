"""Live GPU and System RAM telemetry (Windows NVIDIA + macOS Apple Silicon Unified Memory)."""

import ctypes
import platform
import re
import subprocess
import sys
from typing import Any, Dict


def _get_mac_chip_name() -> str:
    try:
        out = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True, timeout=2).strip()
        if out:
            return out
    except Exception:
        pass
    return "Apple Silicon (Unified Memory)" if platform.machine() == "arm64" else "Mac CPU"


def get_ram_stats() -> Dict[str, Any]:
    """Query physical memory on Windows or macOS."""
    if sys.platform == "darwin":
        try:
            total_bytes = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True, timeout=2).strip())
            vm_out = subprocess.check_output(["vm_stat"], text=True, timeout=2)
            page_match = re.search(r"page size of (\d+) bytes", vm_out)
            page_size = int(page_match.group(1)) if page_match else 4096

            def _pages(label: str) -> int:
                m = re.search(rf"{label}:\s+(\d+)\.", vm_out)
                return int(m.group(1)) if m else 0

            used_pages = _pages("Pages active") + _pages("Pages wired down") + _pages("Pages occupied by compressor")
            used_bytes = used_pages * page_size
            total_gb = round(total_bytes / (1024 ** 3), 1)
            used_gb = round(used_bytes / (1024 ** 3), 1)
            avail_gb = round(max(total_gb - used_gb, 0.0), 1)
            used_pct = round((used_gb / total_gb) * 100, 1) if total_gb else 0.0
            return {"total_gb": total_gb, "used_gb": used_gb, "available_gb": avail_gb, "used_pct": used_pct}
        except Exception as exc:
            return {"error": str(exc)}

    try:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        mem = MEMORYSTATUSEX()
        mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
        total_gb = round(mem.ullTotalPhys / (1024 ** 3), 1)
        avail_gb = round(mem.ullAvailPhys / (1024 ** 3), 1)
        used_gb = round(total_gb - avail_gb, 1)
        return {
            "total_gb": total_gb,
            "used_gb": used_gb,
            "available_gb": avail_gb,
            "used_pct": mem.dwMemoryLoad,
        }
    except Exception as exc:
        return {"error": str(exc)}


_WIN_FALLBACK_GPU = None


def _get_windows_fallback_gpu() -> str:
    """Cached lookup of AMD/Intel GPU name on Windows when nvidia-smi is unavailable."""
    global _WIN_FALLBACK_GPU
    if _WIN_FALLBACK_GPU is not None:
        return _WIN_FALLBACK_GPU
    try:
        out = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "(Get-CimInstance Win32_VideoController | Select-Object -First 1 -ExpandProperty Name)",
            ],
            text=True,
            timeout=3,
        ).strip()
        _WIN_FALLBACK_GPU = out or "Integrated / Non-NVIDIA GPU"
    except Exception:
        _WIN_FALLBACK_GPU = "Integrated / Non-NVIDIA GPU"
    return _WIN_FALLBACK_GPU


def get_gpu_stats() -> Dict[str, Any]:
    """Query NVIDIA GPU via nvidia-smi (Windows/Linux) or Unified Memory on Apple Silicon."""
    if sys.platform == "darwin":
        if platform.machine() == "arm64":
            ram = get_ram_stats()
            total_gb = ram.get("total_gb", 0)
            used_gb = ram.get("used_gb", 0)
            # macOS allocates ~75% of Unified Memory as usable GPU/Metal memory
            vram_total_mb = int(total_gb * 1024 * 0.75)
            vram_used_mb = min(int(used_gb * 1024 * 0.75), vram_total_mb)
            vram_free_mb = max(vram_total_mb - vram_used_mb, 0)
            return {
                "available": True,
                "name": f"{_get_mac_chip_name()} (Unified)",
                "vram_total_mb": vram_total_mb,
                "vram_used_mb": vram_used_mb,
                "vram_free_mb": vram_free_mb,
                "vram_used_pct": round((vram_used_mb / vram_total_mb) * 100, 1) if vram_total_mb else 0.0,
                "gpu_util_pct": 0,
                "temp_c": None,
            }
        return {"available": False, "error": "Intel Mac (CPU mode)"}

    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.used,memory.free,utilization.gpu,temperature.gpu",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if result.returncode != 0 or not result.stdout.strip():
            return {"available": False, "error": result.stderr.strip() or "No NVIDIA GPU detected"}

        line = result.stdout.strip().splitlines()[0]
        parts = [p.strip() for p in line.split(",")]
        total_mb = int(parts[1])
        used_mb = int(parts[2])
        free_mb = int(parts[3])
        return {
            "available": True,
            "name": parts[0],
            "vram_total_mb": total_mb,
            "vram_used_mb": used_mb,
            "vram_free_mb": free_mb,
            "vram_used_pct": round((used_mb / total_mb) * 100, 1) if total_mb else 0.0,
            "gpu_util_pct": int(parts[4]) if parts[4].isdigit() else 0,
            "temp_c": int(parts[5]) if parts[5].isdigit() else None,
        }
    except FileNotFoundError:
        return {"available": False, "name": _get_windows_fallback_gpu(), "error": "nvidia-smi not found"}
    except Exception as exc:
        return {"available": False, "name": _get_windows_fallback_gpu(), "error": str(exc)}


def get_system_snapshot() -> Dict[str, Any]:
    return {
        "gpu": get_gpu_stats(),
        "ram": get_ram_stats(),
    }
