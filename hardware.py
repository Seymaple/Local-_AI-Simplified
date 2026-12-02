"""Live GPU (nvidia-smi) and System RAM telemetry for 6 GB VRAM monitoring."""

import ctypes
import subprocess
from typing import Any, Dict, List


def get_gpu_stats() -> Dict[str, Any]:
    """Query NVIDIA GPU stats via nvidia-smi."""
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
        return {"available": False, "error": "nvidia-smi not found"}
    except Exception as exc:
        return {"available": False, "error": str(exc)}


def get_ram_stats() -> Dict[str, Any]:
    """Query Windows physical memory without requiring psutil."""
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


def get_system_snapshot() -> Dict[str, Any]:
    return {
        "gpu": get_gpu_stats(),
        "ram": get_ram_stats(),
    }
