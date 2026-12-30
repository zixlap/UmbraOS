# UMBRA: mide la salud del equipo. Solo lee; no cambia nada y no necesita permisos.
# Regla: nunca inventar un numero. Si algo no se puede medir, se dice con palabras.
import glob, os, re, subprocess

def _leer(p, d=""):
    try: return open(p, errors="replace").read().strip()
    except OSError: return d
def _run(a, t=15):
    try: return subprocess.run(a, capture_output=True, text=True, errors="replace", timeout=t, env=dict(os.environ, LC_ALL="C")).stdout
    except Exception: return ""
def _num(p):
    try: return int(_leer(p))
    except ValueError: return None
def gb(b): return ("%.1f GB" % (b / 1e9)) if b < 1e11 else ("%.0f GB" % (b / 1e9))
def pieza(clave, nombre, nivel, etiqueta, detalle, pct=None, consejo=""):
    return dict(clave=clave, nombre=nombre, nivel=nivel, etiqueta=etiqueta, detalle=detalle, pct=pct, consejo=consejo)

# ---- discos (udisks2 da los datos SMART sin pedir clave) ----
def _discos_udisks():
    from gi.repository import Gio, GLib
    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    def llamar(ruta, iface, metodo, args, tipo): return bus.call_sync("org.freedesktop.UDisks2", ruta, iface, metodo, args, GLib.VariantType(tipo), Gio.DBusCallFlags.NONE, 8000, None).unpack()
    objs = llamar("/org/freedesktop/UDisks2", "org.freedesktop.DBus.ObjectManager", "GetManagedObjects", None, "(a{oa{sa{sv}}})")[0]; res = []
    for ruta, ifs in objs.items():
        d = ifs.get("org.freedesktop.UDisks2.Drive")
        if not d or d.get("Removable") or d.get("Optical") or d.get("ConnectionBus") == "usb" or not d.get("Size"): continue
        x = dict(modelo=(d.get("Model") or "Disco").strip(), bytes=d["Size"], giro=d.get("RotationRate", 0), smart=False, falla=False, malos=None, vida=None, temp=None, horas=None)
        a = ifs.get("org.freedesktop.UDisks2.Drive.Ata"); n = ifs.get("org.freedesktop.UDisks2.NVMe.Controller")
        if a and a.get("SmartSupported") and a.get("SmartEnabled") and a.get("SmartUpdated"):
            x.update(smart=True, falla=bool(a.get("SmartFailing")), malos=a.get("SmartNumBadSectors", -1), temp=a.get("SmartTemperature", 0) - 273.15 if a.get("SmartTemperature") else None, horas=a.get("SmartPowerOnSeconds", 0) // 3600 or None)
            try:
                for at in llamar(ruta, "org.freedesktop.UDisks2.Drive.Ata", "SmartGetAttributes", GLib.Variant("(a{sv})", ({},)), "(a(ysqiiixia{sv}))")[0]:
                    if at[0] in (177, 202, 231, 233) and not x["giro"] and 0 < at[3] <= 100: x["vida"] = min(x["vida"] or 100, at[3])
            except Exception: pass
        elif n and n.get("SmartUpdated"):
            av = n.get("SmartCriticalWarning") or []
            x.update(smart=True, falla=bool(set(av) & {"degraded", "readonly", "spare"}), temp=n.get("SmartTemperature", 0) - 273.15 if n.get("SmartTemperature") else None, horas=n.get("SmartPowerOnHours") or None)
            try: x["vida"] = max(0, 100 - int(llamar(ruta, "org.freedesktop.UDisks2.NVMe.Controller", "SmartGetAttributes", GLib.Variant("(a{sv})", ({},)), "(a{sv})")[0]["percent_used"]))
            except Exception: pass
        res.append(x)
    return res

def discos():
    try: lista = _discos_udisks()
    except Exception: lista = []
    res = []
    for i, d in enumerate(lista):
        solido = not d["giro"]; nombre = ("Disco SSD" if solido else "Disco duro") + (" %d" % (i + 1) if len(lista) > 1 else "")
        extra = [d["modelo"], gb(d["bytes"])]
        if d["temp"]: extra.append("%d °C" % round(d["temp"]))
        if d["horas"]: extra.append("{:,} horas de uso".format(d["horas"]))
        det = " · ".join(extra); k = "disco%d" % i; malos = d["malos"] if (d["malos"] or 0) > 0 else 0
        if d["falla"]: res.append(pieza(k, nombre, "mal", "Puede fallar", det, 5, "El propio disco avisa que puede fallar. Guarda hoy mismo tus archivos en otro lugar."))
        elif malos: res.append(pieza(k, nombre, "mal" if malos >= 50 else "ojo", "%d zonas dañadas" % malos, det, 15 if malos >= 50 else 45, "El disco tiene zonas dañadas. Haz una copia de lo importante y vigila si el número sube."))
        elif d["vida"] is not None:
            v = d["vida"]; res.append(pieza(k, nombre, "bien" if v >= 30 else "ojo" if v >= 10 else "mal", "%d %% de vida" % v, det, v, "" if v >= 30 else "Le queda poca vida. Ve pensando en cambiarlo y guarda una copia de lo importante."))
        elif d["smart"]: res.append(pieza(k, nombre, "bien", "Sin daños", det, 100))
        else: res.append(pieza(k, nombre, "nd", "Sin datos", det + " · no comparte su estado", None))
    return res

def espacio():
    s = os.statvfs("/"); tot = s.f_blocks * s.f_frsize; lib = s.f_bavail * s.f_frsize; p = round(lib * 100 / max(1, tot))
    niv = "mal" if p < 5 or lib < 2e9 else "ojo" if p < 12 or lib < 6e9 else "bien"
    return [pieza("espacio", "Espacio libre", niv, "%d %% libre" % p, "%s libres de %s" % (gb(lib), gb(tot)), p, "" if niv == "bien" else "Queda poco espacio. Borra descargas viejas o vacía la papelera; sin espacio las actualizaciones fallan.")]

def memoria():
    m = {l.split(":")[0]: int(l.split()[1]) * 1024 for l in _leer("/proc/meminfo").splitlines() if l.endswith("kB")}
    tot = m.get("MemTotal", 0); lib = m.get("MemAvailable", 0)
    if not tot: return []
    p = round(lib * 100 / tot); err = sum(_num(f) or 0 for f in glob.glob("/sys/devices/system/edac/mc/mc*/ue_count"))
    if err: return [pieza("ram", "Memoria RAM", "mal", "Con errores", "%d errores detectados por la placa" % err, 10, "La memoria está fallando. Conviene revisarla o cambiarla.")]
    niv = "ojo" if p < 10 else "bien"
    return [pieza("ram", "Memoria RAM", niv, "%d %% libre" % p, "%.1f GB libres de %.1f GB" % (lib / 2**30, tot / 2**30), p, "" if niv == "bien" else "Casi no queda memoria. Cierra programas o pestañas que no uses.")]

def _temp_cpu():
    t = []
    for h in glob.glob("/sys/class/hwmon/hwmon*"):
        if _leer(h + "/name") in ("coretemp", "k10temp", "k8temp", "fam15h_power", "zenpower", "cpu_thermal"): t += [_num(f) for f in glob.glob(h + "/temp*_input")]
    if not [x for x in t if x]:
        for z in glob.glob("/sys/class/thermal/thermal_zone*"):
            if re.search(r"x86_pkg|cpu|acpitz", _leer(z + "/type")): t.append(_num(z + "/temp"))
    t = [x / 1000 for x in t if x and 5000 < x < 130000]
    return max(t) if t else None

def procesador():
    n = next((l.split(":", 1)[1].strip() for l in _leer("/proc/cpuinfo").splitlines() if l.startswith("model name")), "Procesador")
    n = re.sub(r"\((R|TM)\)|CPU|Processor|@.*", "", n); n = re.sub(r"\s+", " ", n).strip(); t = _temp_cpu()
    if t is None: return [pieza("cpu", "Procesador", "nd", "Sin sensor", n + " · no comparte su temperatura", None)]
    niv = "mal" if t >= 95 else "ojo" if t >= 85 else "bien"
    return [pieza("cpu", "Procesador", niv, "%d °C" % round(t), n, max(4, min(100, round(100 - max(0, t - 45) * 1.7))), "" if niv == "bien" else "Está muy caliente. Limpia el ventilador, no lo uses sobre la cama y, si es vieja, cámbiale la pasta térmica.")]

def baterias():
    res = []
    bs = [b for b in sorted(glob.glob("/sys/class/power_supply/*")) if _leer(b + "/type") == "Battery" and _leer(b + "/scope") != "Device" and _leer(b + "/present", "1") != "0"]
    for i, b in enumerate(bs):
        n = "Batería" + (" %d" % (i + 1) if len(bs) > 1 else ""); full = _num(b + "/energy_full") or _num(b + "/charge_full"); dis = _num(b + "/energy_full_design") or _num(b + "/charge_full_design")
        cic = _num(b + "/cycle_count"); car = _num(b + "/capacity"); det = " · ".join(x for x in ("cargada al %d %%" % car if car is not None else "", "%d ciclos" % cic if cic else "") if x) or "Sin más datos"
        if not full or not dis: res.append(pieza("bat%d" % i, n, "nd", "Sin datos", det + " · no comparte su desgaste", None)); continue
        if full >= dis and (cic or 0) >= 100: res.append(pieza("bat%d" % i, n, "nd", "Funcionando", det + " · no comparte su desgaste real", None)); continue      # con cientos de cargas y "como nueva": ese dato no es de fiar, no se inventa un porcentaje
        v = max(0, min(100, round(full * 100 / dis))); niv = "bien" if v >= 60 else "ojo" if v >= 30 else "mal"
        res.append(pieza("bat%d" % i, n, niv, "%d %% de vida" % v, det, v, "" if niv == "bien" else "Ya no guarda la carga de antes. Funciona, pero durará menos sin el cargador."))
    return res

def grafica():
    drv = [os.path.basename(os.path.realpath(d)) for d in glob.glob("/sys/class/drm/card[0-9]/device/driver")]
    if not drv: return []
    lsp = [re.sub(r"\s*\(rev.*", "", l.split(": ", 1)[-1]) for l in _run(["lspci"]).splitlines() if re.search(r"VGA|3D|Display", l)]
    n = re.sub(r"Advanced Micro Devices, Inc\. \[AMD/ATI\]", "AMD", lsp[0]) if lsp else "Gráfica"; n = re.sub(r"Corporation |Integrated Graphics Controller|Graphics Controller", "", n).strip()[:52]
    malo = all(d in ("simple-framebuffer", "simpledrm", "vesafb", "efifb") for d in drv)
    return [pieza("gpu", "Gráfica", "ojo" if malo else "bien", "Sin su controlador" if malo else "Funcionando", n, 40 if malo else 100, "Está usando un modo básico y lento. Busca actualizaciones para ver si aparece su controlador." if malo else "")]

def actualizaciones():
    """estado de los paquetes: detecta una actualizacion cortada a la mitad"""
    n = 0
    if not os.path.exists("/var/lib/dpkg/status"): return dict(nivel="nd", titulo="Sin datos", detalle="Este sistema no usa los paquetes de UMBRA.")
    for l in _leer("/var/lib/dpkg/status").splitlines():
        if l.startswith("Status: ") and (l.split()[-1] in ("half-installed", "unpacked", "half-configured", "triggers-awaited", "triggers-pending") or " reinstreq " in l): n += 1
    corte = bool(glob.glob("/var/lib/dpkg/updates/[0-9]*"))
    sin = [k for k in (os.path.basename(f)[8:] for f in glob.glob("/boot/vmlinuz-*")) if os.path.isdir("/lib/modules/" + k) and not os.path.exists("/boot/initrd.img-" + k)]      # sin sus modulos es resto de un nucleo ya quitado
    if corte or n or sin: return dict(nivel="mal", titulo="Una actualización quedó a medias", detalle=("%d programa%s sin terminar de instalar. " % (n, "" if n == 1 else "s") if n else "") + "Se puede reparar con un clic.")
    return dict(nivel="bien", titulo="Sin nada roto", detalle="Todos los programas están bien instalados.")

def revisar():
    p = []
    for f in (discos, baterias, procesador, memoria, espacio, grafica):
        try: p += f()
        except Exception: pass
    return p

def nota(piezas, act=None):
    """0 a 100. Lo que no se puede medir no suma ni resta."""
    n = 100.0
    for p in piezas:
        if p["clave"].startswith("disco"): n -= {"mal": 45, "ojo": 18}.get(p["nivel"], 0)
        elif p["clave"] in ("ram", "cpu"): n -= {"mal": 30, "ojo": 8}.get(p["nivel"], 0)
        else: n -= {"mal": 15, "ojo": 8}.get(p["nivel"], 0)
        if p["pct"] is not None and p["nivel"] == "bien" and (p["clave"].startswith("bat") or "vida" in p["etiqueta"]): n -= (100 - p["pct"]) * .12
    if act and act["nivel"] == "mal": n -= 15
    if (act and act["nivel"] == "mal") or any(p["nivel"] == "mal" for p in piezas): n = min(n, 84)      # con algo roto nunca dice "muy bien"
    return max(3, min(100, round(n)))
def frase(n): return ("Tu equipo está muy bien" if n >= 85 else "Está bien, con detalles por revisar" if n >= 65 else "Necesita un poco de atención" if n >= 40 else "Necesita ayuda pronto")
if __name__ == "__main__":
    P = revisar(); A = actualizaciones()
    for p in P: print("%-16s %-5s %-18s %s %s" % (p["nombre"], p["nivel"], p["etiqueta"], p["pct"], p["detalle"]))
    print(A); print(nota(P, A), frase(nota(P, A)))
