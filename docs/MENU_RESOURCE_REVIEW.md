# Main-title menu resource review

## v1.0.4 implementation

The title menu lives in two raw 4-bit indexed textures in `FILE.ARC` Slot 32. The first texture at +0x12E18 contains «Nueva partida», «Continuar», «Configuración», «Contraseña» and «Presiona START». The second at +0x1AE18 contains the «Contraseña:» heading. The builder replaces the label rectangles and checks both textures after reconstructing the disc from the patch. The original title logo, palette and menu layout are retained.

In v1.0.6 the menu labels share a font size, a baseline and a horizontal scale. Each label is placed at the center of the corresponding source lettering so the original sprite placement still aligns the rows.

## Requested Spanish labels

| English/source label | Spanish target | Context rule |
| --- | --- | --- |
| Press Start | Presiona START | Keep `START` as the physical button name. |
| New Game / New | Nueva partida | Use `Nueva partida` when there is room; `Nueva` only for a fixed short label. |
| Continue | Continuar | Resume an existing save. |
| Configuration | Configuración | Main-title settings entry. |
| Load Game | Cargar partida | File-management action, distinct from title-screen `Continuar`. |
| Save Game | Guardar partida | File-management action. |
| Quit / Leave | Salir | Exit the current menu or location. |

## Audit result (historical)

The then-current 5,579-entry text catalog and the English-baseline encoded text pools contained the in-game menus and file-management labels, but no encoded `Press Start`, `New Game`, `Continue`, or `Configuration` records. `3MIN.DAT` is bit-identical between the Japanese source and the English v1.1 baseline. The valid `FILE.ARC` TIM resources inspected at that time were font, sprite, portrait, and map assets; none contained these title labels as editable text. The current shipped catalog has `5,582` entries; the title labels remain texture patches rather than encoded text records.

The v1.0.1 context pass recorded the title-screen targets. The subsequent DuckStation VRAM dumps identified the raw Slot 32 container used by the v1.0.4 patch.

## Context rules now enforced

- `finally` as discovery or realization: `finalmente`.
- `at last` as arrival or relief: `por fin`.
- `lastly` as the final item in a list: `por último`; in the fixed affinity panel, `Último` fits the byte ceiling.
- `at the end` as temporal position: `al final`.
- `after all` as a concluding realization: `así que sí...` or `después de todo`, depending on sentence function.

Last updated: 2026-12-25
