# UMBRA: revision de seguridad. Busca senales comunes de programas maliciosos en Linux. Solo lee.
# No promete de mas: no reemplaza a un antivirus con firmas (para eso esta el analisis a fondo con ClamAV).
import glob, os, re, socket, subprocess
HOME = os.path.expanduser("~")
def _leer(p, n=200000):
    try:
        with open(p, errors="replace") as f: return f.read(n)
    except OSError: return ""
def _run(a, t=60):
    try: return subprocess.run(a, capture_output=True, text=True, errors="replace", timeout=t, env=dict(os.environ, LC_ALL="C")).stdout
    except Exception: return ""
def hallazgo(nivel, titulo, texto, ruta=None): return dict(nivel=nivel, titulo=titulo, texto=texto, ruta=ruta)      # nivel: mal | ojo | info

MALOS = [(r"(curl|wget)[^\n|;]*\|\s*(sudo\s+)?(ba|da|z)?sh\b", "baja algo de internet y lo ejecuta sin mostrarlo"),
         (r"base64\s+(-d|--decode)[^\n]*\|\s*(ba|da|z)?sh\b", "ejecuta código escondido"),
         (r"/dev/tcp/\d", "abre una conexión oculta hacia otra computadora"),
         (r"\b(nc|ncat|netcat)\b[^\n]*\s-e\s", "le da el control de la PC a otra computadora"),
         (r"stratum\+(tcp|ssl)://", "usa tu PC para minar criptomonedas"),
         (r"rm\s+-[a-zA-Z]*r[a-zA-Z]*f?[a-zA-Z]*\s+(--no-preserve-root\s+)?(/|~|\$HOME)/?\*?\s*($|[;&|\n])", "puede borrar todos tus archivos"),
         (r"\bdd\b[^\n]*\bof=/dev/(sd|nvme|vd|mmcblk)", "puede borrar un disco completo")]
MINEROS = re.compile(r"^(xmrig|xmr-stak|minerd|cpuminer|ccminer|ethminer|t-rex|lolMiner|nbminer|kdevtmpfsi|kinsing|kswapd00|sysrv)", re.I)
TEMPORAL = re.compile(r"^(/tmp|/var/tmp|/dev/shm)/")

def _patrones(txt): return next((q for p, q in MALOS if re.search(p, txt, re.M)), None)

def arranque():
    r = []
    for f in glob.glob(HOME + "/.config/autostart/*.desktop") + glob.glob(HOME + "/.config/systemd/user/*.service"):
        t = _leer(f); ex = " ".join(re.findall(r"^Exec(?:Start\w*)?=(.*)$", t, re.M)); n = os.path.basename(f); q = _patrones(ex)
        if q: r.append(hallazgo("mal", "Algo peligroso arranca solo: " + n, "Al iniciar sesión " + q + ".", f))
        elif TEMPORAL.search(ex.strip('"\' ')) or re.search(r"(^|\s)" + re.escape(HOME) + r"/\.(?!local/|config/|steam|var/)[^/\s]+/", ex): r.append(hallazgo("ojo", "Arranca solo desde un lugar raro: " + n, "Se ejecuta desde una carpeta escondida o temporal. Si no lo conoces, quítalo.", f))
    for f in (".bashrc", ".profile", ".bash_profile", ".xprofile", ".xsessionrc"):
        q = _patrones(_leer(os.path.join(HOME, f)))
        if q: r.append(hallazgo("mal", "Tu archivo %s tiene algo peligroso" % f, "Cada vez que entras " + q + ".", os.path.join(HOME, f)))
    q = _patrones(_run(["crontab", "-l"], 5))
    if q: r.append(hallazgo("mal", "Una tarea programada es peligrosa", "Cada cierto tiempo " + q + "."))
    return r

