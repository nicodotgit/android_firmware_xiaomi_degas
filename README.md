# Xiaomi 14T (degas) Stock Fastboot Firmware Archive

[![Firmware Dumper](https://github.com/nicodotgit/android_firmware_xiaomi_degas/actions/workflows/dump.yml/badge.svg)](https://github.com/nicodotgit/android_firmware_xiaomi_degas/actions/workflows/dump.yml)
[![CI](https://github.com/nicodotgit/android_firmware_xiaomi_degas/actions/workflows/ci.yml/badge.svg)](https://github.com/nicodotgit/android_firmware_xiaomi_degas/actions/workflows/ci.yml)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

Automated stock fastboot firmware tracker, verifier, and partition archive for the **Xiaomi 14T** (codename `degas`, MediaTek Dimensity 8300 Ultra / `MT6897`).

Every release is mirrored as individual partition images and flashing scripts (with files over 2 GiB such as `super.img` split into `.partNN` segments), paired with `layout.json` and `SHA256SUMS` so you can either download single images (`boot.img`, `init_boot.img`, `modem.img`) directly from the tables below or reconstruct a complete fastboot flashing directory with one command.

---

## Latest Firmware by Region

<!-- BEGIN GENERATED: latest -->
| Region | Latest Version | HyperOS | Android | Build Date | Size | Direct Access |
|---|---|---:|---:|:---:|---:|---|
| Global | `OS3.0.305.0.WNEMIXM` | 3.1 | 16.0 | 2026-09-16 | 8.35 GiB | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.305.0.WNEMIXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEMIXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEMIXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEMIXM/SHA256SUMS) |
| Europe (EEA) | `OS3.0.306.0.WNEEUXM` | 3.1 | 16.0 | 2026-09-16 | 7.80 GiB | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.306.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.306.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.306.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.306.0.WNEEUXM/SHA256SUMS) |
| Global DC | `OS3.0.304.0.WNEMIDC` | 3.1 | 16.0 | 2026-10-20 | 6.81 GiB | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNEMIDC) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEMIDC/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEMIDC/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEMIDC/SHA256SUMS) |
| Indonesia | `OS3.0.305.0.WNEIDXM` | 3.1 | 16.0 | 2026-09-28 | 7.69 GiB | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.305.0.WNEIDXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEIDXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEIDXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEIDXM/SHA256SUMS) |
| Russia | `OS3.0.304.0.WNERUXM` | 3.1 | 16.0 | 2026-10-20 | 8.26 GiB | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNERUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNERUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNERUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNERUXM/SHA256SUMS) |
| Taiwan | `OS3.0.304.0.WNETWXM` | 3.1 | 16.0 | 2026-10-20 | 7.15 GiB | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNETWXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETWXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETWXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETWXM/SHA256SUMS) |
| Turkey | `OS3.0.304.0.WNETRXM` | 3.1 | 16.0 | 2026-10-20 | 7.65 GiB | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNETRXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETRXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETRXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETRXM/SHA256SUMS) |
<!-- END GENERATED: latest -->

---

## Regional Firmware Archive (Latest to Oldest)

Each regional section below lists every tracked official fastboot build ordered strictly from the newest release at the top to the oldest at the bottom, with direct links to releases and key partition images.

<!-- BEGIN GENERATED: archive -->
<details>
<summary><strong>Global</strong> (MIXM) - 6/19 dumped, latest: <code>OS3.0.305.0.WNEMIXM</code> (2026-09-16)</summary>

