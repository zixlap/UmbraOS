# UMBRA OS

Distribución Linux basada en Debian 13 para darle otra oportunidad a las PCs con poca RAM. Gratis y en español.

![Escritorio de UMBRA OS](img/cap-escritorio.jpg)

**Descarga:** https://umbraos.netlify.app (versión 1.1)

La idea salió de una PC de 4 GB que con Windows estaba al 80% de RAM sin tener nada abierto.

## Qué trae

- Escritorio Xfce 4.20 con apps propias: isla con controles de música, dock, centro de control, ajustes y tienda
- Firefox en español
- Steam y modo juego
- Tienda con apps de Flathub
- Luz nocturna y atajos de teclado
- Se puede probar desde la USB sin instalar nada

| | |
|---|---|
| ![Temas y colores en Ajustes](img/cap-apariencia.jpg) | ![Menú de apps](img/cap-menu.jpg) |
| ![Centro de control](img/cap-centro.jpg) | ![Pantalla de bloqueo](img/cap-bloqueo.jpg) |

## Novedades de la 1.1

- Logo nuevo: la manta de cristal, con su animación al encender
- Cinco temas de un clic y selector de color. El dock, el menú y las apps siguen el color del fondo
- El Wi-Fi abre directo la lista de redes y avisa si la clave está mal
- Hora automática
- El fondo de pantalla ya no se cambia solo al reiniciar
- Las actualizaciones de UMBRA llegan por la app Actualizaciones

### Si ya tienes la 1.0

No hay que reinstalar. Abre la terminal y pega esto una sola vez:

```
curl -fsSL https://zixlap.github.io/umbra-apt/instalar.sh | sudo sh
```

Después reinicia. De ahí en adelante las actualizaciones llegan solas.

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
3. Arranca la PC desde la USB y elige **Probar UMBRA OS**.
4. Revisa que te funcionen el Wi-Fi, el sonido y la pantalla.
5. Si te gusta, abre **Instalar UMBRA OS** en el escritorio.

Haz una copia de tus archivos antes de instalar. Si usas todo el disco, se borra lo que tenga.

## Verificar la descarga

```
392233bf745db8fe343e3db16cb6eb96c14dd708409064bc13db4cef469f2139  umbra-os-1.1-final-amd64.iso
```

Linux:

```
sha256sum umbra-os-1.1-final-amd64.iso
```

Windows (PowerShell):

```
Get-FileHash umbra-os-1.1-final-amd64.iso -Algorithm SHA256
```

## Problemas conocidos

- A veces la isla deja de mostrar la canción. Se arregla apagando y prendiendo la pastilla desde el centro de control.
- Con dos pantallas en Duplicar, usa la misma resolución en las dos. Si no, los clics pueden caer en otro lado.
- Si el teclado deja de escribir o activa atajos solo, presiona y suelta Shift, Ctrl, Alt y la tecla Windows.
- Si sale un error de Secure Boot, desactívalo en la BIOS.
- Instalarla junto a Windows todavía está poco probado.

## Reportar un error

Abre un [issue](../../issues/new/choose) o avisa en el [Discord](https://discord.gg/J5YGX3QNE). Ayuda mucho saber qué PC tienes, qué estabas haciendo y qué pasó. No pongas contraseñas ni datos personales, los issues son públicos.

## Código

El código de las apps de UMBRA todavía no está en este repositorio. Primero hay que ordenarlo, revisarlo y elegir la licencia.

UMBRA usa paquetes de Debian, cada uno con su propia licencia. Su código fuente se puede consultar en https://sources.debian.org

## Créditos

Creado por ZIXLAP. Publicidad e ideas: Itam. Se usó IA como ayuda para programar; las decisiones y las pruebas en máquinas virtuales y en PC real se hicieron a mano.

Basado en Debian. UMBRA OS no está afiliado al Proyecto Debian.

[Web](https://umbraos.netlify.app) · [TikTok](https://www.tiktok.com/@umbraos) · [Discord](https://discord.gg/J5YGX3QNE)
