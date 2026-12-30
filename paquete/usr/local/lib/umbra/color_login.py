# El inicio de sesion toma el color del ultimo que entro. Corre como root antes de abrir la pantalla (umbra-greeter-setup).
# De la carpeta de la persona solo se leen dos numeros. Si algo falta o no cuadra, queda el azul UMBRA.
import configparser, os, pwd, re, stat, sys
sys.path.insert(0, "/usr/local/lib/umbra")
DATOS = "/usr/share/umbra/login"; SALE = "/var/lib/umbra/login"; ESTADO = "/var/lib/lightdm/.cache/lightdm-gtk-greeter/state"
FONDO0, LOGO0 = "/usr/share/backgrounds/umbra/login.png", "/usr/share/umbra/umbra-logo-celeste.png"

def elegido():
    """(tono, saturacion) del ultimo usuario, o None"""
    try:
        c = configparser.RawConfigParser(strict=False); c.read(ESTADO); p = pwd.getpwnam(c.get("greeter", "last-user", fallback=""))
        if not 1000 <= p.pw_uid < 60000: return None
        fd = os.open(os.path.join(p.pw_dir, ".config/umbra/acento.conf"), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode) or st.st_uid != p.pw_uid or st.st_size > 4000: return None
            t = os.read(fd, 4000).decode("ascii", "ignore")
        finally: os.close(fd)
    except (OSError, KeyError, configparser.Error): return None
    d = dict(re.findall(r"^(APPS|GIRO|SAT)=(\d{1,3}(?:\.\d{1,3})?)$", t, re.M))
    return (float(d["GIRO"]) % 360, min(1.0, float(d["SAT"]))) if d.get("APPS") == "1" and "GIRO" in d and "SAT" in d else None

def foto():
    """tu foto en el inicio, solo si la PC tiene un unico usuario. Root nada mas abre el archivo; la imagen la procesa lightdm, sin permisos"""
    try:
        from ultimo_usuario import personas
        q = personas()
        if len(q) != 1: return None
        p = pwd.getpwnam(q[0]); fd = os.open(os.path.join(p.pw_dir, ".config/umbra/foto.png"), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode) or st.st_uid != p.pw_uid or not 100 < st.st_size < 3000000: return None
            d = b""
            while len(d) < st.st_size:
                x = os.read(fd, 1 << 20)
                if not x: break
                d += x
        finally: os.close(fd)
        if d[:8] != b"\x89PNG\r\n\x1a\n": return None
        g = pwd.getpwnam("lightdm"); sale = os.path.join(g.pw_dir, ".umbra-foto.png"); hijo = os.fork()
        if hijo == 0:
            try:
                import resource; resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
                os.setgroups([]); os.setgid(g.pw_gid); os.setuid(g.pw_uid); os.umask(0o077)
                import gi; gi.require_version("GdkPixbuf", "2.0"); from gi.repository import GdkPixbuf
                l = GdkPixbuf.PixbufLoader.new_with_type("png"); l.connect("size-prepared", lambda l, w, h: l.set_size(80, 80) if w * h < 4000000 else os._exit(1)); l.write(d); l.close(); l.get_pixbuf().savev(sale + ".nuevo", "png", [], []); os.replace(sale + ".nuevo", sale); os._exit(0)
            except BaseException: os._exit(1)
        return sale if os.waitpid(hijo, 0)[1] == 0 else None
    except (OSError, KeyError, ImportError): return None

def enlace(a, nombre):
    d = os.path.join(SALE, nombre)
    if os.path.islink(d) and os.readlink(d) == a: return
    t = d + ".nuevo"
    if os.path.lexists(t): os.unlink(t)
    os.symlink(a, t); os.replace(t, d)

def main():
    q = elegido(); fondo, logo, css = FONDO0, LOGO0, ""
    if q:
        n = "gris" if q[1] < 0.3 else "h%03d" % (round(q[0] / 30) * 30 % 360); f, l = "%s/fondo-%s.jpg" % (DATOS, n), "%s/logo-%s.png" % (DATOS, n)
        if os.path.isfile(f) and os.path.isfile(l):
            fondo, logo = f, l
            try:
                import umbra_color as u
                u._est.update(tono=q[0], sat=q[1]); u._leer = lambda: False; css = u.pintar(open(DATOS + "/base.css").read())
            except Exception: css = ""
    os.makedirs(SALE, mode=0o755, exist_ok=True); enlace(fondo, "fondo"); enlace(foto() or logo, "logo")
    # el estilo se escribe como el usuario lightdm, en su propia carpeta
    if os.fork() == 0:
        try:
            g = pwd.getpwnam("lightdm"); os.setgroups([]); os.setgid(g.pw_gid); os.setuid(g.pw_uid); os.umask(0o077); d = os.path.join(g.pw_dir, ".config/gtk-3.0"); os.makedirs(d, exist_ok=True); a = os.path.join(d, "gtk.css")
            with open(a + ".nuevo", "w") as f: f.write("/* lo escribe UMBRA (color del inicio de sesion) */\n" + css)
            os.replace(a + ".nuevo", a)
        finally: os._exit(0)
    os.wait()
try: main()
except Exception as e: print(e, file=sys.stderr)
