# UMBRA: Ajustes -> Salud y seguridad. La barra general, cada componente, la revision de seguridad y la reparacion de actualizaciones.
import json, math, os, subprocess, threading, time
from gi.repository import Gtk, Gdk, GLib
import salud, seguridad
BIEN, OJO, MAL, NADA = (0.18, 0.42, 1.0), (1.0, 0.72, 0.30), (1.0, 0.36, 0.42), (0.35, 0.42, 0.60)
TRAZO = {"bien": BIEN, "ojo": OJO, "mal": MAL, "nd": NADA, "info": NADA}
CSS = """
.s-hero { background-image: linear-gradient(135deg, rgba(47,107,255,0.20), rgba(20,33,77,0.35)); border: 1px solid #1d2f6b; border-radius: 20px; }
.s-num { font-size: 50px; font-weight: 300; color: #FFFFFF; }
.s-frase { font-size: 17px; font-weight: bold; color: #FFFFFF; }
.s-caja { background-color: rgba(20,33,77,0.45); border: 1px solid #16275a; border-radius: 16px; }
.s-nom { font-size: 13px; font-weight: bold; color: #EAF4FF; }
.s-det { font-size: 11px; color: #9fb4d9; }
.s-val { font-size: 12px; font-weight: bold; color: #EAF4FF; }
.s-ojo { color: #FFC266; } .s-mal { color: #FF7580; }
button.s-sec { background-color: transparent; border: 1px solid #1d2f6b; border-radius: 10px; padding: 7px 14px; color: #EAF4FF; }
button.s-sec:hover { border-color: #7DD3FC; }
"""
# iconos de linea en una cuadricula de 24
def _r(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def _lin(c, *p):
    c.move_to(*p[0])
    for q in p[1:]: c.line_to(*q)
def icono(c, k):
    if k.startswith("disco"): _r(c, 3, 5, 18, 14, 3); _lin(c, (3, 14), (21, 14)); c.stroke(); c.arc(17, 16.5, .9, 0, 7); c.fill()
    elif k.startswith("bat"): _r(c, 2.5, 7.5, 16, 9, 2.5); _lin(c, (21.3, 10.5), (21.3, 13.5)); c.stroke(); _r(c, 5, 10, 7, 4, 1); c.fill()
    elif k == "cpu":
        _r(c, 6, 6, 12, 12, 2.5); _r(c, 9.5, 9.5, 5, 5, 1)
        for i in (9, 12, 15): _lin(c, (i, 3), (i, 6)); _lin(c, (i, 18), (i, 21)); _lin(c, (3, i), (6, i)); _lin(c, (18, i), (21, i))
        c.stroke()
    elif k == "ram":
        _r(c, 2.5, 7, 19, 9, 2)
        for i in (6.5, 10.5, 14.5): _r(c, i, 9.5, 2.4, 4, .6)
        for i in (6, 10, 14, 18): _lin(c, (i, 16), (i, 18.5))
        c.stroke()
    elif k == "espacio": c.move_to(3, 7.5); c.line_to(3, 18); c.line_to(21, 18); c.line_to(21, 8.5); c.line_to(12, 8.5); c.line_to(10, 6); c.line_to(3, 6); c.close_path(); c.stroke()
    elif k == "gpu": _r(c, 3, 5, 18, 11.5, 2.5); _lin(c, (12, 16.5), (12, 19.5)); _lin(c, (8, 19.5), (16, 19.5)); c.stroke()
    elif k == "escudo": c.move_to(12, 2.8); c.line_to(19.5, 5.6); c.line_to(19.5, 11.5); c.curve_to(19.5, 16.5, 16, 19.6, 12, 21.2); c.curve_to(8, 19.6, 4.5, 16.5, 4.5, 11.5); c.line_to(4.5, 5.6); c.close_path(); c.stroke(); _lin(c, (8.6, 12), (11.2, 14.5), (15.6, 9.6)); c.stroke()
    elif k == "alerta": c.move_to(12, 3.6); c.line_to(21.2, 19.6); c.line_to(2.8, 19.6); c.close_path(); _lin(c, (12, 9.6), (12, 14)); c.stroke(); c.arc(12, 16.8, 1, 0, 7); c.fill()
    elif k == "llave": c.arc(12, 12, 8, -.4 * math.pi, 1.25 * math.pi); c.stroke(); _lin(c, (11.2, 1.6), (14.7, 4.4), (11.6, 7.4)); c.stroke(); _lin(c, (8.8, 12.2), (11.2, 14.5), (15.4, 10)); c.stroke()

class Dibujo(Gtk.DrawingArea):
    def __init__(self, k, nivel, color3, tam=36):
        super().__init__(); self.k, self.nivel, self.c3, self.t = k, nivel, color3, tam; self.set_size_request(tam, tam); self.set_valign(Gtk.Align.START); self.connect("draw", self.pinta)
    def poner(self, nivel): self.nivel = nivel; self.queue_draw()
    def pinta(self, _w, c):
        q = self.c3(TRAZO[self.nivel]); c.set_source_rgba(*q, .16); _r(c, 0, 0, self.t, self.t, self.t * .3); c.fill()
        e = self.t * .58 / 24; c.translate(self.t * .21, self.t * .21); c.scale(e, e); c.set_line_width(1.7); c.set_line_cap(1); c.set_line_join(1); c.set_source_rgb(*[min(1, x * .55 + .45) for x in q]); icono(c, self.k); return False

class Barra(Gtk.DrawingArea):
    """barra redondeada que se llena con suavidad"""
    def __init__(self, color3, alto=6):
        super().__init__(); self.c3 = color3; self.v = 0.0; self.meta = 0.0; self.nivel = "bien"; self.tid = 0; self.set_size_request(-1, alto); self.set_hexpand(True); self.connect("draw", self.pinta); self.connect("destroy", lambda *_: self.parar())
    def parar(self):
        if self.tid: GLib.source_remove(self.tid); self.tid = 0
    def poner(self, pct, nivel="bien"):
        self.meta = 0 if pct is None else max(0, min(100, pct)) / 100.0; self.nivel = nivel; self.parar(); self.tid = GLib.timeout_add(16, self.paso)
    def paso(self):
        d = self.meta - self.v
        if abs(d) < .002: self.v = self.meta; self.tid = 0; self.queue_draw(); return False
        self.v += d * .09; self.queue_draw(); return True
    def pinta(self, w, c):
        import cairo
        W, H = w.get_allocated_width(), w.get_allocated_height(); r = H / 2; c.set_source_rgba(*self.c3((.12, .19, .45)), .75); _r(c, 0, 0, W, H, r); c.fill()
        if self.v > .004:
            a = self.c3(TRAZO[self.nivel]); b = [min(1, x * .45 + .55) for x in a]; L = max(H, W * self.v); g = cairo.LinearGradient(0, 0, L, 0); g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b); c.set_source(g); _r(c, 0, 0, L, H, r); c.fill()
        return False

