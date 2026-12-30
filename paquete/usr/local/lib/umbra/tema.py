# UMBRA 1.2: tu tema en un codigo corto (UMBRA-XXXX-XXXX-XXXX). Lleva fondo, color, reloj y dock.
# El codigo solo trae numeros: no puede traer programas, enlaces ni rutas. Lo que no se entienda se rechaza.
import json, os, re, zlib
CONF = os.path.expanduser("~/.config/umbra"); LETRAS = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"          # sin I, L, O ni U: se confunden al copiarlas
F, B = "/usr/share/umbra/fondos/", "/usr/share/backgrounds/umbra/"
# El orden NO se cambia nunca: los codigos viejos dependen de el. Los fondos nuevos van al final (hasta 31).
FONDOS = [None, B + "fondo.png", F + "umbra-neon.jpg", F + "umbra-aurora-boreal.jpg", F + "umbra-luna-roja.jpg", F + "umbra-minimal.jpg", F + "umbra-manta-discreta.jpg", F + "umbra-manta-plata.jpg", F + "umbra-manta-roja.jpg", F + "umbra-manta-rosa.jpg", F + "umbra-manta-verde.jpg",
          F + "umbra-anillos.jpg", F + "umbra-aurora.png", F + "umbra-estrellas.jpg", F + "umbra-horizonte.png", F + "umbra-medianoche.png", F + "umbra-nebulosa.jpg", F + "umbra-ondas.jpg", F + "umbra-rejilla.jpg"]
RELOJES = ["normal", "delgado", "palabras", "cristal"]; LADOS = ["abajo", "izquierda", "derecha"]; TAMS = [24, 30, 38, 46]
CAMPOS = [("ver", 3), ("fondo", 5), ("modo", 2), ("rgb", 24), ("reloj", 2), ("lado", 2), ("tam", 2), ("opaco", 5), ("crecen", 1)]; N = sum(b for _c, b in CAMPOS); SUMA = 60 - N
def _suma(v): return zlib.crc32(b"UMBRA" + v.to_bytes(8, "big")) & ((1 << SUMA) - 1)

def a_codigo(t):
    """t: fondo (ruta), modo ('fondo', 'azul' o '#RRGGBB'), reloj, dock{lado,tam,opaco,crecen}"""
    m = t["modo"]; d = t["dock"]
    x = dict(ver=1, fondo=FONDOS.index(t["fondo"]) if t["fondo"] in FONDOS else 0, modo={"fondo": 0, "azul": 1}.get(m, 2), rgb=int(m[1:], 16) if m.startswith("#") else 0, reloj=RELOJES.index(t["reloj"]), lado=LADOS.index(d["lado"]), tam=min(range(4), key=lambda i: abs(TAMS[i] - d["tam"])), opaco=round(d["opaco"] * 31 / 100), crecen=int(bool(d["crecen"])))
    v = 0
    for c, b in CAMPOS: v = v << b | x[c]
    v = v << SUMA | _suma(v); s = "".join(LETRAS[v >> 5 * i & 31] for i in range(11, -1, -1)); return "UMBRA-%s-%s-%s" % (s[:4], s[4:8], s[8:])

def de_codigo(s):
    """devuelve el tema, o lanza ValueError con un mensaje para la persona"""
    s = s.upper(); s = re.sub(r"^.*?UMBRA", "", s, count=1, flags=re.S) if "UMBRA" in s else s; s = re.sub(r"[\s\-–—_.]", "", s).translate(str.maketrans("OIL", "011"))[:40]
    if len(s) != 12 or any(c not in LETRAS for c in s): raise ValueError("Ese código no está completo. Se ve así: UMBRA-XXXX-XXXX-XXXX")
    v = 0
    for c in s: v = v << 5 | LETRAS.index(c)
    k, v = v & ((1 << SUMA) - 1), v >> SUMA
    if k != _suma(v): raise ValueError("Ese código tiene una letra cambiada. Cópialo otra vez.")
    x = {}
    for c, b in reversed(CAMPOS): x[c] = v & ((1 << b) - 1); v >>= b
    if x["ver"] != 1 or x["fondo"] >= len(FONDOS) or x["modo"] == 3 or x["lado"] == 3: raise ValueError("Ese tema es de una UMBRA más nueva. Actualiza y vuelve a intentar.")
    return dict(fondo=FONDOS[x["fondo"]], modo=("fondo", "azul", "#%06X" % x["rgb"])[x["modo"]], reloj=RELOJES[x["reloj"]], dock=dict(lado=LADOS[x["lado"]], tam=TAMS[x["tam"]], opaco=round(x["opaco"] * 100 / 31), crecen=bool(x["crecen"])))

def _leer(a, d=""):
    try: return open(os.path.join(CONF, a)).read().strip()
    except OSError: return d
def _poner(a, v):
    p = os.path.join(CONF, a); open(p + ".tmp", "w").write(str(v)); os.replace(p + ".tmp", p)
def actual(fondo):
    """el tema que tiene puesto la persona ahora mismo"""
    c = _leer("acento-color"); modo = "fondo" if _leer("acento-auto", "1") != "0" else c.upper() if re.fullmatch(r"#[0-9A-Fa-f]{6}", c) else "azul"
    if modo == "fondo" and fondo not in FONDOS:                       # el fondo es tuyo y no viaja: se manda el color que se ve
        m = re.search(r"^BORDE=(#[0-9A-Fa-f]{6})$", _leer("acento.conf"), re.M); modo = m.group(1).upper() if m else "azul"
    d = dict(lado="abajo", tam=30, opaco=86, crecen=True)
    try: g = json.loads(_leer("dock-estilo.json", "{}")); d.update({k: g[k] for k in d if type(g.get(k)) is type(d[k])})
    except (ValueError, AttributeError, TypeError): pass
    if d["lado"] not in LADOS: d["lado"] = "abajo"
    d["opaco"] = max(0, min(100, d["opaco"])); r = _leer("reloj-estilo"); return dict(fondo=fondo, modo=modo, reloj=r if r in RELOJES else "normal", dock=d)
def aplicar(t, poner_fondo, acento):
    """poner_fondo(ruta) y acento() los da Ajustes"""
    os.makedirs(CONF, exist_ok=True); f = t["fondo"] if t["fondo"] and os.path.isfile(t["fondo"]) else None
    _poner("acento-tema", ""); _poner("acento-auto", 1 if t["modo"] == "fondo" else 0); _poner("acento-color", {"fondo": "auto", "azul": ""}.get(t["modo"], t["modo"])); _poner("reloj-estilo", t["reloj"]); _poner("dock-estilo.json", json.dumps(t["dock"]))
    if f: poner_fondo(f)
    if t["modo"] != "fondo" and f: _poner("acento-tema", f)
    acento(); return bool(f) or not t["fondo"]
