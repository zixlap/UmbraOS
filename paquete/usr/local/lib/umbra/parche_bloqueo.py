# UMBRA 1.2: la pantalla de bloqueo toma el color del tema. Solo cambia como se dibuja; la clave la revisa xsecurelock, que no se toca.
# Uso (root, desde la actualizacion): parche_bloqueo.py ARCHIVO. Si algo no coincide o no compila, no cambia nada.
import os, shutil, sys
AYUDA = '''# color del tema (UMBRA 1.2). Si falta el modulo, queda el azul de siempre
import sys as _sys; _sys.path.insert(0, "/usr/local/lib/umbra")
try: from umbra_color import pintar as _pt, color3 as _c3, imagen as _im
except Exception:
    def _pt(c): return c
    def _c3(c): return tuple(c)
    def _im(p): return p
def _carga(prov, css):
    css = css.decode() if isinstance(css, bytes) else css
    try: prov.load_from_data(_pt(css).encode())
    except Exception: prov.load_from_data(css.encode())
def _logo(*a): return _im(GdkPixbuf.Pixbuf.new_from_file_at_size(*a))
def _yo(ruta, w, h):
    """tu foto en la tarjeta de UMBRA OS, si pusiste una; si no, la manta"""
    try:
        import foto
        if foto.hay(): return foto.pixbuf(w)
    except Exception as e: log("foto: %r" % e)
    return _logo(ruta, w, h)
def _reloj(alto, ancho, normal):
    try:
        import reloj
        if reloj.estilo() != "normal": return reloj.widget(alto, ancho, _c3)
    except Exception as e: log("reloj: %r" % e)
    return normal
'''
# los aros con puntos se cambian por esquirlas de cristal que flotan alrededor de la manta
AROS = """            cr.set_source_rgba(0.49, 0.83, 0.99, 0.35); cr.set_line_width(1)
            cr.arc(cx, cy, r, 0, 2 * math.pi); cr.stroke()
            a = t * speed + ph; x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            cr.set_source_rgba(0.18, 0.42, 1.0, 0.35); cr.arc(x, y, 10 * k + 2, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(0.9, 0.97, 1.0, 1.0); cr.arc(x, y, 4.5 * k + 1, 0, 2 * math.pi); cr.fill()
"""
ESQUIRLAS = """            for q in range(4):
                a = t * speed * 0.45 + ph + q * 1.57 + frac * 3; rr = r * (0.96 + 0.05 * math.sin(t * 0.8 + q + ph)); x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.86; z = (2.2 + 1.5 * ((q * 7 + int(ph)) % 3)) * (0.55 + 0.75 * k); g = a * 1.3 + q
                pts = [(x + z * m * math.cos(g + n), y + z * m * math.sin(g + n)) for n, m in ((0, 2.0), (1.45, 1.0), (3.14, 1.7), (4.7, 1.0))]
                for tri, col in ((pts[:3], (0.49, 0.83, 0.99)), ([pts[2], pts[3], pts[0]], (0.18, 0.42, 1.0))):
                    cr.move_to(*tri[0]); cr.line_to(*tri[1]); cr.line_to(*tri[2]); cr.close_path(); cr.set_source_rgba(*_c3(col), 0.45 + 0.25 * math.sin(t * 1.1 + q * 2)); cr.fill()
"""
CAMBIOS = [("from gi.repository import Gtk, Gdk, GLib, GdkPixbuf\n", "from gi.repository import Gtk, Gdk, GLib, GdkPixbuf\n" + AYUDA, 1),
    ("p.load_from_data(css)", "_carga(p, css)", 1), ("p2.load_from_data(", "_carga(p2, ", 1), ("flogo = GdkPixbuf.Pixbuf.new_from_file_at_size(", "flogo = _yo(", 1), ("= GdkPixbuf.Pixbuf.new_from_file_at_size(", "= _logo(", 1),
    ('self.clock = lab("", "clock")', 'self.clock = _reloj(int(70 * s * 1.3), W - 2 * (margin + sw) - 30, lab("", "clock"))', 1),
    (AROS, ESQUIRLAS, 1),
    ("cr.set_source_rgba(14 / 255, 26 / 255, 61 / 255, self.alpha)", "cr.set_source_rgba(*_c3((14 / 255, 26 / 255, 61 / 255)), self.alpha)", 1), ("cr.set_source_rgba(0.18, 0.42, 1.0, 0.75 * self.alpha)", "cr.set_source_rgba(*_c3((0.18, 0.42, 1.0)), 0.75 * self.alpha)", 1)]
def parchar(s):
    if "_c3((" in s: return None
    for a, b, n in CAMBIOS:
        if s.count(a) != n: raise ValueError("no coincide: %r (%d)" % (a[:50], s.count(a)))
        s = s.replace(a, b)
    compile(s, "bloqueo", "exec"); return s
def main(f):
    if os.path.islink(f) or not os.path.isfile(f): return
    n = parchar(open(f, encoding="utf-8").read())
    if n is None: return
    t = f + ".umbra-nuevo"; open(t, "w", encoding="utf-8").write(n); shutil.copystat(f, t); st = os.stat(f); os.chown(t, st.st_uid, st.st_gid); os.replace(t, f)
if __name__ == "__main__":
    try: main(sys.argv[1])
    except Exception as e: print("umbra: el bloqueo queda como estaba:", e, file=sys.stderr)
