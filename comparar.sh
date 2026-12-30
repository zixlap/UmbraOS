#!/bin/sh
# Baja el paquete publicado y lo compara con el codigo de este repositorio. Necesita curl y dpkg-deb.
set -e
cd "$(dirname "$0")"
v=$(sed -n 's/^Version: //p' paquete/DEBIAN/control); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
if [ -n "$1" ]; then cp "$1" "$t/u.deb"; else curl -fsSL "https://zixlap.github.io/umbra-apt/umbra-sistema_${v}_all.deb" -o "$t/u.deb"; fi
dpkg-deb -R "$t/u.deb" "$t/publicado"
if diff -r "$t/publicado" paquete; then echo "IGUALES: el paquete publicado $v es este codigo"; else echo "HAY DIFERENCIAS"; exit 1; fi