| Version | HyperOS | Android | Build Date | Size | MD5 | Downloads |
|---|---:|---:|:---:|---:|---|---|
| `OS3.0.305.0.WNEMIXM` | 3.1 | 16.0 | 2026-09-16 | 8.35 GiB | `dfdcd114cb6c198666f301207d01a474` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.305.0.WNEMIXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEMIXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEMIXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEMIXM/SHA256SUMS) |
| `OS3.0.303.0.WNEMIXM` | 3.1 | 16.0 | 2026-08-06 | 8.35 GiB | `f26ce211e9975f91f9d2843f895514c2` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.303.0.WNEMIXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNEMIXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNEMIXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNEMIXM/SHA256SUMS) |
| `OS3.0.302.0.WNEMIXM` | 3.1 | 16.0 | 2026-06-08 | 8.37 GiB | `2c86759df3b23755ecf2f61db5e2be2f` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.302.0.WNEMIXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNEMIXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNEMIXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNEMIXM/SHA256SUMS) |
| `OS3.0.301.0.WNEMIXM` | 3.1 | 16.0 | 2026-04-22 | 8.34 GiB | `4b6e5bb286d63805227d125f6b0ff4af` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.301.0.WNEMIXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNEMIXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNEMIXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNEMIXM/SHA256SUMS) |
| `OS3.0.4.0.WNEMIXM` | 3.0 | 16.0 | 2026-03-11 | 8.28 GiB | `c590f859b64db52d182a20985ef0022c` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.4.0.WNEMIXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNEMIXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNEMIXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNEMIXM/SHA256SUMS) |
| `OS3.0.3.0.WNEMIXM` | 3.0 | 16.0 | 2026-01-07 | 8.31 GiB | `fe0a65fc978d93bd735d35fcff13be17` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.3.0.WNEMIXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.3.0.WNEMIXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.3.0.WNEMIXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.3.0.WNEMIXM/SHA256SUMS) |
| `OS2.0.208.0.VNEMIXM` | 2.2 | 15.0 | 2025-12-17 | 7.93 GiB | `bf44d9d759da69713245e41383177ed0` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.208.0.VNEMIXM/degas_global_images_OS2.0.208.0.VNEMIXM_20251217.0000.00_15.0_global_bf44d9d759.tgz) |
| `OS2.0.206.0.VNEMIXM` | 2.2 | 15.0 | 2025-11-13 | 7.93 GiB | `8b00d3e07447a3f8f786eece9492775c` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.206.0.VNEMIXM/degas_global_images_OS2.0.206.0.VNEMIXM_20251113.0000.00_15.0_global_8b00d3e074.tgz) |
| `OS2.0.205.0.VNEMIXM` | 2.2 | 15.0 | 2025-10-15 | 7.93 GiB | `9329a66607fd1060e60be2187ce3af95` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.205.0.VNEMIXM/degas_global_images_OS2.0.205.0.VNEMIXM_20251015.0000.00_15.0_global_9329a66607.tgz) |
| `OS2.0.204.0.VNEMIXM` | 2.2 | 15.0 | 2025-09-18 | 7.93 GiB | `69499db77e448e691787f0b6a0375a7f` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.204.0.VNEMIXM/degas_global_images_OS2.0.204.0.VNEMIXM_20250918.0000.00_15.0_global_69499db77e.tgz) |
| `OS2.0.203.0.VNEMIXM` | 2.2 | 15.0 | 2025-08-13 | 8.03 GiB | `42421d4a106126e1703857e4895349d0` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.203.0.VNEMIXM/degas_global_images_OS2.0.203.0.VNEMIXM_20250813.0000.00_15.0_global_42421d4a10.tgz) |
| `OS2.0.202.0.VNEMIXM` | 2.2 | 15.0 | 2025-06-26 | 8.02 GiB | `bea07c0802259f74f61f42531e5b7e23` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.202.0.VNEMIXM/degas_global_images_OS2.0.202.0.VNEMIXM_20250626.0000.00_15.0_global_bea07c0802.tgz) |
| `OS2.0.103.0.VNEMIXM` | 2.1 | 15.0 | 2025-04-28 | 8.13 GiB | `513fde570df2d4d60cdc01cb8cd961e0` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.103.0.VNEMIXM/degas_global_images_OS2.0.103.0.VNEMIXM_20250428.0000.00_15.0_global_513fde570d.tgz) |
| `OS2.0.102.0.VNEMIXM` | 2.1 | 15.0 | 2025-03-26 | 8.11 GiB | `9f81a16493bed68805c21f021043e9b4` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.102.0.VNEMIXM/degas_global_images_OS2.0.102.0.VNEMIXM_20250326.0000.00_15.0_global_9f81a16493.tgz) |
| `OS2.0.3.0.VNEMIXM` | 2.0 | 15.0 | 2025-01-23 | 8.08 GiB | `36823a8468f9a809d0724dd34ea8f497` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.3.0.VNEMIXM/degas_global_images_OS2.0.3.0.VNEMIXM_20250123.0000.00_15.0_global_36823a8468.tgz) |
| `OS2.0.2.0.VNEMIXM` | 2.0 | 15.0 | 2024-12-19 | 7.62 GiB | `294e8195c3611d378e94251b3ab3dfbb` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.2.0.VNEMIXM/degas_global_images_OS2.0.2.0.VNEMIXM_20241219.0000.00_15.0_global_294e8195c3.tgz) |
| `OS1.0.8.0.UNEMIXM` | 1.0 | 14.0 | 2024-11-15 | 7.36 GiB | `11b273fa9bf56646e9236369251dc102` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.8.0.UNEMIXM/degas_global_images_OS1.0.8.0.UNEMIXM_20241115.0000.00_14.0_global_11b273fa9b.tgz) |
| `OS1.0.7.0.UNEMIXM` | 1.0 | 14.0 | 2024-10-18 | 7.62 GiB | `0337322c8f63bd85a15531061c41547a` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.7.0.UNEMIXM/degas_global_images_OS1.0.7.0.UNEMIXM_20241018.0000.00_14.0_global_0337322c8f.tgz) |
| `OS1.0.6.0.UNEMIXM` | 1.0 | 14.0 | 2024-09-12 | 7.62 GiB | `6bd26d7ea8bd9cd1ac9081d9bad5ebc5` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.6.0.UNEMIXM/degas_global_images_OS1.0.6.0.UNEMIXM_20240912.0000.00_14.0_global_6bd26d7ea8.tgz) |

</details>

<details>
<summary><strong>Europe (EEA)</strong> (EUXM) - 9/21 dumped, latest: <code>OS3.0.306.0.WNEEUXM</code> (2026-09-16)</summary>

