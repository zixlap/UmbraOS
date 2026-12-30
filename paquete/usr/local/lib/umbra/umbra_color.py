# UMBRA: tine las apps con el color elegido en Ajustes > Apariencia.
# umbra-acento guarda la eleccion en ~/.config/umbra/acento.conf. Con APPS=1, los azules de cada app giran a ese color.
# Si falta el archivo o algo falla, todo queda en el azul UMBRA de siempre.
import os, re, colorsys
CONF = os.path.expanduser("~/.config/umbra/acento.conf"); H_UMBRA = 223.0
_est = {"mt": None, "tono": None, "sat": 1.0}; _prov = {}; _reloj = [False]

def _leer():
    """relee la eleccion si cambio; devuelve True si hay algo nuevo"""
    try: mt = os.stat(CONF).st_mtime_ns
    except Exception: mt = 0
    if mt == _est["mt"]: return False
    d = {}
    try:
        for l in open(CONF): k, _, v = l.strip().partition("="); d[k] = v
    except Exception: pass
    _est["mt"] = mt; tono, sat = None, 1.0
    if d.get("APPS") == "1":
        try: tono, sat = float(d["GIRO"]) % 360.0, max(0.0, min(1.0, float(d["SAT"])))
        except Exception: tono, sat = None, 1.0
    _est["tono"], _est["sat"] = tono, sat; return True

def _luz(r, g, b):
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def girar(r, g, b, tono, sat=1.0, tope=1.1):
    """pasa un azul UMBRA (0..1) al tono dado. Los que no son azules quedan igual. El brillo se limita para que el texto se siga leyendo."""
    h, s, v = colorsys.rgb_to_hsv(r, g, b); h *= 360.0
    if s < 0.12 or not 192.0 <= h <= 250.0: return r, g, b
    nh = tono if h < 212.0 else (tono + h - H_UMBRA) % 360.0      # el celeste queda justo en el tono elegido
    n = colorsys.hsv_to_rgb(nh / 360.0, s * sat, v); meta = _luz(r, g, b) * tope
    if _luz(*n) > meta:
        lo, hi = 0.0, 1.0
        for _ in range(18):
            m = (lo + hi) / 2
            if _luz(*(c * m for c in n)) > meta: hi = m
            else: lo = m
        n = tuple(c * lo for c in n)
    return n

def color3(c):
    """version tenida de un color (r, g, b) en 0..1, para lo que se dibuja a mano"""
    _leer()
    return tuple(c) if _est["tono"] is None else girar(c[0], c[1], c[2], _est["tono"], _est["sat"])

def imagen(pb):
    """tine los azules de un GdkPixbuf con el color elegido (la manta del menu y de Ajustes). El diamante dorado no cambia."""
    _leer(); tono, sat = _est["tono"], _est["sat"]
    if pb is None or tono is None: return pb
    try:
        from gi.repository import GdkPixbuf, GLib
        w, h, n, rs = pb.get_width(), pb.get_height(), pb.get_n_channels(), pb.get_rowstride(); d = bytearray(pb.get_pixels()); ya = {}
        for y in range(h):
            for i in range(y * rs, y * rs + w * n, n):
                if n == 4 and d[i + 3] == 0: continue
                k = (d[i], d[i + 1], d[i + 2]); c = ya.get(k)
                if c is None:
                    hh, ss, v = colorsys.rgb_to_hsv(k[0] / 255.0, k[1] / 255.0, k[2] / 255.0); hh *= 360.0
                    c = k if ss < 0.04 or not 180.0 <= hh <= 268.0 else tuple(int(round(q * 255)) for q in colorsys.hsv_to_rgb(((tono + (hh - H_UMBRA) * 0.6) % 360.0) / 360.0, ss * sat, v))
                    ya[k] = c
                d[i], d[i + 1], d[i + 2] = c
        return GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(bytes(d)), GdkPixbuf.Colorspace.RGB, n == 4, 8, w, h, rs)
    except Exception: return pb

_HEX = re.compile(r"#([0-9A-Fa-f]{6})\b"); _RGBA = re.compile(r"rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,")
def pintar(css):
    _leer()
    if _est["tono"] is None: return css
    t, s = _est["tono"], _est["sat"]; g = lambda *c: tuple(int(round(x * 255)) for x in girar(*(v / 255.0 for v in c), t, s))
    css = _HEX.sub(lambda m: "#%02x%02x%02x" % g(*(int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4))), css)
    return _RGBA.sub(lambda m: "rgba(%d,%d,%d," % g(*(int(m.group(i)) for i in (1, 2, 3))), css)

def tinta(prov, css):
    """carga el CSS ya tenido y lo vuelve a cargar solo cuando el usuario cambia de color"""
    css = css.decode() if isinstance(css, bytes) else css; _prov[prov] = css
    prov.load_from_data(pintar(css).encode())
    if not _reloj[0]:
        _reloj[0] = True; _est["css"] = _est["mt"]
        from gi.repository import GLib
        GLib.timeout_add(1500, _tic)

def _tic():
    _leer()                                                     # color3() e imagen() tambien releen: aqui se compara con lo ultimo que se pinto, no con quien lo leyo primero
    if _est["mt"] != _est.get("css"):
        _est["css"] = _est["mt"]
        for p, c in list(_prov.items()):
            try: p.load_from_data(pintar(c).encode())
            except Exception: pass
    return True
