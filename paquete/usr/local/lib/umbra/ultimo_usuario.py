# El inicio de sesion recuerda solo al ultimo que entro. En una instalacion nueva todavia no entro nadie:
# si la computadora tiene un solo usuario, se deja elegido para que pida solo la clave. No toca claves ni permisos.
import configparser, os, pwd, sys
ESTADO = "/var/lib/lightdm/.cache/lightdm-gtk-greeter/state"

def personas():
    try: validas = {l.strip() for l in open("/etc/shells") if l.startswith("/")}
    except OSError: validas = {"/bin/bash", "/bin/sh", "/usr/bin/bash"}
    return [p.pw_name for p in pwd.getpwall() if 1000 <= p.pw_uid < 60000 and p.pw_shell in validas]

def main():
    dueno = pwd.getpwnam("lightdm"); quienes = personas(); c = configparser.RawConfigParser(strict=False)
    try: c.read(ESTADO)
    except configparser.Error: return
    # si el ultimo es alguien de verdad, se respeta. "*other" o un nombre mal escrito no cuentan
    if c.get("greeter", "last-user", fallback="") in quienes or len(quienes) != 1: return
    if not c.has_section("greeter"): c.add_section("greeter")
    c.set("greeter", "last-user", quienes[0])
    # se escribe como el usuario lightdm: asi nunca se tocan archivos de nadie mas
    os.setgroups([]); os.setgid(dueno.pw_gid); os.setuid(dueno.pw_uid); os.umask(0o077)
    os.makedirs(os.path.dirname(ESTADO), exist_ok=True)
    with open(ESTADO + ".umbra", "w") as f: c.write(f, space_around_delimiters=False)
    os.replace(ESTADO + ".umbra", ESTADO)
if __name__ == "__main__":
    try: main()
    except Exception as e: print(e, file=sys.stderr)