| Version | HyperOS | Android | Build Date | Size | MD5 | Downloads |
|---|---:|---:|:---:|---:|---|---|
| `OS3.0.306.0.WNEEUXM` | 3.1 | 16.0 | 2026-09-16 | 7.80 GiB | `be2619498d5ab3e8420aeb9d8d2f55ee` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.306.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.306.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.306.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.306.0.WNEEUXM/SHA256SUMS) |
| `OS3.0.305.0.WNEEUXM` | 3.1 | 16.0 | 2026-07-28 | 7.80 GiB | `1914a77a6d58060a2931662c2bae486a` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.305.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEEUXM/SHA256SUMS) |
| `OS3.0.304.0.WNEEUXM` | 3.1 | 16.0 | 2026-07-10 | 7.80 GiB | `d47994093d99c4eac16d84475a513354` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEEUXM/SHA256SUMS) |
| `OS3.0.303.0.WNEEUXM` | 3.1 | 16.0 | 2026-05-20 | 7.77 GiB | `99e5b08e917e40daf63e5e6e81641984` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.303.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNEEUXM/SHA256SUMS) |
| `OS3.0.302.0.WNEEUXM` | 3.1 | 16.0 | 2026-04-16 | 7.77 GiB | `bfbaffc36ab1fc813a4a88f6b8629018` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.302.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNEEUXM/SHA256SUMS) |
| `OS3.0.9.0.WNEEUXM` | 3.0 | 16.0 | 2026-02-04 | 7.74 GiB | `3a20a1a6853040a82311c7a6477c590f` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.9.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.9.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.9.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.9.0.WNEEUXM/SHA256SUMS) |
| `OS3.0.8.0.WNEEUXM` | 3.0 | 16.0 | 2026-01-27 | 7.74 GiB | `be487b9a399b7c26039f34eb8d7a4ba3` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.8.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.8.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.8.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.8.0.WNEEUXM/SHA256SUMS) |
| `OS3.0.6.0.WNEEUXM` | 3.0 | 16.0 | 2026-01-04 | 7.74 GiB | `ffda60ba70bcd75a786a996f79c870ec` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.6.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.6.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.6.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.6.0.WNEEUXM/SHA256SUMS) |
| `OS3.0.4.0.WNEEUXM` | 3.0 | 16.0 | 2025-11-26 | 7.67 GiB | `ea39769fd6d498a041c316fec49db5df` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.4.0.WNEEUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNEEUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNEEUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNEEUXM/SHA256SUMS) |
| `OS2.0.207.0.VNEEUXM` | 2.2 | 15.0 | 2025-10-10 | 7.38 GiB | `45d24a9714abed9eec0589ba6c008e27` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.207.0.VNEEUXM/degas_eea_global_images_OS2.0.207.0.VNEEUXM_20251010.0000.00_15.0_eea_45d24a9714.tgz) |
| `OS2.0.206.0.VNEEUXM` | 2.2 | 15.0 | 2025-09-03 | 7.38 GiB | `bedd50c74ee0b59e9942710413507e5f` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.206.0.VNEEUXM/degas_eea_global_images_OS2.0.206.0.VNEEUXM_20250903.0000.00_15.0_eea_bedd50c74e.tgz) |
| `OS2.0.205.0.VNEEUXM` | 2.2 | 15.0 | 2025-08-13 | 7.48 GiB | `f3e2ef6e530550566afbc2b2ef96002a` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.205.0.VNEEUXM/degas_eea_global_images_OS2.0.205.0.VNEEUXM_20250813.0000.00_15.0_eea_f3e2ef6e53.tgz) |
| `OS2.0.204.0.VNEEUXM` | 2.2 | 15.0 | 2025-07-15 | 7.47 GiB | `33673809daf691eebed0cb63bbb516ab` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.204.0.VNEEUXM/degas_eea_global_images_OS2.0.204.0.VNEEUXM_20250715.0000.00_15.0_eea_33673809da.tgz) |
| `OS2.0.203.0.VNEEUXM` | 2.2 | 15.0 | 2025-06-17 | 7.59 GiB | `9c9bb0aa8b1676ad809e03d4bfb1c512` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.203.0.VNEEUXM/degas_eea_global_images_OS2.0.203.0.VNEEUXM_20250617.0000.00_15.0_eea_9c9bb0aa8b.tgz) |
| `OS2.0.105.0.VNEEUXM` | 2.1 | 15.0 | 2025-04-18 | 7.53 GiB | `c346f8cc8767e5506a5295c1ea590e4e` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.105.0.VNEEUXM/degas_eea_global_images_OS2.0.105.0.VNEEUXM_20250418.0000.00_15.0_eea_c346f8cc87.tgz) |
| `OS2.0.103.0.VNEEUXM` | 2.1 | 15.0 | 2025-03-13 | 7.52 GiB | `3f5bf4f474be8bb57ef1faae8af560e3` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.103.0.VNEEUXM/degas_eea_global_images_OS2.0.103.0.VNEEUXM_20250313.0000.00_15.0_eea_3f5bf4f474.tgz) |
| `OS2.0.5.0.VNEEUXM` | 2.0 | 15.0 | 2025-01-20 | 7.58 GiB | `320d1f79a8045e365b1053dd7f346fac` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.5.0.VNEEUXM/degas_eea_global_images_OS2.0.5.0.VNEEUXM_20250120.0000.00_15.0_eea_320d1f79a8.tgz) |
| `OS2.0.2.0.VNEEUXM` | 2.0 | 15.0 | 2024-11-27 | 7.30 GiB | `efc0929e69e69425d4e76fe106aa6a63` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.2.0.VNEEUXM/degas_eea_global_images_OS2.0.2.0.VNEEUXM_20241127.0000.00_15.0_eea_efc0929e69.tgz) |
| `OS1.0.12.0.UNEEUXM` | 1.0 | 14.0 | 2024-11-15 | 6.95 GiB | `1ac4b87319...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.12.0.UNEEUXM/degas_eea_global_images_OS1.0.12.0.UNEEUXM_20241115.0000.00_14.0_eea_1ac4b87319.tgz) |
| `OS1.0.11.0.UNEEUXM` | 1.0 | 14.0 | 2024-10-18 | 7.21 GiB | `00f04d6ea048d1886601a900e0a5628b` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.11.0.UNEEUXM/degas_eea_global_images_OS1.0.11.0.UNEEUXM_20241018.0000.00_14.0_eea_00f04d6ea0.tgz) |
| `OS1.0.10.0.UNEEUXM` | 1.0 | 14.0 | 2024-09-10 | 7.11 GiB | `a19881c518775b1e5a92fca0008ce909` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.10.0.UNEEUXM/degas_eea_global_images_OS1.0.10.0.UNEEUXM_20240910.0000.00_14.0_eea_a19881c518.tgz) |

</details>

<details>
<summary><strong>Global DC</strong> (MIDC) - 3/6 dumped, latest: <code>OS3.0.304.0.WNEMIDC</code> (2026-10-20)</summary>

| Version | HyperOS | Android | Build Date | Size | MD5 | Downloads |
|---|---:|---:|:---:|---:|---|---|
| `OS3.0.304.0.WNEMIDC` | 3.1 | 16.0 | 2026-10-20 | 6.81 GiB | `339bf3af5f55440cfa9d9e08260395e9` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNEMIDC) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEMIDC/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEMIDC/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEMIDC/SHA256SUMS) |
| `OS3.0.6.0.WNEMIDC` | 3.0 | 16.0 | 2026-03-21 | 6.74 GiB | `6141a76109d491c4aa3e38f75223f04b` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.6.0.WNEMIDC) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.6.0.WNEMIDC/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.6.0.WNEMIDC/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.6.0.WNEMIDC/SHA256SUMS) |
| `OS3.0.3.0.WNEMIDC` | 3.0 | 16.0 | 2026-01-07 | 6.74 GiB | `21e245542e4ad6dc562eb2d05eeace2a` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.3.0.WNEMIDC) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.3.0.WNEMIDC/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.3.0.WNEMIDC/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.3.0.WNEMIDC/SHA256SUMS) |
| `OS2.0.8.0.VNEMIDC` | 2.0 | 15.0 | 2025-04-28 | 6.35 GiB | `ff7a928061c359e90bcd542378d794c3` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.8.0.VNEMIDC/degas_dc_global_images_OS2.0.8.0.VNEMIDC_20250428.0000.00_15.0_global_dc_ff7a928061.tgz) |
| `OS2.0.5.0.VNEMIDC` | 2.0 | 15.0 | 2025-01-09 | 6.35 GiB | `25289577d701899cad526196b549415a` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.5.0.VNEMIDC/degas_dc_global_images_OS2.0.5.0.VNEMIDC_20250109.0000.00_15.0_global_dc_25289577d7.tgz) |
| `OS1.0.6.0.UNEMIDC` | 1.0 | 14.0 | 2024-11-15 | 6.06 GiB | `77cb79d38d62ca124b5252fcac727b90` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.6.0.UNEMIDC/degas_dc_global_images_OS1.0.6.0.UNEMIDC_20241115.0000.00_14.0_global_dc_77cb79d38d.tgz) |

</details>

<details>
<summary><strong>Indonesia</strong> (IDXM) - 5/18 dumped, latest: <code>OS3.0.305.0.WNEIDXM</code> (2026-09-28)</summary>

| Version | HyperOS | Android | Build Date | Size | MD5 | Downloads |
|---|---:|---:|:---:|---:|---|---|
| `OS3.0.305.0.WNEIDXM` | 3.1 | 16.0 | 2026-09-28 | 7.69 GiB | `d11ac9d4cc6ed9c2e074221d4d68f9b1` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.305.0.WNEIDXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEIDXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEIDXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.305.0.WNEIDXM/SHA256SUMS) |
| `OS3.0.304.0.WNEIDXM` | 3.1 | 16.0 | 2026-07-10 | 7.69 GiB | `08ef6decc6d7e0ecba2ab30a14749280` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNEIDXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEIDXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEIDXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNEIDXM/SHA256SUMS) |
| `OS3.0.303.0.WNEIDXM` | 3.1 | 16.0 | 2026-05-20 | 7.67 GiB | `53621cf098fe59fbd8186c97c1c8822a` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.303.0.WNEIDXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNEIDXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNEIDXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNEIDXM/SHA256SUMS) |
| `OS3.0.301.0.WNEIDXM` | 3.1 | 16.0 | 2026-04-22 | 7.67 GiB | `58518e613e44b2618a29fbf1056ffe53` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.301.0.WNEIDXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNEIDXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNEIDXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNEIDXM/SHA256SUMS) |
| `OS3.0.2.0.WNEIDXM` | 3.0 | 16.0 | 2026-02-01 | 7.63 GiB | `a66493edf0627ec70da03ec7119067c2` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.2.0.WNEIDXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.2.0.WNEIDXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.2.0.WNEIDXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.2.0.WNEIDXM/SHA256SUMS) |
| `OS2.0.206.0.VNEIDXM` | 2.2 | 15.0 | 2025-12-18 | 7.27 GiB | `4443fa20a4...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.206.0.VNEIDXM/degas_id_global_images_OS2.0.206.0.VNEIDXM_20251218.0000.00_15.0_id_4443fa20a4.tgz) |
| `OS2.0.205.0.VNEIDXM` | 2.2 | 15.0 | 2025-11-17 | 7.27 GiB | `de67914ae4...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.205.0.VNEIDXM/degas_id_global_images_OS2.0.205.0.VNEIDXM_20251117.0000.00_15.0_id_de67914ae4.tgz) |
| `OS2.0.204.0.VNEIDXM` | 2.2 | 15.0 | 2025-10-15 | 7.27 GiB | `8036e1ec366f05f38e7f4919d4c108a7` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.204.0.VNEIDXM/degas_id_global_images_OS2.0.204.0.VNEIDXM_20251015.0000.00_15.0_id_8036e1ec36.tgz) |
| `OS2.0.203.0.VNEIDXM` | 2.2 | 15.0 | 2025-09-18 | 7.27 GiB | `b95d26f8c5cb360f2985e2f0169794a5` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.203.0.VNEIDXM/degas_id_global_images_OS2.0.203.0.VNEIDXM_20250918.0000.00_15.0_id_b95d26f8c5.tgz) |
| `OS2.0.202.0.VNEIDXM` | 2.2 | 15.0 | 2025-08-14 | 7.27 GiB | `ecb0461b8c75178748fe1c54b469ac28` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.202.0.VNEIDXM/degas_id_global_images_OS2.0.202.0.VNEIDXM_20250814.0000.00_15.0_id_ecb0461b8c.tgz) |
| `OS2.0.201.0.VNEIDXM` | 2.2 | 15.0 | 2025-06-19 | 7.26 GiB | `1b1ed7e873198f19c4b718263d375214` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.201.0.VNEIDXM/degas_id_global_images_OS2.0.201.0.VNEIDXM_20250619.0000.00_15.0_id_1b1ed7e873.tgz) |
| `OS2.0.102.0.VNEIDXM` | 2.1 | 15.0 | 2025-05-06 | 7.24 GiB | `6ef6c4c8490648a8ce95f3bd7211efc6` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.102.0.VNEIDXM/degas_id_global_images_OS2.0.102.0.VNEIDXM_20250506.0000.00_15.0_id_6ef6c4c849.tgz) |
| `OS2.0.101.0.VNEIDXM` | 2.1 | 15.0 | 2025-03-26 | 7.22 GiB | `b1ed3c96a938540819fe9105d1a8d36d` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.101.0.VNEIDXM/degas_id_global_images_OS2.0.101.0.VNEIDXM_20250326.0000.00_15.0_id_b1ed3c96a9.tgz) |
| `OS2.0.6.0.VNEIDXM` | 2.0 | 15.0 | 2025-02-10 | 7.24 GiB | `fd545428495b6a9f26fdcf502c63a9c0` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.6.0.VNEIDXM/degas_id_global_images_OS2.0.6.0.VNEIDXM_20250210.0000.00_15.0_id_fd54542849.tgz) |
| `OS1.0.7.0.UNEIDXM` | 1.0 | 14.0 | 2024-11-25 | 6.68 GiB | `962af24a5b8966f445e34b7916bf0eee` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.7.0.UNEIDXM/degas_id_global_images_OS1.0.7.0.UNEIDXM_20241125.0000.00_14.0_id_962af24a5b.tgz) |
| `OS1.0.5.0.UNEIDXM` | 1.0 | 14.0 | 2024-10-25 | 6.82 GiB | `1b7368ac46...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.5.0.UNEIDXM/degas_id_global_images_OS1.0.5.0.UNEIDXM_20241025.0000.00_14.0_id_1b7368ac46.tgz) |
| `OS1.0.4.0.UNEIDXM` | 1.0 | 14.0 | 2024-09-20 | 6.80 GiB | `7b5c5d143c3efa9bdda27207d1b06a9b` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.4.0.UNEIDXM/degas_id_global_images_OS1.0.4.0.UNEIDXM_20240920.0000.00_14.0_id_7b5c5d143c.tgz) |
| `OS1.0.3.0.UNEIDXM` | 1.0 | 14.0 | 2024-08-01 | 6.57 GiB | `95466f1030...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.3.0.UNEIDXM/degas_id_global_images_OS1.0.3.0.UNEIDXM_20240801.0000.00_14.0_id_95466f1030.tgz) |

</details>

<details>
<summary><strong>Russia</strong> (RUXM) - 5/18 dumped, latest: <code>OS3.0.304.0.WNERUXM</code> (2026-10-20)</summary>

| Version | HyperOS | Android | Build Date | Size | MD5 | Downloads |
|---|---:|---:|:---:|---:|---|---|
| `OS3.0.304.0.WNERUXM` | 3.1 | 16.0 | 2026-10-20 | 8.26 GiB | `d088d5ae5f0a15346763725f0cb358c7` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNERUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNERUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNERUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNERUXM/SHA256SUMS) |
| `OS3.0.303.0.WNERUXM` | 3.1 | 16.0 | 2026-08-11 | 8.25 GiB | `ccf2257d386c380b6fddcf31c864465c` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.303.0.WNERUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNERUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNERUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNERUXM/SHA256SUMS) |
| `OS3.0.302.0.WNERUXM` | 3.1 | 16.0 | 2026-06-12 | 8.25 GiB | `790a03170932dc7cabed037f1baf6911` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.302.0.WNERUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNERUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNERUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNERUXM/SHA256SUMS) |
| `OS3.0.301.0.WNERUXM` | 3.1 | 16.0 | 2026-05-06 | 8.22 GiB | `ee4b39e3b953314f649843c1f59b1e39` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.301.0.WNERUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNERUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNERUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNERUXM/SHA256SUMS) |
| `OS3.0.2.0.WNERUXM` | 3.0 | 16.0 | 2026-02-01 | 8.19 GiB | `64b87fa731bbbeb03db9d9c11f2f55bc` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.2.0.WNERUXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.2.0.WNERUXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.2.0.WNERUXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.2.0.WNERUXM/SHA256SUMS) |
| `OS2.0.207.0.VNERUXM` | 2.2 | 15.0 | 2025-12-18 | 7.85 GiB | `dbd07e29effaaf38ccbc960c7d676b92` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.207.0.VNERUXM/degas_ru_global_images_OS2.0.207.0.VNERUXM_20251218.0000.00_15.0_ru_dbd07e29ef.tgz) |
| `OS2.0.206.0.VNERUXM` | 2.2 | 15.0 | 2025-11-17 | 7.85 GiB | `5f794ad5de002726b240f85bd99f6d8d` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.206.0.VNERUXM/degas_ru_global_images_OS2.0.206.0.VNERUXM_20251117.0000.00_15.0_ru_5f794ad5de.tgz) |
| `OS2.0.205.0.VNERUXM` | 2.2 | 15.0 | 2025-10-15 | 7.85 GiB | `2b5839ee421eab5df5b6148c073fbeb7` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.205.0.VNERUXM/degas_ru_global_images_OS2.0.205.0.VNERUXM_20251015.0000.00_15.0_ru_2b5839ee42.tgz) |
| `OS2.0.204.0.VNERUXM` | 2.2 | 15.0 | 2025-09-18 | 7.85 GiB | `681db208a78cb4524b9c40294784641b` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.204.0.VNERUXM/degas_ru_global_images_OS2.0.204.0.VNERUXM_20250918.0000.00_15.0_ru_681db208a7.tgz) |
| `OS2.0.203.0.VNERUXM` | 2.2 | 15.0 | 2025-08-14 | 7.85 GiB | `ffb0730f38e55591392156668b190e57` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.203.0.VNERUXM/degas_ru_global_images_OS2.0.203.0.VNERUXM_20250814.0000.00_15.0_ru_ffb0730f38.tgz) |
| `OS2.0.202.0.VNERUXM` | 2.2 | 15.0 | 2025-06-26 | 7.85 GiB | `ceb92eb6d9bcf2a57e861b667fcc42a6` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.202.0.VNERUXM/degas_ru_global_images_OS2.0.202.0.VNERUXM_20250626.0000.00_15.0_ru_ceb92eb6d9.tgz) |
| `OS2.0.102.0.VNERUXM` | 2.1 | 15.0 | 2025-05-06 | 7.89 GiB | `7917ed60d011999b8a339d09279b299a` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.102.0.VNERUXM/degas_ru_global_images_OS2.0.102.0.VNERUXM_20250506.0000.00_15.0_ru_7917ed60d0.tgz) |
| `OS2.0.101.0.VNERUXM` | 2.1 | 15.0 | 2025-03-26 | 7.88 GiB | `fc19b64b6a6856e5e99b8c8185b5f4b7` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.101.0.VNERUXM/degas_ru_global_images_OS2.0.101.0.VNERUXM_20250326.0000.00_15.0_ru_fc19b64b6a.tgz) |
| `OS2.0.4.0.VNERUXM` | 2.0 | 15.0 | 2025-02-10 | 7.87 GiB | `29e27387134cfca99c8687f73309f30b` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.4.0.VNERUXM/degas_ru_global_images_OS2.0.4.0.VNERUXM_20250210.0000.00_15.0_ru_29e2738713.tgz) |
| `OS2.0.2.0.VNERUXM` | 2.0 | 15.0 | 2025-01-13 | 7.87 GiB | `85bba2fda195371bd084d148e922ef15` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.2.0.VNERUXM/degas_ru_global_images_OS2.0.2.0.VNERUXM_20250113.0000.00_15.0_ru_85bba2fda1.tgz) |
| `OS1.0.6.0.UNERUXM` | 1.0 | 14.0 | 2024-11-25 | 7.01 GiB | `90086d6b72cabe77ad6e21e72f6005ee` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.6.0.UNERUXM/degas_ru_global_images_OS1.0.6.0.UNERUXM_20241125.0000.00_14.0_ru_90086d6b72.tgz) |
| `OS1.0.3.0.UNERUXM` | 1.0 | 14.0 | 2024-09-20 | 7.13 GiB | `1a14474f2597f6856c97e4c77ead8ae1` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.3.0.UNERUXM/degas_ru_global_images_OS1.0.3.0.UNERUXM_20240920.0000.00_14.0_ru_1a14474f25.tgz) |
| `OS1.0.2.0.UNERUXM` | 1.0 | 14.0 | 2024-08-14 | 7.09 GiB | `657fd939e9d1871353320c74c1e8c099` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.2.0.UNERUXM/degas_ru_global_images_OS1.0.2.0.UNERUXM_20240814.0000.00_14.0_ru_657fd939e9.tgz) |

</details>

<details>
<summary><strong>Taiwan</strong> (TWXM) - 5/20 dumped, latest: <code>OS3.0.304.0.WNETWXM</code> (2026-10-20)</summary>

| Version | HyperOS | Android | Build Date | Size | MD5 | Downloads |
|---|---:|---:|:---:|---:|---|---|
| `OS3.0.304.0.WNETWXM` | 3.1 | 16.0 | 2026-10-20 | 7.15 GiB | `107c1654e929371079d271738ec3a1b9` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNETWXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETWXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETWXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETWXM/SHA256SUMS) |
| `OS3.0.303.0.WNETWXM` | 3.1 | 16.0 | 2026-08-11 | 7.14 GiB | `18398d0930a879d25014b7114021ab08` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.303.0.WNETWXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNETWXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNETWXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNETWXM/SHA256SUMS) |
| `OS3.0.302.0.WNETWXM` | 3.1 | 16.0 | 2026-06-11 | 7.14 GiB | `c1263ac0f631067d4954638befd29b83` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.302.0.WNETWXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNETWXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNETWXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNETWXM/SHA256SUMS) |
| `OS3.0.301.0.WNETWXM` | 3.1 | 16.0 | 2026-05-06 | 7.10 GiB | `892b2685db2a16bbbe82dad80cf145e1` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.301.0.WNETWXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNETWXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNETWXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNETWXM/SHA256SUMS) |
| `OS3.0.4.0.WNETWXM` | 3.0 | 16.0 | 2026-03-21 | 7.06 GiB | `1e81f583edf962bbf1817ddaa9a506ae` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.4.0.WNETWXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNETWXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNETWXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNETWXM/SHA256SUMS) |
| `OS3.0.1.0.WNETWXM` | 3.0 | 16.0 | 2026-01-07 | 7.07 GiB | `a6bd46f9d253b66db2d7f7b176355573` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS3.0.1.0.WNETWXM/degas_tw_global_images_OS3.0.1.0.WNETWXM_20260107.0000.00_16.0_tw_a6bd46f9d2.tgz) |
| `OS2.0.207.0.VNETWXM` | 2.2 | 15.0 | 2025-12-18 | 6.72 GiB | `83f43836be4a0eeeb4fbd6f8e377840e` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.207.0.VNETWXM/degas_tw_global_images_OS2.0.207.0.VNETWXM_20251218.0000.00_15.0_tw_83f43836be.tgz) |
| `OS2.0.206.0.VNETWXM` | 2.2 | 15.0 | 2025-11-17 | 6.72 GiB | `8f7203a60749ac18d3be359db51393bf` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.206.0.VNETWXM/degas_tw_global_images_OS2.0.206.0.VNETWXM_20251117.0000.00_15.0_tw_8f7203a607.tgz) |
| `OS2.0.205.0.VNETWXM` | 2.2 | 15.0 | 2025-10-15 | 6.72 GiB | `60fcc32e5ee2b1f16c83afcc37547f69` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.205.0.VNETWXM/degas_tw_global_images_OS2.0.205.0.VNETWXM_20251015.0000.00_15.0_tw_60fcc32e5e.tgz) |
| `OS2.0.204.0.VNETWXM` | 2.2 | 15.0 | 2025-09-18 | 6.72 GiB | `2faa5f4111ad35f4b44922fc0a13d476` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.204.0.VNETWXM/degas_tw_global_images_OS2.0.204.0.VNETWXM_20250918.0000.00_15.0_tw_2faa5f4111.tgz) |
| `OS2.0.203.0.VNETWXM` | 2.2 | 15.0 | 2025-08-14 | 6.71 GiB | `9e0b8ab0702f508007225c12d7e61b1d` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.203.0.VNETWXM/degas_tw_global_images_OS2.0.203.0.VNETWXM_20250814.0000.00_15.0_tw_9e0b8ab070.tgz) |
| `OS2.0.202.0.VNETWXM` | 2.2 | 15.0 | 2025-06-26 | 6.71 GiB | `b8b65e41fd1d5b76e1c484bdc7fbc49b` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.202.0.VNETWXM/degas_tw_global_images_OS2.0.202.0.VNETWXM_20250626.0000.00_15.0_tw_b8b65e41fd.tgz) |
| `OS2.0.102.0.VNETWXM` | 2.1 | 15.0 | 2025-05-06 | 6.85 GiB | `180577c17982fb815a00fa4936db3755` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.102.0.VNETWXM/degas_tw_global_images_OS2.0.102.0.VNETWXM_20250506.0000.00_15.0_tw_180577c179.tgz) |
| `OS2.0.101.0.VNETWXM` | 2.1 | 15.0 | 2025-03-26 | 6.83 GiB | `4062ce280b8150bdf2d988de720b8d0f` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.101.0.VNETWXM/degas_tw_global_images_OS2.0.101.0.VNETWXM_20250326.0000.00_15.0_tw_4062ce280b.tgz) |
| `OS2.0.2.0.VNETWXM` | 2.0 | 15.0 | 2025-01-23 | 6.84 GiB | `f7baca86739b4d9450e5f46e53bf312c` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.2.0.VNETWXM/degas_tw_global_images_OS2.0.2.0.VNETWXM_20250123.0000.00_15.0_tw_f7baca8673.tgz) |
| `OS2.0.1.0.VNETWXM` | 2.0 | 15.0 | 2025-01-02 | 6.65 GiB | `0997fbb1c154bdd62dc458d7503a12a7` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.1.0.VNETWXM/degas_tw_global_images_OS2.0.1.0.VNETWXM_20250102.0000.00_15.0_tw_0997fbb1c1.tgz) |
| `OS1.0.6.0.UNETWXM` | 1.0 | 14.0 | 2024-11-25 | 6.32 GiB | `308bc18ccf8357581f1027c79242c22a` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.6.0.UNETWXM/degas_tw_global_images_OS1.0.6.0.UNETWXM_20241125.0000.00_14.0_tw_308bc18ccf.tgz) |
| `OS1.0.5.0.UNETWXM` | 1.0 | 14.0 | 2024-10-31 | 6.45 GiB | `65491dbc55...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.5.0.UNETWXM/degas_tw_global_images_OS1.0.5.0.UNETWXM_20241031.0000.00_14.0_tw_65491dbc55.tgz) |
| `OS1.0.3.0.UNETWXM` | 1.0 | 14.0 | 2024-09-20 | 6.43 GiB | `c86e7cce7482fbc3d6be749758d7eee2` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.3.0.UNETWXM/degas_tw_global_images_OS1.0.3.0.UNETWXM_20240920.0000.00_14.0_tw_c86e7cce74.tgz) |
| `OS1.0.2.0.UNETWXM` | 1.0 | 14.0 | 2024-07-31 | 6.28 GiB | `97b4cfcd7930dda9a51c57340d10b379` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.2.0.UNETWXM/degas_tw_global_images_OS1.0.2.0.UNETWXM_20240731.0000.00_14.0_tw_97b4cfcd79.tgz) |

