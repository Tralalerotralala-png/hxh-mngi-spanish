# Hunter × Hunter: Maboroshi no Greed Island — Parche al español v1.0

Parche completo al **español neutro latinoamericano** (`v1.0`, basado en el parche inglés `hxh-mngi` v1.1) para **ハンター×ハンター 幻のグリードアイランド** (*Hunter × Hunter: Maboroshi no Greed Island*, PlayStation NTSC-J `SLPM-86651`).

## Qué incluye este lanzamiento

- **Fuente tipográfica extendida (16 glifos en doble plano 2bpp):** añade `Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡` en el plano bajo de `FILE.ARC` Slot 2 (`0x001A..0x00B7`) y actualiza los anchos proporcionales VWF en `SLPM_866.51` (`0x033918`), manteniendo intactos los 100,352 bytes de kanji en el plano alto (`0/100,352` bytes modificados).
- **Traducción completa (5,579 / 5,579 registros):** menús del ejecutable, distritos, 365 objetos/armas/armaduras/orbes/llaves + descripciones, 65 habilidades Nen + descripciones, UI de creación y puntuación final (`Slot 8`), mensajes de mazmorra/combate (`Slot 9`), mazmorras/misiones/tiendas/diálogos principales (`Slot 10`), y 85 guiones de eventos (`Slots 882..978`), además de corregir artefactos heredados de kanji residual y errores del texto base.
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
| `patch/hxh-mngi-esp-v1.0.xdelta` | `210,031` B | `508111CD` | `c2b32063060d4ed72647275143b76156` | `5a2231225bbadfddf5a56bdecd3f7ff05def731c` | `c539030d1c5305577ed15986d8f630a15df0307d4b2948853f112254fbca863b` |
| `hxh-mngi-esp-v1.0.bin` (salida) | `129,124,800` B | `C8943723` | `440ff3ed8c033171bf97e8937f56b6c5` | `e6bd83126ba1ab67af66b7cbd243985c4619e536` | `90917efae942b71e0cffe4c7777f659014cd6a9391c070cf7f051f93bca71954` |

---

## Cómo aplicar el parche

### Windows (interfaz gráfica — Delta Patcher)

1. Descarga **Delta Patcher** (o cualquier cliente compatible con **xdelta3**).
2. En **Original file**, selecciona tu volcado japonés Redump `SLPM-86651` (`.bin` de `129,124,800` bytes).
3. En **XDelta patch**, selecciona `hxh-mngi-esp-v1.0.xdelta`.
4. Haz clic en **Apply patch** para generar `hxh-mngi-esp-v1.0.bin`.

### Windows (PowerShell 5.1+, una sola línea)

Con `xdelta3.exe` en tu `PATH` o en la carpeta actual:

```powershell
if(Test-Path '.\original.bin'){xdelta3 -d -s '.\original.bin' '.\patch\hxh-mngi-esp-v1.0.xdelta' '.\hxh-mngi-esp-v1.0.bin';(Get-FileHash '.\hxh-mngi-esp-v1.0.bin').Hash}
```

El hash SHA-256 impreso debe coincidir exactamente con `90917EFAE942B71E0CFFE4C7777F659014CD6A9391C070CF7F051F93BCA71954`.

### Linux / macOS (`xdelta3`)

```bash
xdelta3 -d -s "original.bin" patch/hxh-mngi-esp-v1.0.xdelta hxh-mngi-esp-v1.0.bin
sha256sum hxh-mngi-esp-v1.0.bin
```

---

## Archivo `.cue` para emulador

Crea un archivo de texto llamado `hxh-mngi-esp-v1.0.cue` en la misma carpeta que `hxh-mngi-esp-v1.0.bin`:

```text
FILE "hxh-mngi-esp-v1.0.bin" BINARY
  TRACK 01 MODE2/2352
    INDEX 01 00:00:00
```

Abre el archivo **`.cue`** en tu emulador (por ejemplo, DuckStation), no el `.bin` directamente.

---

## Alcance de verificación

- **Verificado de forma determinista y automatizada:**
  - `validate_batch.py` y `qa_translation.py` sobre los `5,579` registros en los `17` lotes (`0` errores; `1` advertencia benigna por marcador `<PLAYER> Jenny`).
  - Reconstrucción de ida y vuelta `xdelta3 -d` idéntica bit a bit en SHA-256 (`90917efae942b71e0cffe4c7777f659014cd6a9391c070cf7f051f93bca71954`).
  - Integridad `MODE2/2352` Form 1 y regeneración EDC/ECC válida en los `390` sectores modificados de `54,900`; `SYSTEM.CNF` y `3MIN.DAT` idénticos a `original.bin`; directorio `FILE.ARC` intacto (`866` miembros); `0/100,352` bytes alterados en el plano alto kanji del Slot 2.
  - Redecodificación binaria directa desde `roundtrip.bin`: `5,579/5,579` registros exactos con `0` discrepancias y `0` palabras desconocidas.
  - Inspección visual de vistas PNG renderizadas directamente con la fuente y tabla VWF (`0x033918`) de `roundtrip.bin`, más `9/9` pruebas unitarias en `tests/test_pipeline.py`.
- **Pendiente de prueba en emulador real:** las pruebas jugables en vivo dentro de DuckStation quedan para validación en la máquina del usuario con el `.bin`/`.cue` generado por este parche.
