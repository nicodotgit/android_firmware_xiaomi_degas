# Contributing

Thank you for helping maintain the Xiaomi 14T (`degas`) firmware archive.

## Guidelines

- **Keep runtime dependencies at zero:** All scripts under `scripts/` and `fwdump` must use Python 3.10+ standard library modules only.
- **No emojis:** Keep code, log messages, commit messages, manifests, issue forms, and documentation free of emojis.
- **Configuration lives in `config/device.json`:** Do not hardcode device codenames, region tables, mirror URLs, or HyperOS version rules inside individual scripts.
- **Keep README and `index.json` synchronized:** Whenever manifests change, regenerate generated sections with `./fwdump index` before opening a pull request.

## Adding a Missing Firmware Build

1. Obtain the official Xiaomi fastboot `.tgz` filename or CDN URL.
2. Register it and probe its size from Xiaomi CDNs:
   ```bash
   ./fwdump add https://cdnorg.d.miui.com/OS3.0.306.0.WNEEUXM/degas_eea_global_images_OS3.0.306.0.WNEEUXM_20260916.0000.00_16.0_eea_be2619498d.tgz
   ```
3. Validate manifests and update the README index:
   ```bash
   ./fwdump validate
   ./fwdump index
   ```

## Local Verification

Run the full test and validation suite before submitting changes:

```bash
pytest -v
./fwdump validate
./fwdump index --check
```

If you have `ruff` installed locally:

```bash
ruff check .
```
