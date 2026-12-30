# Pinta de azul noche la pantalla antes de que cargue el inicio de sesion (sin esto xcompmgr la deja gris claro).
import ctypes as c
try:
    X = c.CDLL("libX11.so.6"); P, U, I = c.c_void_p, c.c_ulong, c.c_int
    X.XOpenDisplay.restype = P; X.XOpenDisplay.argtypes = [c.c_char_p]; d = X.XOpenDisplay(None)
    if d:
        for f in ("XDefaultRootWindow", "XInternAtom", "XCreatePixmap", "XCreateGC"): getattr(X, f).restype = U if f != "XCreateGC" else P
        X.XDefaultRootWindow.argtypes = [P]; X.XDefaultScreen.argtypes = [P]; X.XDefaultDepth.argtypes = [P, I]; X.XInternAtom.argtypes = [P, c.c_char_p, I]
        X.XCreatePixmap.argtypes = [P, U, c.c_uint, c.c_uint, c.c_uint]; X.XCreateGC.argtypes = [P, U, U, P]; X.XSetForeground.argtypes = [P, P, U]
        X.XFillRectangle.argtypes = [P, U, P, I, I, c.c_uint, c.c_uint]; X.XChangeProperty.argtypes = [P, U, U, U, I, I, c.POINTER(U), I]
        X.XSetWindowBackgroundPixmap.argtypes = [P, U, U]; X.XClearWindow.argtypes = [P, U]; X.XSetCloseDownMode.argtypes = [P, I]; X.XSync.argtypes = [P, I]; X.XCloseDisplay.argtypes = [P]
        r = X.XDefaultRootWindow(d); prof = X.XDefaultDepth(d, X.XDefaultScreen(d))
        if prof >= 24:
            p = X.XCreatePixmap(d, r, 16, 16, prof); g = X.XCreateGC(d, p, 0, None); X.XSetForeground(d, g, 0xFF050915); X.XFillRectangle(d, p, g, 0, 0, 16, 16)
            X.XSetWindowBackgroundPixmap(d, r, p); X.XClearWindow(d, r); v = U(p)
            for n in (b"_XROOTPMAP_ID", b"ESETROOT_PMAP_ID"): X.XChangeProperty(d, r, X.XInternAtom(d, n, 0), 20, 32, 0, c.byref(v), 1)     # 20 = PIXMAP
            X.XSetCloseDownMode(d, 1)                                                                                                     # la imagen queda viva al salir
        X.XSync(d, 0); X.XCloseDisplay(d)
except Exception: pass