</details>

<details>
<summary><strong>Turkey</strong> (TRXM) - 5/20 dumped, latest: <code>OS3.0.304.0.WNETRXM</code> (2026-10-20)</summary>

| Version | HyperOS | Android | Build Date | Size | MD5 | Downloads |
|---|---:|---:|:---:|---:|---|---|
| `OS3.0.304.0.WNETRXM` | 3.1 | 16.0 | 2026-10-20 | 7.65 GiB | `66236300f5e8fc9dd86b597123764627` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.304.0.WNETRXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETRXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETRXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.304.0.WNETRXM/SHA256SUMS) |
| `OS3.0.303.0.WNETRXM` | 3.1 | 16.0 | 2026-08-11 | 7.63 GiB | `1cb433d316429fab4e799a2ba188ee33` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.303.0.WNETRXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNETRXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNETRXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.303.0.WNETRXM/SHA256SUMS) |
| `OS3.0.302.0.WNETRXM` | 3.1 | 16.0 | 2026-06-12 | 7.63 GiB | `14620eac5cc0cfd0074b58e85e04c7e6` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.302.0.WNETRXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNETRXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNETRXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.302.0.WNETRXM/SHA256SUMS) |
| `OS3.0.301.0.WNETRXM` | 3.1 | 16.0 | 2026-05-06 | 7.60 GiB | `a45b82ac387249b3705b387fca60745d` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.301.0.WNETRXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNETRXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNETRXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.301.0.WNETRXM/SHA256SUMS) |
| `OS3.0.4.0.WNETRXM` | 3.0 | 16.0 | 2026-03-21 | 7.57 GiB | `ae39b2fd33d75ae3b6767f6ab7762851` | [Release](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/tag/OS3.0.4.0.WNETRXM) · [boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNETRXM/boot.img) · [init_boot.img](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNETRXM/init_boot.img) · [SHA256SUMS](https://github.com/nicodotgit/android_firmware_xiaomi_degas/releases/download/OS3.0.4.0.WNETRXM/SHA256SUMS) |
| `OS3.0.1.0.WNETRXM` | 3.0 | 16.0 | 2026-01-08 | 7.57 GiB | `7914f9cf6e...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS3.0.1.0.WNETRXM/degas_tr_global_images_OS3.0.1.0.WNETRXM_20260108.0000.00_16.0_tr_7914f9cf6e.tgz) |
| `OS2.0.207.0.VNETRXM` | 2.2 | 15.0 | 2025-12-18 | 7.22 GiB | `30f6ea1300...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.207.0.VNETRXM/degas_tr_global_images_OS2.0.207.0.VNETRXM_20251218.0000.00_15.0_tr_30f6ea1300.tgz) |
| `OS2.0.206.0.VNETRXM` | 2.2 | 15.0 | 2025-11-17 | 7.22 GiB | `b15b1b1899...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.206.0.VNETRXM/degas_tr_global_images_OS2.0.206.0.VNETRXM_20251117.0000.00_15.0_tr_b15b1b1899.tgz) |
| `OS2.0.205.0.VNETRXM` | 2.2 | 15.0 | 2025-10-15 | 7.25 GiB | `5fcbe1194492d2d09988631546e96f81` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.205.0.VNETRXM/degas_tr_global_images_OS2.0.205.0.VNETRXM_20251015.0000.00_15.0_tr_5fcbe11944.tgz) |
| `OS2.0.204.0.VNETRXM` | 2.2 | 15.0 | 2025-09-18 | 7.25 GiB | `c6b8ad955ee3fc10a9e42eaa1bcd6ec1` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.204.0.VNETRXM/degas_tr_global_images_OS2.0.204.0.VNETRXM_20250918.0000.00_15.0_tr_c6b8ad955e.tgz) |
| `OS2.0.203.0.VNETRXM` | 2.2 | 15.0 | 2025-08-14 | 7.24 GiB | `0f79264eebc6ede802b1ed7cb1088316` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.203.0.VNETRXM/degas_tr_global_images_OS2.0.203.0.VNETRXM_20250814.0000.00_15.0_tr_0f79264eeb.tgz) |
| `OS2.0.202.0.VNETRXM` | 2.2 | 15.0 | 2025-06-26 | 7.23 GiB | `73f683d703d1d7ae14b5d6b0c39447db` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.202.0.VNETRXM/degas_tr_global_images_OS2.0.202.0.VNETRXM_20250626.0000.00_15.0_tr_73f683d703.tgz) |
| `OS2.0.102.0.VNETRXM` | 2.1 | 15.0 | 2025-05-06 | 7.19 GiB | `2422b274f8e3edd4e549eb4966f4ce23` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.102.0.VNETRXM/degas_tr_global_images_OS2.0.102.0.VNETRXM_20250506.0000.00_15.0_tr_2422b274f8.tgz) |
| `OS2.0.101.0.VNETRXM` | 2.1 | 15.0 | 2025-03-26 | 7.25 GiB | `a43e442450a3cc4083958dad4022e6a1` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.101.0.VNETRXM/degas_tr_global_images_OS2.0.101.0.VNETRXM_20250326.0000.00_15.0_tr_a43e442450.tgz) |
| `OS2.0.3.0.VNETRXM` | 2.0 | 15.0 | 2025-01-23 | 7.25 GiB | `e258ad7a0eab72c7ac28f2aedef756ce` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.3.0.VNETRXM/degas_tr_global_images_OS2.0.3.0.VNETRXM_20250123.0000.00_15.0_tr_e258ad7a0e.tgz) |
| `OS2.0.2.0.VNETRXM` | 2.0 | 15.0 | 2025-01-09 | 7.23 GiB | `52e2ef0f6351f530fb9abdaf1e709b9a` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS2.0.2.0.VNETRXM/degas_tr_global_images_OS2.0.2.0.VNETRXM_20250109.0000.00_15.0_tr_52e2ef0f63.tgz) |
| `OS1.0.6.0.UNETRXM` | 1.0 | 14.0 | 2024-11-25 | 6.54 GiB | `f4b7dd390c4daabd4fae61c4c2a7a98a` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.6.0.UNETRXM/degas_tr_global_images_OS1.0.6.0.UNETRXM_20241125.0000.00_14.0_tr_f4b7dd390c.tgz) |
| `OS1.0.5.0.UNETRXM` | 1.0 | 14.0 | 2024-10-31 | 6.67 GiB | `3631e50a35...` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.5.0.UNETRXM/degas_tr_global_images_OS1.0.5.0.UNETRXM_20241031.0000.00_14.0_tr_3631e50a35.tgz) |
| `OS1.0.3.0.UNETRXM` | 1.0 | 14.0 | 2024-09-20 | 6.65 GiB | `e12e87c505162641811f40e975822da0` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.3.0.UNETRXM/degas_tr_global_images_OS1.0.3.0.UNETRXM_20240920.0000.00_14.0_tr_e12e87c505.tgz) |
| `OS1.0.2.0.UNETRXM` | 1.0 | 14.0 | 2024-08-20 | 6.49 GiB | `2d18b7bfd3a4005cd2a4ae1319822d2b` | Queued · [Official .tgz](https://cdnorg.d.miui.com/OS1.0.2.0.UNETRXM/degas_tr_global_images_OS1.0.2.0.UNETRXM_20240820.0000.00_14.0_tr_2d18b7bfd3.tgz) |

</details>
<!-- END GENERATED: archive -->

---

## Reconstructing a Flashable Fastboot Package

Requires **Python 3.10+** (standard library only, no `pip install` needed).

### Full Fastboot Package (ready for `flash_all.sh` / Mi Flash Tool)

```bash
./fwdump restore OS3.0.306.0.WNEEUXM -o ./degas_rom
```

This downloads `layout.json` and all release assets, verifies SHA-256 checksums, reassembles split files (`super.img.part00`, `.part01`, ...), and restores the original `images/` and `images/download_agent/` directory structure.

### Single Partition Images Only

```bash
./fwdump restore OS3.0.306.0.WNEEUXM --only boot.img,init_boot.img --flat -o ./images
```

You can also invoke the standalone script directly without the wrapper:

```bash
python3 scripts/restore_firmware.py OS3.0.306.0.WNEEUXM -o ./degas_rom
```

---

## Standalone Scripts and CLI Reference

All automation lives in `scripts/` as modular, single-purpose Python scripts that work both standalone (`python3 scripts/<name>.py ...`) and through the `./fwdump` CLI wrapper.

- **Runtime dependencies:** Python 3.10+ standard library only.
- **Optional accelerators:** `aria2c` (multi-connection downloads) and `pigz` (parallel gzip decompression). Both fall back automatically to pure Python (`urllib` and `tarfile`) when absent.
- **Exit codes:** `0` on success, `1` on error or validation failure. All scripts support `--help`, `--config`, `--json` (where applicable), and `-v`/`--verbose`.

| Wrapper Command | Standalone Script | Purpose |
|---|---|---|
| `./fwdump check` | `scripts/check_updates.py` | Query Mi Community and XiaomiFirmwareUpdater tracker feeds, HEAD-verify new `.tgz` builds on Xiaomi CDNs, and append them to `manifests/`. |
| `./fwdump add` | `scripts/add_firmware.py` | Manually register a fastboot build from a Xiaomi CDN URL or `.tgz` filename, auto-parsing metadata and probing size. |
| `./fwdump validate` | `scripts/validate_manifests.py` | Validate `config/device.json` and `manifests/*.json` schema, MD5 prefixes, version sorting, and optional `--check-cdn` reachability. |
| `./fwdump plan` | `scripts/plan_dumps.py` | Build the prioritized dump queue (`Tier 1`: newest pending build per region; `Tier 2`: historical backfill) and emit the GitHub Actions matrix. |
| `./fwdump probe` | `scripts/probe_mirrors.py` | Probe configured CDN mirrors via HTTP `HEAD` and optional 4 MiB range speed sampling. |
| `./fwdump download` | `scripts/download_firmware.py` | Download a fastboot `.tgz` via the fastest mirror and verify `md5_prefix` (and full `md5` if known). Aborts and deletes corrupt files. |
| `./fwdump extract` | `scripts/extract_firmware.py` | Extract `.tgz`, check for filename collisions, split files over 2 GiB into `.partNN`, and emit `layout.json`, `file_structure.txt`, and `SHA256SUMS`. |
| `./fwdump publish` | `scripts/publish_release.py` | Create a draft GitHub Release, upload and verify every asset size, promote to published, and write a `result.json` record. |
| `./fwdump apply-results` | `scripts/apply_results.py` | Merge `result.json` files from matrix dump jobs into `manifests/*.json`. |
| `./fwdump index` | `scripts/update_index.py` | Regenerate the ordered `README.md` firmware tables and `index.json` (`--check` fails on drift). |
| `./fwdump restore` | `scripts/restore_firmware.py` | End-user tool: fetch a release (or selected files), verify SHA-256 checksums, join split parts, and rebuild the flashable folder tree. |
| `./fwdump dump <ver>` | *(composite)* | Run `probe -> download -> extract --delete-archive -> publish` end-to-end with automatic temporary directory cleanup. |
| `./fwdump doctor` | *(composite)* | Inspect Python version, optional `aria2c`/`pigz`/`gh`, GitHub token status, manifest counts, and free disk space. |

### Standalone Examples

```bash
# Check upstream feeds for Indonesia updates without modifying manifests
python3 scripts/check_updates.py --region id --dry-run

# Validate all manifests and confirm every listed archive is live on Xiaomi CDNs
python3 scripts/validate_manifests.py --check-cdn

# Probe mirror throughput for a specific build
python3 scripts/probe_mirrors.py OS3.0.305.0.WNEIDXM

# Download, verify, and extract a fastboot package locally
python3 scripts/download_firmware.py OS3.0.305.0.WNEIDXM -o ./work
python3 scripts/extract_firmware.py ./work/degas_id_global_*.tgz -o ./work/assets

# Reconstruct a flashable tree offline from locally staged assets
python3 scripts/restore_firmware.py --from-dir ./work/assets -o ./restored_rom
```

---

## Automation Architecture

```mermaid
flowchart LR
    T["schedule (6h) / workflow_dispatch"] --> P["prepare: check_updates + plan_dumps"]
    P -->|"pending builds > 0"| D["dump (matrix): ./fwdump dump <version>"]
    P -->|"0 pending"| F["finalize: apply_results + validate + update_index"]
    D --> F
```

1. **Dual-source discovery:** `check_updates.py` cross-checks Mi Community's `getlinepackagelist` API (which publishes `global_dc` / `MIDC`) with XiaomiFirmwareUpdater's `miui-updates-tracker` feeds (which catch `id`, `tr`, and regional builds omitted from Mi Community), then verifies every candidate directly against Xiaomi's live CDNs (`cdnorg.d.miui.com` and `bn.d.miui.com`).
2. **New-release preemption:** `plan_dumps.py` places the newest pending build of each region in Tier 1 ahead of historical backfill, so newly released HyperOS updates are mirrored immediately even while older versions are still backfilling.
3. **Atomic publishing and single-commit sync:** Matrix jobs upload to draft releases, verify all asset byte sizes before publishing, and pass small result artifacts to `finalize`, which commits updated `manifests/*.json`, `README.md`, and `index.json` in a single race-free commit.

---

## Flashing Notes and Disclaimer

- **Unlocked bootloader required:** Fastboot `.tgz` packages require an unlocked bootloader to flash via `fastboot` (`flash_all.sh` / `flash_all_except_storage.sh`) or Mi Flash Tool.
- **Anti-rollback protection:** Always inspect `anti_version.txt` inside the package and compare it with `fastboot getvar anti` before downgrading. Flashing an older anti-rollback index can permanently brick the device.
- **Regional matching:** Only flash firmware matching your hardware variant (`MIXM`, `EUXM`, `MIDC`, `IDXM`, `RUXM`, `TWXM`, `TRXM`), and never run `flash_all_lock.sh` on a region other than the device's original factory region.
- **No warranty:** Firmware binaries are redistributed untouched from official Xiaomi servers solely for archival, development, and recovery purposes. See [LICENSE](LICENSE) for repository code licensing.
