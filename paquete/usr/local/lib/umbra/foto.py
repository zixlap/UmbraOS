# UMBRA 1.2: tu foto de perfil. Se guarda redonda en ~/.config/umbra/foto.png y la usan el centro de control, el bloqueo y el inicio de sesion.
import math, os
FOTO = os.path.expanduser("~/.config/umbra/foto.png")
def hay(): return os.path.isfile(FOTO)
def redonda(pb, tam):
    """GdkPixbuf cualquiera -> superficie cairo cuadrada con la foto recortada en circulo (centro, un poco hacia arriba)"""
    import cairo; from gi.repository import Gdk, GdkPixbuf
    pb = pb.apply_embedded_orientation() or pb; w, h = pb.get_width(), pb.get_height(); l = min(w, h); k = tam / l; pb = pb.new_subpixbuf((w - l) // 2, int((h - l) * .35), l, l).scale_simple(tam, tam, GdkPixbuf.InterpType.HYPER)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, tam, tam); c = cairo.Context(s); c.arc(tam / 2, tam / 2, tam / 2 - .5, 0, 7); c.clip(); Gdk.cairo_set_source_pixbuf(c, pb, 0, 0); c.paint(); return s
def poner(ruta, tam=320):
    from gi.repository import GdkPixbuf
    inf = GdkPixbuf.Pixbuf.get_file_info(ruta)
    if not inf[0] or inf[1] < 16 or inf[2] < 16: raise ValueError("no es una imagen")
    m = min(inf[1], inf[2]); f = min(1.0, 900.0 / m); pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(ruta, max(1, int(inf[1] * f)), max(1, int(inf[2] * f)), True) if f < 1 else GdkPixbuf.Pixbuf.new_from_file(ruta)
    os.makedirs(os.path.dirname(FOTO), exist_ok=True); redonda(pb, tam).write_to_png(FOTO + ".tmp"); os.replace(FOTO + ".tmp", FOTO)
def quitar():
    try: os.remove(FOTO)
    except OSError: pass
def pixbuf(tam):
    from gi.repository import GdkPixbuf
    return GdkPixbuf.Pixbuf.new_from_file_at_scale(FOTO, tam, tam, True)
