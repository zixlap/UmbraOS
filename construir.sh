#!/bin/sh
# Arma el paquete umbra-sistema con el contenido de paquete/. Necesita dpkg-deb.
set -e
cd "$(dirname "$0")"
v=$(sed -n 's/^Version: //p' paquete/DEBIAN/control); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
cp -r paquete "$t/p"
# al subir por la web de GitHub se pierden los permisos: aqui se ponen los correctos
find "$t/p" -type d -exec chmod 755 {} +
find "$t/p" -type f -exec chmod 644 {} +
chmod 755 "$t/p/DEBIAN/postinst" "$t"/p/usr/local/bin/* "$t"/p/usr/local/sbin/*
dpkg-deb --root-owner-group -Zxz --build "$t/p" "umbra-sistema_${v}_all.deb"
