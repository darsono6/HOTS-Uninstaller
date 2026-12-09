import ctypes
import os
import sys

_IS_NUITKA = "__compiled__" in globals()


def get_base_dir() -> str:
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return meipass

    if _IS_NUITKA or getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))

    return os.path.dirname(os.path.abspath(__file__))


def _module_file_name() -> str:
    try:
        buf = ctypes.create_unicode_buffer(32768)
        ctypes.windll.kernel32.GetModuleFileNameW(None, buf, len(buf))
        return buf.value
    except Exception:
        return ""


def own_dirs() -> list:
    dirs = [get_base_dir()]
    if _IS_NUITKA or getattr(sys, "frozen", False):
        for candidate in (_module_file_name(), sys.argv[0] if sys.argv else "", sys.executable):
            if candidate:
                dirs.append(os.path.dirname(os.path.abspath(candidate)))
    return dirs


def resource_path(name: str) -> str:
    return os.path.join(get_base_dir(), name)


def certifi_bundled_path() -> str:
    return os.path.join(get_base_dir(), "certifi", "cacert.pem")