def procesos():
    r, vistos = [], set()
    for d in glob.glob("/proc/[0-9]*"):
        try: exe = os.readlink(d + "/exe")
        except OSError: exe = ""
        n = _leer(d + "/comm").strip(); args = _leer(d + "/cmdline").split("\0")
        if (n, exe) in vistos: continue
        vistos.add((n, exe)); b = os.path.basename(exe.replace(" (deleted)", ""))
        if (exe and (MINEROS.match(b) or MINEROS.match(n))) or any(x.startswith(("stratum+tcp://", "stratum+ssl://")) for x in args): r.append(hallazgo("mal", "Alguien puede estar minando con tu PC: " + (n or b), "Este programa usa tu procesador para ganar criptomonedas.", exe or None))
        elif TEMPORAL.match(exe) and not re.match(r"^(/tmp|/var/tmp)/(\.mount_|appimage|steam|_MEI)", exe): r.append(hallazgo("ojo", "Un programa corre desde una carpeta temporal: " + n, "Los programas normales no hacen eso. Puede ser un instalador que abriste tú.", exe))
    return r

def sistema():
    r = []; t = _leer("/etc/ld.so.preload").strip()
    if t and not re.fullmatch(r"(\S*/lib(gamemodeauto|mimalloc|jemalloc)\S*\s*)+", t): r.append(hallazgo("mal", "El sistema carga código extra en todos los programas", "Es un truco común para esconder virus: " + t[:80], "/etc/ld.so.preload"))
    ex = [l.split(":")[0] for l in _leer("/etc/passwd").splitlines() if l.count(":") >= 6 and l.split(":")[2] == "0" and l.split(":")[0] != "root"]
    if ex: r.append(hallazgo("mal", "Hay otra cuenta con control total: " + ", ".join(ex), "Solo «root» debería tener ese poder.", "/etc/passwd"))
    raros = []
    for l in _leer("/etc/hosts").splitlines():
        c = l.split("#")[0].split()
        if len(c) > 1 and not re.match(r"^(127\.|0\.0\.0\.0|::|fe00|ff0|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)", c[0]): raros += [x for x in c[1:] if "." in x]
    if raros: r.append(hallazgo("ojo", "Hay páginas que apuntan a otro lugar", "Tu PC manda " + ", ".join(raros[:3]) + " a una dirección puesta a mano. Puede ser una página falsa.", "/etc/hosts"))
    return r

BUENOS = re.compile(r"(^|\.)(debian\.org|umbraos\.netlify\.app|steampowered\.com|mozilla\.org|google\.com|brave\.com|microsoft\.com|spotify\.com|vscodium\.com|opera\.com|vivaldi\.com|winehq\.org|nvidia\.com|docker\.com|signal\.org|virtualbox\.org|flathub\.org|discord\.com|obsproject\.com)$")
def repositorios():
    r, vistos = [], set()
    for f in ["/etc/apt/sources.list"] + glob.glob("/etc/apt/sources.list.d/*"):
        if not f.endswith((".list", ".sources")): continue
        for l in _leer(f).splitlines():
            if l.strip().startswith("#"): continue
            for h, resto in re.findall(r"https?://([^/\s]+)(\S*)", l):
                if BUENOS.search(h) or (h == "zixlap.github.io" and resto.startswith("/umbra-apt")) or h in vistos: continue
                vistos.add(h); r.append(hallazgo("info", "Instalas programas desde " + h, "No es de Debian ni de UMBRA. Está bien si lo agregaste tú.", f))
    return r

def carpetas():
    c = [os.path.join(HOME, x) for x in ("Descargas", "Downloads", "Escritorio", "Desktop")]
    for l in _leer(HOME + "/.config/user-dirs.dirs").splitlines():
        m = re.match(r'^XDG_(DOWNLOAD|DESKTOP)_DIR="(.+)"$', l)
        if m: c.append(m.group(2).replace("$HOME", HOME))
    return [x for x in dict.fromkeys(os.path.realpath(y) for y in c) if os.path.isdir(x) and x != os.path.realpath(HOME)]
