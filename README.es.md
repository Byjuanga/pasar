<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/logo-dark.svg">
  <img src="docs/logo-light.svg" alt="pasar" width="420">
</picture>

**Pasa archivos y texto entre tu Linux y el móvil. Escaneas un QR y listo.**

Sin app en el móvil · Sin cuenta · Sin nube · Un solo archivo de Python, sin dependencias

[English](README.md)

<img src="docs/page-es.png" alt="La página que abre el móvil, en claro y en oscuro: copiar texto, descargar archivos y enviar archivos" width="700">

</div>

## Instalar

Solo necesitas Python 3.8 o posterior.

```sh
curl -fL --create-dirs -o ~/.local/bin/pasar https://raw.githubusercontent.com/Byjuanga/pasar/main/pasar
chmod +x ~/.local/bin/pasar
~/.local/bin/pasar --install
```

La última línea es opcional: añade un icono al menú de aplicaciones y **Pasar al móvil** al clic
derecho de Dolphin, Thunar, Nemo y Nautilus (Archivos de GNOME, dentro de **Scripts**). Se quita con `pasar --uninstall`.

Si la terminal no encuentra `pasar`, añade `~/.local/bin` a tu `PATH`.

## Usar

Haz clic derecho en un archivo y elige **Pasar al móvil**, o usa la terminal:

```sh
pasar foto.jpg apuntes/     # enviar archivos (las carpetas van en zip)
pasar                       # solo recibir del móvil
pasar -t "un texto"         # pasar texto
pasar -c                    # pasar el portapapeles
pasar -1 video.mp4          # cerrar cuando se haya descargado
```

Escanea el código con la cámara del móvil. La página sirve en los dos sentidos:

- **Al móvil:** descarga los archivos y copia el texto que has compartido.
- **Al ordenador:** envía archivos o texto. Los archivos van a tu carpeta de descargas (se cambia
  con `-d`) y nunca sobrescriben otros. El texto se copia al portapapeles.
- **Las notificaciones** te dejan abrir lo que acaba de llegar.

Extras opcionales: `wl-clipboard` o `xclip` para el portapapeles y `notify-send` (libnotify) para las notificaciones.

## ¿El móvil no abre la página?

- Los dos dispositivos tienen que estar en la misma red. Las wifis de invitados suelen aislarlos.
- Puede que un cortafuegos bloquee el puerto 8765. Con ufw, cambiando la red por la tuya:
  ```sh
  sudo ufw allow from 192.168.1.0/24 to any port 8765 proto tcp
  ```
  Con firewalld, hasta el próximo reinicio:
  ```sh
  sudo firewall-cmd --add-rich-rule='rule family="ipv4" source address="192.168.1.0/24" port port="8765" protocol="tcp" accept'
  ```
- Con una VPN, indica la dirección de tu wifi con `--ip`.

## Seguridad

- Cada vez se crea un enlace aleatorio nuevo, que se cierra tras 10 minutos sin uso.
- Cualquiera que tenga el enlace puede usarlo mientras esté abierto.
- La conexión es HTTP, **sin cifrar**. Úsalo en redes de confianza.

## Licencia

[MIT](LICENSE)
