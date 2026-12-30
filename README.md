# UMBRA OS

Distribución Linux basada en Debian 13 para darle otra oportunidad a las PCs con poca RAM. Gratis y en español.

![Escritorio de UMBRA OS](img/cap-escritorio.jpg)

**Descarga:** https://umbraos.netlify.app (versión 1.2)

La idea salió de una PC de 4 GB que con Windows estaba al 80% de RAM sin tener nada abierto.

## Qué trae

- Escritorio Xfce 4.20 con apps propias: isla con controles de música, dock, centro de control, ajustes y tienda
- Firefox en español
- Steam y modo juego
- Tienda con apps de Flathub
- Luz nocturna y atajos de teclado
- Página de salud del equipo y revisión de seguridad
- Se puede probar desde la USB sin instalar nada, y se instala sin internet

| | |
|---|---|
| ![Temas y colores en Ajustes](img/cap-apariencia.jpg) | ![Salud y seguridad](img/cap-salud.jpg) |
| ![Dock a la izquierda](img/cap-dock.jpg) | ![Pantalla de bloqueo](img/cap-bloqueo.jpg) |
| ![Menú de apagado](img/cap-apagar.jpg) | ![Menú de apps](img/cap-menu.jpg) |

## Novedades de la 1.2

- El dock se puede poner abajo, a la izquierda o a la derecha, y se le cambia el tamaño y la transparencia
- Foto de perfil y cuatro estilos de reloj
- Las carpetas, el bloqueo y el inicio de sesión también siguen el color del tema
- Tu tema se comparte con un código corto
- Salud y seguridad: estado del disco, batería, memoria y temperatura, revisión de seguridad y reparación de actualizaciones a medias
- Menú de apagado nuevo
- Se instala sin internet

### Si ya tienes UMBRA

No hay que reinstalar. En la 1.1 o la 1.1.1, abre la app Actualizaciones y actualiza.

En la 1.0, abre la terminal y pega esto una sola vez:

```
curl -fsSL https://zixlap.github.io/umbra-apt/instalar.sh | sudo sh
```

Después reinicia.

## Requisitos

| | Mínimo |
|---|---|
| Procesador | Intel o AMD de 64 bits |
| RAM | 4 GB |
| Disco | 30 GB si la vas a instalar |
| USB | 4 GB |
| Arranque | BIOS o UEFI |

## Cómo probarla

1. Descarga la ISO y compara su SHA256 con el de abajo.
2. Grábala en una USB con Rufus, Ventoy o Balena Etcher. Esto borra lo que tenga la USB.
3. Arranca la PC desde la USB y elige **Probar UMBRA OS**. Si la USB sale dos veces en el menú de arranque, usa la que dice UEFI.
4. Revisa que te funcionen el Wi-Fi, el sonido y la pantalla.
5. Si te gusta, abre **Instalar UMBRA OS** en el escritorio.

Anota el usuario y la contraseña que pongas en el instalador, los vas a necesitar para entrar. Haz una copia de tus archivos antes de instalar. Si usas todo el disco, se borra lo que tenga.

## Verificar la descarga

```
6857b6c2c8b015c6f0649de9a16742472791708be770bf56778fdd058f94c488  umbra-os-1.2-amd64.iso
```

Linux:

```
sha256sum umbra-os-1.2-amd64.iso
```

Windows (PowerShell):

```
Get-FileHash umbra-os-1.2-amd64.iso -Algorithm SHA256
```

## Problemas conocidos

- Al probar desde la USB, Salud y seguridad puede decir que queda poco espacio. Ahí usa la RAM como disco; ya instalada muestra el espacio real.
- A veces la isla deja de mostrar la canción. Se arregla apagando y prendiendo la pastilla desde el centro de control.
- Con dos pantallas en Duplicar, usa la misma resolución en las dos. Si no, los clics pueden caer en otro lado.
- Si el teclado deja de escribir o activa atajos solo, presiona y suelta Shift, Ctrl, Alt y la tecla Windows.
- Si sale un error de Secure Boot, desactívalo en la BIOS.
- Instalarla junto a Windows todavía está poco probado.

## Reportar un error

Abre un [issue](../../issues/new/choose) o avisa en el [Discord](https://discord.gg/J5YGX3QNE). Ayuda mucho saber qué PC tienes, qué estabas haciendo y qué pasó. No pongas contraseñas ni datos personales, los issues son públicos.

## Código

En [`paquete/`](paquete) está el código de `umbra-sistema` 1.2, el paquete que instala y actualiza las apps de UMBRA. Son los mismos archivos que le llegan a los usuarios.

| Qué | Dónde |
|---|---|
| Dock, menú, isla, centro de control, ajustes, tienda, apagado | [`paquete/usr/local/bin`](paquete/usr/local/bin) |
| Salud, revisión de seguridad, temas, color y reloj | [`paquete/usr/local/lib/umbra`](paquete/usr/local/lib/umbra) |
| Reparar actualizaciones a medias | [`paquete/usr/local/sbin`](paquete/usr/local/sbin) |
| Lo que hace el paquete al instalarse | [`paquete/DEBIAN/postinst`](paquete/DEBIAN/postinst) |
| Fondos, logo y animación de arranque | [`paquete/usr/share`](paquete/usr/share) |

Para comprobar que el paquete publicado es este mismo código:

```
sh comparar.sh
```

Para armarlo tú mismo:

```
sh construir.sh
```

### Lo que no está aquí

- La configuración con la que se construye la ISO y algunos programas que solo vienen en ella. Todavía falta ordenarla para publicarla.
- La llave privada con la que se firman las actualizaciones. Esa no se publica nunca. La pública está en `paquete/usr/share/keyrings`.
- La dirección privada a la que llegan los reportes que mandas desde Ajustes.

### Licencia

El código está bajo la [GPL 3](LICENSE): puedes usarlo, estudiarlo, cambiarlo y compartirlo, y si compartes una versión modificada tiene que llevar la misma licencia y su código.

El nombre UMBRA OS y el logo de la manta identifican a este proyecto y no entran en esa licencia. Si haces tu propia versión, ponle otro nombre y otro logo.

UMBRA usa paquetes de Debian, cada uno con su propia licencia. Su código fuente se puede consultar en https://sources.debian.org

## Créditos

Creado por ZIXLAP. Publicidad e ideas: Itam. Se usó IA como ayuda para programar; las decisiones y las pruebas en máquinas virtuales y en PC real se hicieron a mano.

Basado en Debian. UMBRA OS no está afiliado al Proyecto Debian.

[Web](https://umbraos.netlify.app) · [TikTok](https://www.tiktok.com/@umbraos) · [Discord](https://discord.gg/J5YGX3QNE)
