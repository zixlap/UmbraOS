# UMBRA 1.2: los estilos de reloj (Ajustes > Apariencia). Los usan la pastilla de arriba y la pantalla de bloqueo.
#   normal   = el de siempre        delgado = letras finas y grandes
#   palabras = "Son las dos y cinco"        cristal = numeros facetados como la manta
import math, os, random, re, time
CONF = os.path.expanduser("~/.config/umbra"); ARCH = os.path.join(CONF, "reloj-estilo")
ESTILOS = [("normal", "Normal"), ("delgado", "Delgado"), ("palabras", "Con palabras"), ("cristal", "De cristal")]

def estilo():
    try: e = open(ARCH).read(20).strip()
    except OSError: e = ""
    return e if e in dict(ESTILOS) else "normal"
def formato12():
    try: return bool(re.search(r"^\s*FORMATO\s*=\s*12\s*$", open(os.path.join(CONF, "hora.conf")).read(), re.M))
    except OSError: return False
def numeros(t, doce=None):
    if formato12() if doce is None else doce: return "%d:%02d" % (t.tm_hour % 12 or 12, t.tm_min), "AM" if t.tm_hour < 12 else "PM"
    return "%02d:%02d" % (t.tm_hour, t.tm_min), ""

_H = "doce una dos tres cuatro cinco seis siete ocho nueve diez once".split()
_M = ("cero un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiún veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve").split()
def en_palabras(t):
    """como lo dice la gente: 'Son las dos y cinco', 'Faltan diez para las tres'"""
    h, m = t.tm_hour, t.tm_min
    def las(x): x %= 12; return ("la " if x == 1 else "las ") + _H[x]
    if m == 0:
        if h == 0: return "Es medianoche"
        if h == 12: return "Es mediodía"
    if m <= 30:
        s = ("Es " if h % 12 == 1 else "Son ") + las(h)
        return s + (" en punto" if m == 0 else " y cuarto" if m == 15 else " y media" if m == 30 else " y uno" if m == 1 else " y veintiuno" if m == 21 else " y " + _M[m])
    f = 60 - m; return ("Falta un cuarto" if f == 15 else "Falta un minuto" if f == 1 else "Faltan " + _M[f]).replace("veintiún", "veintiuno") + " para " + las(h + 1)

def _capa(cr, txt, tam, peso, fam="Inter", esp=0):
    import gi; gi.require_version("Pango", "1.0"); gi.require_version("PangoCairo", "1.0"); from gi.repository import Pango, PangoCairo
    l = PangoCairo.create_layout(cr); f = Pango.FontDescription(fam); f.set_absolute_size(tam * Pango.SCALE); f.set_weight(peso); l.set_font_description(f)
    if esp:
        from gi.repository import GLib
        try: ok, at, tx, _x = Pango.parse_markup('<span letter_spacing="%d" font_features="tnum=1">%s</span>' % (int(esp * tam * Pango.SCALE), GLib.markup_escape_text(txt)), -1, "\0"); l.set_attributes(at); l.set_text(tx, -1)
        except Exception: l.set_text(txt, -1)
    else: l.set_text(txt, -1)
    return l, PangoCairo
def _partes(cr, e, alto, t, doce):
    """[(layout, x, tamano, clase)] y el ancho total; alto = altura disponible en px"""
    if e == "palabras": l, P = _capa(cr, en_palabras(t), alto * .40, 600); return [(l, 0, "txt")], l.get_pixel_size()[0], P
    n, s = numeros(t, doce); l, P = _capa(cr, n, alto * (.86 if e == "delgado" else .80), {"delgado": 200, "cristal": 900}.get(e, 800), esp={"delgado": .02, "cristal": .01}.get(e, 0)); w = l.get_pixel_size()[0]; r = [(l, 0, "num")]
    if s: k, _P = _capa(cr, s, alto * (.26 if alto > 45 else .30), 600); r.append((k, w + alto * .12, "sub")); w += alto * .12 + k.get_pixel_size()[0]
    return r, w, P
def medir(cr, e, alto, t=None, doce=None): return _partes(cr, e, alto, t or time.localtime(), doce)[1]

