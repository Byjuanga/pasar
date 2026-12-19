<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/logo-dark.svg">
  <img src="docs/logo-light.svg" alt="pasar" width="420">
</picture>

**Move files and text between your Linux computer and your phone. Scan a QR code, done.**

No app on the phone · No account · No cloud · One Python file, no dependencies

[Español](README.es.md)

<img src="docs/page-en.png" alt="The page the phone opens, in light and dark mode: copy text, download files and send files back" width="700">

</div>

## Install

You need Python 3.8 or newer. Nothing else.

```sh
curl -fL --create-dirs -o ~/.local/bin/pasar https://raw.githubusercontent.com/Byjuanga/pasar/main/pasar
chmod +x ~/.local/bin/pasar
~/.local/bin/pasar --install
```

The last line is optional: it adds an app menu icon and a **Send to phone** right-click entry in
Dolphin, Thunar, Nemo and Nautilus (GNOME Files, inside the **Scripts** submenu). Undo it with `pasar --uninstall`.

If your shell cannot find `pasar`, add `~/.local/bin` to your `PATH`.

## Use

Right-click a file and choose **Send to phone**, or use the terminal:

```sh
pasar photo.jpg notes/      # send files (folders are zipped)
pasar                       # just receive from the phone
pasar -t "some text"        # share text
pasar -c                    # share the clipboard
pasar -1 video.mp4          # close once it has been downloaded
```

Scan the code with the phone's camera. The page always works both ways:

- **To the phone:** download the files and copy the text you shared.
- **To the computer:** send files or text back. Files go to your downloads folder (change it with
  `-d`) and never overwrite existing ones. Text is copied to the clipboard.
- **Notifications** let you open what has just arrived.

Optional extras: `wl-clipboard` or `xclip` for the clipboard, `notify-send` (libnotify) for notifications.

## The phone cannot open the page?

- Both devices must be on the same network. Guest Wi-Fi often isolates devices.
- A firewall may be blocking port 8765. With ufw, adjusting the network to yours:
  ```sh
  sudo ufw allow from 192.168.1.0/24 to any port 8765 proto tcp
  ```
  With firewalld, until the next restart:
  ```sh
  sudo firewall-cmd --add-rich-rule='rule family="ipv4" source address="192.168.1.0/24" port port="8765" protocol="tcp" accept'
  ```
- On a VPN, pass your Wi-Fi address with `--ip`.

## Security

- Every run uses a new random link, and closes after 10 idle minutes.
- Anyone who has the link can use it while it is open.
- Traffic is plain HTTP, **not encrypted**. Use it on networks you trust.

## Contributing

Issues and pull requests are welcome. Run the tests with `python3 tests/test_pasar.py`
(the QR test needs `zbarimg`).

## License

[MIT](LICENSE)
