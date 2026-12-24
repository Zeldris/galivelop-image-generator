# Graphical installer (work in progress, 0.16.0)

Rust workspace: `nucleo` (core, no UI) and `app` (Freya). The core runs processes and reads the install status; the
window is still a skeleton with its header. Nothing is installed yet; keep using `install.sh`.

```sh
bash installer/cargo.sh test
bash installer/cargo.sh run -p gvig-instalador
```

`cargo.sh` uses the local toolchain, or the `gvterm-dev` distrobox container when there is no C compiler. The real
window test runs only with `GVIG_VENTANA=1`.

Adapted from the Galivelop Terminal installer (same owner, MIT). Fonts are the ones in `gvig/ui/fonts/`.