DOBLE = re.compile(r"\.(pdf|docx?|xlsx?|jpe?g|png|gif|mp[34]|txt|zip|avi|mkv)\s*\.(exe|scr|bat|cmd|com|pif|vbs|js|jar|msi|sh|run|desktop|lnk)$", re.I)
def descargas(limite=20000):
    r, n = [], 0
    for base in carpetas():
        for d, ds, fs in os.walk(base):
            ds[:] = [x for x in ds if x not in ("node_modules", ".git", "steamapps")]
            if d[len(base):].count(os.sep) >= 4: ds[:] = []
            for f in fs:
                n += 1
                if n > limite: return r
                p = os.path.join(d, f)
                if os.path.islink(p): continue
                if DOBLE.search(f): r.append(hallazgo("mal", "Archivo disfrazado: " + f, "Parece un documento o una foto, pero en realidad es un programa. No lo abras.", p)); continue
                if f.lower().endswith((".sh", ".desktop", ".run", ".command")):
                    try: chico = os.path.getsize(p) < 2000000
                    except OSError: continue
                    q = _patrones(_leer(p)) if chico else None
                    if q: r.append(hallazgo("ojo", "Revisa este archivo antes de abrirlo: " + f, "Si lo ejecutas, " + q + ".", p))
    return r

VITALES = ["coreutils", "bash", "login", "passwd", "sudo", "util-linux", "libc6", "libpam-modules", "systemd", "procps", "apt", "dpkg", "openssh-client", "openssh-server"]
def integridad():
    """los programas mas importantes deben ser identicos a los que publico Debian"""
    hay = [p for p in VITALES if glob.glob("/var/lib/dpkg/info/%s.list" % p) or glob.glob("/var/lib/dpkg/info/%s:*.list" % p)]
    mal = [m.group(1) for m in re.finditer(r"^..5\S*\s+(?!c )(/\S+)$", _run(["dpkg", "--verify"] + hay, 180), re.M) if re.match(r"^(/usr)?/(s?bin|lib|lib64|lib/x86_64-linux-gnu)/", m.group(1))]
    return [hallazgo("mal", "Un programa del sistema fue cambiado: " + os.path.basename(p), "No es igual al original de Debian. Repara las actualizaciones y vuelve a analizar.", p) for p in mal[:8]]

PASOS = [("Programas que arrancan solos", arranque), ("Programas abiertos ahora", procesos), ("Ajustes importantes del sistema", sistema), ("Archivos originales de Debian", integridad), ("De dónde se instalan programas", repositorios), ("Descargas y escritorio", descargas)]
def analizar(aviso=lambda i, n, t: None, parar=lambda: False):
    res, sin = [], []
    for i, (t, f) in enumerate(PASOS):
        if parar(): break
        aviso(i, len(PASOS), t)
        try: res += f()
        except Exception: sin.append(t)
    aviso(len(PASOS), len(PASOS), "")
    o = {"mal": 0, "ojo": 1, "info": 2}; res.sort(key=lambda h: o[h["nivel"]]); return res, sin

CUARENTENA = os.path.join(HOME, ".local/share/umbra/cuarentena")
def se_puede_aislar(h):
    p = h.get("ruta"); return bool(p) and h["nivel"] != "info" and os.path.isfile(p) and os.path.realpath(p).startswith(os.path.realpath(HOME) + os.sep) and os.path.basename(p) not in (".bashrc", ".profile", ".bash_profile", ".xprofile", ".xsessionrc")
def aislar(p):
    """lo guarda aparte y sin permiso de abrirse. Nunca borra: se puede recuperar"""
    import json, shutil, time
    os.makedirs(CUARENTENA, mode=0o700, exist_ok=True); base = time.strftime("%Y%m%d-%H%M%S-") + os.path.basename(p) + ".aislado"; d = os.path.join(CUARENTENA, base); i = 1
    while os.path.exists(d): d = os.path.join(CUARENTENA, "%d-%s" % (i, base)); i += 1
    shutil.move(p, d); os.chmod(d, 0o400)
    with open(os.path.join(CUARENTENA, "lista.jsonl"), "a") as f: f.write(json.dumps(dict(estaba=p, ahora=d), ensure_ascii=False) + "\n")
    return d
if __name__ == "__main__":
    r, s = analizar(lambda i, n, t: print("%d/%d %s" % (i, n, t)))
    for h in r: print(h)
    print("sin revisar:", s)
