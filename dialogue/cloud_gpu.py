"""Läs lokalt vilka EGL-enheter som kan skapa OpenGL 4.3. Inga nätverksanrop."""

import ctypes as c
import json
import shutil
import subprocess as sp

P, I, U = c.c_void_p, c.c_int, c.c_uint
EGL_NONE = 0x3038


def probe():
    egl = c.CDLL("libEGL.so.1")
    egl.eglGetProcAddress.restype = P

    def load(name, result, *args):
        addr = egl.eglGetProcAddress(name.encode())
        if not addr:
            raise RuntimeError("Missing " + name)
        return c.CFUNCTYPE(result, *args)(addr)

    query = load("eglQueryDevicesEXT", U, I, P, P)
    display = load("eglGetPlatformDisplayEXT", P, U, P, P)
    init = load("eglInitialize", U, P, P, P)
    choose = load("eglChooseConfig", U, P, P, P, I, P)
    bind = load("eglBindAPI", U, U)
    context = load("eglCreateContext", P, P, P, P, P)
    current = load("eglMakeCurrent", U, P, P, P, P)
    destroy = load("eglDestroyContext", U, P, P)
    terminate = load("eglTerminate", U, P)
    info = load("glGetString", c.c_char_p, U)
    count = I()
    devices = (P * 32)()
    if not query(32, devices, c.byref(count)):
        raise RuntimeError("EGL device enumeration failed")
    for dev in devices[: count.value]:
        d = display(0x313F, dev, None)
        if not d or not init(d, None, None):
            yield dict(error="EGL initialization failed")
            continue
        ctx = None
        try:
            n = I()
            cfg = P()
            attrs = (I * 5)(0x3033, 1, 0x3040, 8, EGL_NONE)
            if (
                not bind(0x30A2)
                or not choose(d, attrs, c.byref(cfg), 1, c.byref(n))
                or not n.value
            ):
                yield dict(error="No OpenGL config")
                continue
            ctx = context(d, cfg, None, (I * 5)(0x3098, 4, 0x30FB, 3, EGL_NONE))
            if not ctx or not current(d, None, None, ctx):
                yield dict(error="No surfaceless OpenGL 4.3 context")
                continue
            yield {
                name: (info(key) or b"").decode()
                for name, key in [
                    ("vendor", 0x1F00),
                    ("renderer", 0x1F01),
                    ("version", 0x1F02),
                ]
            }
        finally:
            current(d, None, None, None)
            if ctx:
                destroy(d, ctx)
            terminate(d)


if __name__ == "__main__":
    report = {"nvidia_smi": None}
    if shutil.which("nvidia-smi"):
        result = sp.run(
            ["nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader"],
            capture_output=True,
            text=True,
        )
        report["nvidia_smi"] = (
            result.stdout.strip() if not result.returncode else "unavailable"
        )
    try:
        report["egl"] = list(probe())
    except (OSError, RuntimeError) as exc:
        report["egl_error"] = str(exc)
    print(json.dumps(report, indent=2))