def _facetas(cr, w, h, borde, claro, lado):
    """mosaico de triangulos: arriba a la izquierda mas luz, abajo a la derecha mas hondo"""
    rnd = random.Random(11); nx, ny = max(2, int(w / lado) + 2), max(2, int(h / lado) + 2); P = [[(x * lado + rnd.uniform(-.34, .34) * lado, y * lado + rnd.uniform(-.34, .34) * lado) for x in range(-1, nx)] for y in range(-1, ny)]
    hondo = tuple(c * .62 for c in borde); mz = lambda a, b, k: tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
    for y in range(len(P) - 1):
        for x in range(len(P[0]) - 1):
            a, b, c, d = P[y][x], P[y][x + 1], P[y + 1][x], P[y + 1][x + 1]
            for tri in (((a, b, c), (b, d, c)) if rnd.random() < .5 else ((a, b, d), (a, d, c))):
                my = sum(p[1] for p in tri) / 3 / max(1, h); v = max(0, min(1, .92 - .80 * my + rnd.uniform(-.24, .24))); q = mz(borde, mz(claro, (1, 1, 1), .55), (v - .4) / .6) if v > .4 else mz(hondo, borde, v / .4)
                cr.move_to(*tri[0]); cr.line_to(*tri[1]); cr.line_to(*tri[2]); cr.close_path(); cr.set_source_rgb(*q); cr.fill_preserve(); cr.set_line_width(.6); cr.stroke()

def pintar(cr, e, x, y, alto, t=None, borde=(.18, .42, 1), claro=(.49, .83, .99), blanco=(.918, .957, 1), alfa=1.0, doce=None):
    """dibuja el reloj con su esquina izquierda en x, centrado a lo alto entre y e y+alto. Devuelve el ancho"""
    partes, w, P = _partes(cr, e, alto, t or time.localtime(), doce)
    for l, dx, cl in partes:
        lw, lh = l.get_pixel_size(); ty = y + (alto - lh) / 2.0
        if cl == "sub":                                            # AM/PM a la altura del pie de los numeros
            b0 = partes[0][0]; ty = y + (alto - b0.get_pixel_size()[1]) / 2.0 + b0.get_baseline() / 1024.0 - l.get_baseline() / 1024.0
        cr.save(); cr.translate(x + dx, ty)
        if e == "cristal" and cl == "num":
            import cairo
            _i, _lg = l.get_pixel_extents(); cr.push_group(); cr.save(); cr.translate(0, _i.y); _facetas(cr, lw, _i.height, borde, claro, max(5, alto * .17)); cr.restore()
            cr.push_group(); cr.set_source_rgb(1, 1, 1); cr.move_to(0, 0); P.show_layout(cr, l); cr.pop_group_to_source(); cr.set_operator(cairo.OPERATOR_DEST_IN); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)      # solo queda lo que cae dentro de los numeros
            if alto > 60: cr.new_path(); cr.move_to(0, 0); P.layout_path(cr, l); cr.set_source_rgba(1, 1, 1, .5); cr.set_line_width(alto * .009); cr.stroke()
            cr.pop_group_to_source(); cr.paint_with_alpha(alfa); cr.new_path()
        else: cr.set_source_rgba(*(claro if cl == "sub" else blanco), alfa); cr.move_to(0, 0); P.show_layout(cr, l)
        cr.restore()
    return w

def widget(alto, ancho, tinta=lambda c: c):
    """reloj para el bloqueo: se usa igual que la etiqueta de antes (set_text solo avisa que cambio el minuto)"""
    import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk; import cairo
    e = estilo(); c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8)); peor = time.struct_time((2026, 1, 1, 22, 35, 0, 0, 1, 0))
    W = max(medir(c, e, alto, peor), medir(c, e, alto, time.struct_time((2026, 1, 1, 10, 35, 0, 0, 1, 0))))
    if W > ancho: alto = alto * ancho / W; W = ancho
    class Reloj(Gtk.DrawingArea):
        ult = None
        def __init__(self): super().__init__(); self.set_size_request(int(W) + 24, int(alto_caja)); self.connect("draw", self.on_draw)
        def set_text(self, t):
            if t != self.ult: self.ult = t; self.queue_draw()
        def on_draw(self, w, cr):
            a, h = w.get_allocated_width(), w.get_allocated_height(); t = time.localtime(); an = medir(cr, e, alto, t); pintar(cr, e, (a - an) / 2, (h - alto) / 2, alto, t, tinta((.18, .42, 1)), tinta((.49, .83, .99))); return False
    alto_caja = alto; return Reloj()
if __name__ == "__main__":
    for h, m in ((0, 0), (12, 0), (13, 0), (13, 1), (14, 5), (1, 15), (2, 21), (6, 30), (13, 45), (12, 59), (23, 35), (22, 39), (9, 50), (12, 40)): print("%02d:%02d" % (h, m), en_palabras(time.struct_time((2026, 1, 1, h, m, 0, 0, 1, 0))))
