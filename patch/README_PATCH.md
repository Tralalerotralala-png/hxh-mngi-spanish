# Hunter × Hunter: Maboroshi no Greed Island — Parche al español v1.0.15

Parche completo al **español neutro latinoamericano** (`v1.0.15`, basado en el parche inglés `hxh-mngi` v1.1) para **ハンター×ハンター 幻のグリードアイランド** (*Hunter × Hunter: Maboroshi no Greed Island*, PlayStation NTSC-J `SLPM-86651`).

## Qué incluye este lanzamiento

- **Fuente tipográfica extendida (16 glifos en doble plano 2bpp):** añade `Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡` en el plano bajo de `FILE.ARC` Slot 2 (`0x001A..0x00B7`) y actualiza los anchos proporcionales VWF en `SLPM_866.51` (`0x033918`), manteniendo intactos los 100,352 bytes de kanji en el plano alto (`0/100,352` bytes modificados).
- **Traducción completa (5,582 / 5,582 registros):** menús del ejecutable, distritos, 365 objetos/armas/armaduras/orbes/llaves + descripciones, 65 habilidades Nen + descripciones, UI de creación y puntuación final (`Slot 8`), mensajes de mazmorra/combate (`Slot 9`), mazmorras/misiones/tiendas/diálogos principales (`Slot 10`), y 85 guiones de eventos (`Slots 882..978`), además de corregir artefactos heredados de kanji residual y errores del texto base.
- **Glosario y estilo unificados:** español neutro (`tú` / `usted` / `ustedes`; sin `vosotros` ni *voseo*), `Greed Island` sin traducir, abreviaturas `PS / PA / PN / FUE / CON / AGI / DES / ATQ / DEF / PUN / EVA / RDM` y terminología verificada en [`docs/GLOSSARY.md`](../docs/GLOSSARY.md).
- **Créditos:** los créditos finales del personal permanecen sin modificar, al igual que en el parche base inglés.

---

## Requisitos del volcado original (`SLPM-86651`)

Este parche **solo** se aplica a una copia limpia Redump del disco japonés **SLPM-86651** en formato binario único (`MODE2/2352`, sin dividir por pistas ni formatos `.iso`/`.img`/`.ecm`/`.chd`).

| Propiedad | Valor exacto requerido (`original.bin`) |
| --- | --- |
| Serial | `SLPM-86651` (Japan NTSC-J, 1 pista `MODE2/2352`) |
| Tamaño | `129,124,800` bytes (`54,900` sectores) |
| CRC32 | `AA4F8A5E` |
| MD5 | `e45f41d921a446d9eeed52c16bbe94e4` |
| SHA-1 | `af7f343cb4b2f3f5055cef78a5238d490c63c7da` |
| SHA-256 | `5cfd55a181fa9a453039487a244c8937f6c348b230c14d9b74eec5373195a87b` |

No se distribuyen imágenes de disco ni binarios con derechos de autor; solo el archivo `.xdelta`.

---

## Sumas de verificación del parche y de la imagen resultante

| Archivo | Tamaño | CRC32 | MD5 | SHA-1 | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `patch/hxh-mngi-esp-v1.0.15.xdelta` | `214,327` B | `1B4110F4` | `8ebcd0edaf526362c2c1e60cefe28566` | `5b26d7573025152beb7250df855f9bf5386c53df` | `eae1caf24b2b2b38f418f8569b64d102d7da60254c1ac2be9de65d839eef27e0` |
| `hxh-mngi-esp-v1.0.15.bin` | `129,124,800` B | `89D1D953` | `d5a399350389b0d7684f1833e198c532` | `f07e45ecee13c32b84e16c2c4ae4c5af93288165` | `5f1f56d9baa0d39845439125ec9f347c2790eb61605d90c9f71b0fe1594dc883` |

---

## Cómo aplicar el parche

### Windows (interfaz gráfica — Delta Patcher)

1. Descarga **Delta Patcher** (o cualquier cliente compatible con **xdelta3**).
2. En **Original file**, selecciona tu volcado japonés Redump `SLPM-86651` (`.bin` de `129,124,800` bytes).
3. En **XDelta patch**, selecciona `hxh-mngi-esp-v1.0.15.xdelta`.
4. Haz clic en **Apply patch** para generar `hxh-mngi-esp-v1.0.15.bin`.

### Windows (PowerShell 5.1+, una sola línea)

Con `xdelta3.exe` en tu `PATH` o en la carpeta actual:

```powershell
if(Test-Path '.\original.bin'){xdelta3 -d -s '.\original.bin' '.\patch\hxh-mngi-esp-v1.0.15.xdelta' '.\hxh-mngi-esp-v1.0.15.bin';(Get-FileHash '.\hxh-mngi-esp-v1.0.15.bin').Hash}
```

El hash SHA-256 impreso debe coincidir exactamente con `5F1F56D9BAA0D39845439125EC9F347C2790EB61605D90C9F71B0FE1594DC883`.

### Linux / macOS (`xdelta3`)

```bash
xdelta3 -d -s "original.bin" patch/hxh-mngi-esp-v1.0.15.xdelta hxh-mngi-esp-v1.0.15.bin
sha256sum hxh-mngi-esp-v1.0.15.bin
```

---

## Archivo `.cue` para emulador

Crea un archivo de texto llamado `hxh-mngi-esp-v1.0.15.cue` en la misma carpeta que `hxh-mngi-esp-v1.0.15.bin`:

```text
FILE "hxh-mngi-esp-v1.0.15.bin" BINARY
  TRACK 01 MODE2/2352
    INDEX 01 00:00:00
```

Abre el archivo **`.cue`** en tu emulador (por ejemplo, DuckStation), no el `.bin` directamente.

---

## Alcance de verificación

- **Verificado de forma determinista y automatizada:**
  - `validate_batch.py` y `qa_translation.py` sobre los `5,582` registros en los `17` lotes (`0` errores; `1` advertencia benigna por marcador `<PLAYER> Jenny`).
  - Reconstrucción de ida y vuelta `xdelta3 -d` idéntica bit a bit en SHA-256 (`5f1f56d9baa0d39845439125ec9f347c2790eb61605d90c9f71b0fe1594dc883`).
  - Integridad `MODE2/2352` Form 1 y regeneración EDC/ECC válida en los `396` sectores modificados de `54,900`; `SYSTEM.CNF` y `3MIN.DAT` idénticos a `original.bin`; directorio `FILE.ARC` intacto (`866` miembros); `0/100,352` bytes alterados en el plano alto kanji del Slot 2.
  - Redecodificación binaria directa desde `roundtrip.bin`: `5,582/5,582` registros exactos con `0` discrepancias y `0` palabras desconocidas.
  - Inspección visual de vistas PNG renderizadas directamente con la fuente y tabla VWF (`0x033918`) de `roundtrip.bin`, más `10/10` pruebas unitarias en `tests/test_pipeline.py`.
- **DuckStation:** arranque confirmado en segundo plano. Queda pendiente una partida completa de verificación.