def crear(u):
    """u: las utilidades de umbra-ajustes (etiqueta, tiene, en_hilo, CONF, color3)"""
    E, C3 = u["etiqueta"], u["color3"]; ARCH = os.path.join(u["CONF"], "salud.json")
    def clase(w, *cs):
        for x in cs: w.get_style_context().add_class(x)
        return w
    def boton(t, cb, cl="primario"):
        b = clase(Gtk.Button(label=t), cl); b.set_relief(Gtk.ReliefStyle.NONE); b.set_valign(Gtk.Align.CENTER); b.connect("clicked", lambda *_: cb()); return b
    def texto(t, cl, ancho=34):
        l = E(t, cl); l.set_line_wrap(True); l.set_max_width_chars(ancho); l.set_valign(Gtk.Align.START); return l
    def caja(margen=16, esp=8, orient=Gtk.Orientation.VERTICAL):
        f = clase(Gtk.Box(), "s-caja"); i = Gtk.Box(orientation=orient, spacing=esp, margin=margen); f.pack_start(i, True, True, 0); return f, i

    class PaginaSalud(Gtk.Box):
        def __init__(self, ventana):
            super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14, margin=24); self.v = ventana; self.viva = True; self.trabajando = False; self.connect("destroy", lambda *_: setattr(self, "viva", False))
            try: self.mem = json.load(open(ARCH)); self.mem = self.mem if isinstance(self.mem, dict) else {}
            except Exception: self.mem = {}
            cab = Gtk.Box(); cab.pack_start(E("Salud y seguridad", "titulo"), True, True, 0); self.b_rev = boton("Revisar de nuevo", self.revisar, "s-sec"); cab.pack_end(self.b_rev, False, False, 0); self.pack_start(cab, False, False, 0)
            # --- salud general
            h = clase(Gtk.Box(), "s-hero"); hi = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, margin=22); h.pack_start(hi, True, True, 0); f = Gtk.Box(spacing=20)
            self.num = clase(E("…"), "s-num"); f.pack_start(self.num, False, False, 0); t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, valign=Gtk.Align.CENTER); self.fra = clase(E("Revisando tu equipo…"), "s-frase"); self.sub = texto("Tarda unos segundos.", "sub", 60); t.pack_start(self.fra, False, False, 0); t.pack_start(self.sub, False, False, 0); f.pack_start(t, True, True, 0)
            hi.pack_start(f, False, False, 0); self.bg = Barra(C3, 12); hi.pack_start(self.bg, False, False, 0); self.pack_start(h, False, False, 0)
            # --- seguridad y actualizaciones
            dos = Gtk.Box(spacing=14, homogeneous=True); self.pack_start(dos, False, False, 0); ult = self.mem.get("analisis") or {}
            self.i_seg, self.t_seg, self.d_seg, self.b_seg = self.accion(dos, "escudo", "Seguridad", self.resumen_analisis(ult), "Analizar equipo", self.analizar); self.i_seg.poner(ult.get("nivel", "nd") if ult.get("nivel") in TRAZO else "nd")
            self.i_act, self.t_act, self.d_act, self.b_act = self.accion(dos, "llave", "Actualizaciones", "Revisando…", "Reparar y actualizar", self.reparar)
            # --- progreso y resultados
            self.res = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); self.pack_start(self.res, False, False, 0)
            # --- componentes
            self.pack_start(E("COMPONENTES", "sec"), False, False, 0); self.grid = Gtk.Grid(column_spacing=14, row_spacing=14, column_homogeneous=True); self.pack_start(self.grid, False, False, 0); self.revisar()

        def accion(self, donde, ico, titulo, detalle, texto_b, cb):
            f, i = caja(16, 12); a = Gtk.Box(spacing=12); d = Dibujo(ico, "nd", C3, 40); a.pack_start(d, False, False, 0); t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3); n = E(titulo, "s-nom"); s = texto(detalle, "s-det", 30); t.pack_start(n, False, False, 0); t.pack_start(s, False, False, 0); a.pack_start(t, True, True, 0); i.pack_start(a, True, True, 0)
            b = boton(texto_b, cb); i.pack_end(b, False, False, 0); donde.pack_start(f, True, True, 0); return d, n, s, b

        # ---- salud
        def revisar(self):
            self.b_rev.set_sensitive(False)
            def hilo():
                p = salud.revisar(); a = salud.actualizaciones(); GLib.idle_add(self.mostrar, p, a)
            threading.Thread(target=hilo, daemon=True).start()
        def mostrar(self, piezas, act):
            if not self.viva: return False
            n = salud.nota(piezas, act); niv = "bien" if n >= 65 else "ojo" if n >= 40 else "mal"; self.num.set_text("%d %%" % n); self.fra.set_text(salud.frase(n)); self.bg.poner(n, niv)
            con = [p["consejo"] for p in piezas if p["consejo"]]; self.sub.set_text(con[0] if len(con) == 1 else "%d cosas por revisar. Mira los componentes de abajo." % len(con) if con else "Revisé %d componentes y no hay nada que arreglar." % len(piezas))
            for w in self.grid.get_children(): w.destroy()
            for i, p in enumerate(piezas): self.grid.attach(self.tarjeta(p), i % 2, i // 2, 1, 1)
            self.i_act.poner(act["nivel"]); self.d_act.set_text(act["titulo"] + ". " + act["detalle"]); self.grid.show_all(); self.b_rev.set_sensitive(not self.trabajando); return False
        def tarjeta(self, p):
            f, i = caja(14, 12, Gtk.Orientation.HORIZONTAL); i.pack_start(Dibujo(p["clave"], p["nivel"], C3), False, False, 0); t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6); a = Gtk.Box(); a.pack_start(E(p["nombre"], "s-nom"), False, False, 0)
            v = clase(E(p["etiqueta"]), "s-val"); p["nivel"] in ("ojo", "mal") and clase(v, "s-" + p["nivel"]); a.pack_end(v, False, False, 0); t.pack_start(a, False, False, 0); b = Barra(C3, 5); b.poner(p["pct"], p["nivel"]); t.pack_start(b, False, False, 0); t.pack_start(texto(p["detalle"], "s-det", 32), False, False, 0)
            if p["consejo"]: t.pack_start(clase(texto(p["consejo"], "s-det", 32), "s-" + p["nivel"]), False, False, 0)
            i.pack_start(t, True, True, 0); return f

        # ---- progreso comun
        def limpiar(self):
            for w in self.res.get_children(): w.destroy()
        def ocupar(self, si):
            self.trabajando = si
            for b in (self.b_seg, self.b_act, self.b_rev): b.set_sensitive(not si)
        def progreso(self, titulo):
            self.limpiar(); f, i = caja(16, 10); a = Gtk.Box(); a.pack_start(E(titulo, "s-nom"), False, False, 0); self.p_txt = clase(E(""), "s-det"); a.pack_end(self.p_txt, False, False, 0); i.pack_start(a, False, False, 0); self.p_bar = Barra(C3, 6); i.pack_start(self.p_bar, False, False, 0); self.res.pack_start(f, False, False, 0); self.res.show_all()
        def avance(self, pct, t):
            if self.viva and self.trabajando: self.p_bar.poner(pct); self.p_txt.set_text(t)
            return False
        def aviso(self, nivel, titulo, detalle, accion=None):
            f, i = caja(14, 12, Gtk.Orientation.HORIZONTAL); i.pack_start(Dibujo("escudo" if nivel in ("bien", "info") else "alerta", nivel, C3, 34), False, False, 0); t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3, valign=Gtk.Align.CENTER); t.pack_start(texto(titulo, "s-nom", 52), False, False, 0); d = texto(detalle, "s-det", 58); d.set_line_wrap_mode(2); t.pack_start(d, False, False, 0); i.pack_start(t, True, True, 0)
            if accion: i.pack_end(accion, False, False, 0)
            self.res.pack_start(f, False, False, 0); return f, d

        # ---- seguridad
        def resumen_analisis(self, u_):
            if not u_.get("cuando"): return "Busca programas y archivos sospechosos. Todavía no lo has usado."
            n = u_.get("n", 0); return "Último análisis: %s. %s" % (u_["cuando"], "No encontré nada sospechoso." if not n else "Encontré %d cosa%s por revisar." % (n, "" if n == 1 else "s"))
        def analizar(self):
            if self.trabajando: return
            self.ocupar(True); self.progreso("Analizando tu equipo")
            def hilo():
                r, sin = seguridad.analizar(lambda i, n, t: GLib.idle_add(self.avance, i * 100 // n, t)); GLib.idle_add(self.fin_analisis, r, sin)
            threading.Thread(target=hilo, daemon=True).start()
        def fin_analisis(self, r, sin):
            if not self.viva: return False
            self.ocupar(False); self.limpiar(); serios = [h for h in r if h["nivel"] != "info"]; niv = "mal" if any(h["nivel"] == "mal" for h in r) else "ojo" if serios else "bien"
            u_ = dict(cuando=time.strftime("%d/%m a las %H:%M"), n=len(serios), nivel=niv); self.mem["analisis"] = u_
            try: json.dump(self.mem, open(ARCH, "w"))
            except Exception: pass
            self.i_seg.poner(niv); self.d_seg.set_text(self.resumen_analisis(u_))
            if not serios: self.aviso("bien", "No encontré nada sospechoso", "Revisé lo que arranca solo, los programas abiertos, los archivos de Debian y tus descargas.")
            for h in r[:12]:
                b = None
                if seguridad.se_puede_aislar(h): b = boton("Aislar", lambda: None, "s-sec")
                f, d = self.aviso(h["nivel"], h["titulo"], h["texto"] + ("\n" + h["ruta"].replace(os.path.expanduser("~"), "~") if h["ruta"] else ""), b)
                if b: b.connect("clicked", self.aislar, h, d)
            if sin: self.aviso("info", "No pude revisar: " + ", ".join(sin), "Lo demás sí se revisó.")
            self.res.show_all(); return False
        def aislar(self, b, h, d):
            try: seguridad.aislar(h["ruta"]); b.set_label("Aislado"); d.set_text("Lo guardé aparte y ya no se puede abrir. No se borró: está en ~/.local/share/umbra/cuarentena")
            except Exception as e: d.set_text("No se pudo aislar: %s" % e)
            b.set_sensitive(False)

        # ---- reparar
        def reparar(self):
            if self.trabajando: return
            self.ocupar(True); self.progreso("Reparando y actualizando. No apagues el equipo"); self.avance(3, "Esperando tu contraseña")
            def hilo():
                fin = "ERROR:permiso"
                try:
                    p = subprocess.Popen(["pkexec", "/usr/local/sbin/umbra-reparar"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
                    for l in p.stdout:
                        l = l.strip()
                        if l.startswith("PASO:"): _x, n, t = l.split(":", 2); GLib.idle_add(self.avance, int(n), t)
                        elif l.startswith(("LISTO", "ERROR")): fin = l
                    p.wait()
                except Exception: pass
                GLib.idle_add(self.fin_reparar, fin)
            threading.Thread(target=hilo, daemon=True).start()
        def fin_reparar(self, fin):
            if not self.viva: return False
            T = {"LISTO": ("bien", "Todo reparado y al día", "Si se actualizó el núcleo o el logo de arranque, reinicia cuando puedas."), "LISTO:sinred": ("ojo", "Reparado, pero sin internet", "Arreglé lo que estaba a medias. Conéctate y vuelve a tocar el botón para bajar las novedades."),
                 "ERROR:permiso": ("ojo", "No se hizo nada", "Hace falta tu contraseña para reparar. Toca el botón y vuelve a intentar."), "ERROR:espacio": ("mal", "Falta espacio en el disco", "Libera al menos 1 GB y vuelve a intentar."), "ERROR:ocupado": ("ojo", "Hay otra instalación en marcha", "Espera a que termine la Tienda o Actualizaciones y vuelve a intentar.")}
            self.ocupar(False); self.limpiar(); self.aviso(*T.get(fin, ("mal", "Todavía queda algo por arreglar", "Mándanos un reporte desde «Reportar y sugerir» y te ayudamos. El detalle quedó en /var/log/umbra-reparar.log"))); self.res.show_all(); self.revisar(); return False
    return PaginaSalud
