# Hunter × Hunter: Maboroshi no Greed Island — Glosario Oficial en Español (Edición Completa)

Autoridad terminológica definitiva para la traducción al **español latinoamericano neutro** de **Hunter × Hunter: Maboroshi no Greed Island** (PlayStation NTSC-J, `SLPM-866.51`, octubre de 2000; línea base inglesa `hxh-mngi` v1.1).

Todas las tablas fijas de `SLPM_866.51` y `FILE.ARC` han sido auditadas, traducidas y validadas contra sus límites reales de bytes, líneas, caracteres y ancho proporcional en píxeles (`0x033918` + fuente 2bpp en `FILE.ARC` Slot 2).

## 1. Reglas de uso y restricciones binarias

1. **Español latinoamericano neutro**: usa **`tú`** para trato cercano/amistoso, **`usted`** solo cuando la dinámica japonesa del personaje lo exija (Wing, Satotz, Kurapika ante adultos/clientes, Netero, comerciantes o desconocidos formales) y **`ustedes`** para plural. Prohibido `vosotros` y el *voseo* regional.
2. **Preservación de nombres propios**: `Greed Island` (NUNCA *Isla Tener*), nombres de personajes canon (`Gon`, `Killua`, `Kurapika`, `Leorio`, `Ogyu`, `Hisoka`, `Zushi`, `Wing`, `Kastro`, `Hanzo`, `Pokkle`, `Satotz`, `Ponzu`, `Menchi`, `Netero`, `Kite`, `Squala`, `Mayu`, `Basho`, `Dalzollene`, `Neon`, `Melody`, `Tonpa`), técnicas con nombre propio (`BungeeGum`, `Idaten`, `BigBang`, `Shukuchi`, `Ten`, `Gyo`, `Nen`, `Hatsu`) y `Central Horn`.
3. **Límites estrictos de búfer en `SLPM_866.51` y `FILE.ARC`**:
   - Nombres de personaje y distritos: **8 caracteres máx.** (`single-16bit`).
   - Armas, armaduras, accesorios y objetos: **8 caracteres máx.** (`single-16bit`).
   - Habilidades Nen: **10 caracteres máx.** (`single-16bit`).
   - Descripciones de objetos y técnicas: **16 caracteres × 3 líneas máx.** (`single-16bit`).
   - Títulos del Tablón de Misiones: **16 caracteres máx.** (`single-16bit`).
   - Cajas de diálogo (`Slot 10` / eventos): **32 caracteres máx. por línea × 3 líneas máx. por ventana** (`packed-8bit` / mixto).
4. **Signos y diacríticos obligatorios**: `Á É Í Ó Ú Ü Ñ á é í ó ú ü ñ ¿ ¡` están inyectados en la página 0 (2 bits bajos) de `FILE.ARC` Slot 2 preservando intacto el plano kanji japonés (2 bits altos).

## 2. Fuente española de 16 glifos y tabla de anchos (`0x033918`)

| Glifo | Código hex | Ancho (px) | Mapeo original reemplazado (libre en texto) |
| --- | --- | --- | --- |
| `á` | `0x001A` | 10 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `é` | `0x001B` | 10 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `í` | `0x0036` | 6 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `ó` | `0x0037` | 11 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `ú` | `0x0057` | 10 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `ü` | `0x0058` | 10 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `ñ` | `0x00A9` | 10 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `¡` | `0x00AA` | 5 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `Á` | `0x00B0` | 14 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `É` | `0x00B1` | 11 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `Í` | `0x00B2` | 6 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `Ó` | `0x00B3` | 14 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `Ú` | `0x00B4` | 12 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `Ü` | `0x00B5` | 12 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `Ñ` | `0x00B6` | 12 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |
| `¿` | `0x00B7` | 12 | libre en texto EN/JP activo (compatible `single-16bit` y `packed-8bit`) |

Símbolos especiales conservados del original: `0x0000` espacio (`6 px`; `16 px` si abre línea en menú), `0x0038` `*` (`11 px`), `0x0039` `♥`, `0x003A` `♠`, `0x003B` `♣`, `0x0056` `~`, `0x0059` `◆`, `0x00AD` `◯` (botón Círculo de PlayStation, codificado en MIPS `0x80043304`).

## 3. Menús, estadísticas y terminología central

| Inglés (`hxh-mngi`) | Etiqueta UI corta | Forma completa en prosa | Notas |
| --- | --- | --- | --- |
| Hunter × Hunter | Hunter × Hunter | Hunter × Hunter | conservar título oficial |
| Maboroshi no Greed Island | Maboroshi no Greed Island | Maboroshi no Greed Island | conservar subtítulo |
| Greed Island | Greed Island | Greed Island | **nunca** traducir como *Isla Tener* |
| Hunter | Hunters | Hunter / cazador | `Hunters` en rótulos cortos; `cazador` en prosa |
| Hunter Association | Gremio | Asociación de Cazadores | `Gremio` en pestaña de hub (6 car.) |
| Auto | Auto | Automático | menú principal (4 car.) |
| Items | Obj. / Objetos | objetos | `Obj.` (5 car. máx.) / `Objetos` (espacio amplio) |
| Equip | Equi. | equipar / equipo | `Equi.` en menú principal |
| Skill | Técn. | técnicas | `Técn.` en menú de pausa y barra |
| Stats | Estad | estado | `Estad` en menú de pausa |
| File | Datos | archivo / partida | `Datos` en menú de pausa y tarjetas |
| Setup / Config | Opc. / Ajust. / Ajustes | configuración / ajustes | usar `Opc.`/`Ajust.` según ancho |
| Quest | Mis. / Misiones | misión / misiones | `Mis.` (5 car.) / `Misiones` |
| HP | PS | Puntos de Salud | `Heals 50% max HP` → `Cura 50% PS máx.` |
| AP | PA | Puntos de Aura | **no** usar PM/MP |
| NP | PN | Puntos de Nen | **no** usar PM/MP |
| STR / CON / AGL / DEX | FUE / CON / AGI / DES | Fuerza / Concentración / Agilidad / Destreza | estadísticas de personaje |
| ATK / DEF / HIT / EVA / SPD / RDM | ATQ / DEF / PUN / EVA / VEL / RDM | Ataque / Defensa / Puntería / Evasión / Velocidad / RDM | estadísticas de equipo y combate |
| EXP | EXP | experiencia | puntos de experiencia |
| Jenny / J | Jenny / J | Jenny / J | moneda del juego |
| Recorder | Grabador / Grabadora | Grabadora | `Grabador` (8 car.) / `Grabadora` en diálogo |
| Enhancer | Potenciador | Potenciador | afinidad Nen (`Pot.` / `Potenc.`) |
| Transmuter | Transmutador | Transmutador | afinidad Nen (`Tran` / `Transm.`) |
| Emitter | Emisor | Emisor | afinidad Nen (`Emis` / `Emisión`) |
| Manipulator | Manipulador | Manipulador | afinidad Nen (`Mani` / `Manipul`) |
| Conjurer | Materializador | Materializador | afinidad Nen (`Mat.` / `Mater.`) |
| Specialist | Especialista | Especialista | afinidad Nen (`Espe` / `Espec.`) |
| Sleep | Sueño | Sueño | estado alterado |
| Palsy / Paralysis | Parál. | Parálisis | estado alterado |
| Poison | Veneno | Veneno | estado alterado |
| Chaos | Confus. | Confusión | estado alterado |
| Nen seal | Sello Nen | Sello de Nen | estado alterado |
| Thousand Ears | Las Mil Orejas | Las Mil Orejas | red de informantes en Greed Island |
| Cyber Page | Ciber / Red Hunter | Red Hunter / Página | portal de información y encargos |
| Accessories / jewelry | Accesorios | accesorios / joyería | menú = `Accesorios`; artesanía en diálogos = `joyería` |
| Blood Eater | Devorasangre | Devorasangre | criatura; `docs/STYLE.md` exige `Devorasangre` |
| Ending Score / Quests / Losses | Puntos / Mision: / Derrot: | puntuación final / misiones / derrotas | pantalla de resultados (`Slot 8`) |

## 4. Personajes, aliados y guía de registro de voz

| Personaje | Etiqueta | Trato / registro | Rasgos de voz obligatorios |
| --- | --- | --- | --- |
| Héroe (`Hero` / `<PLAYER>`) | `Héroe` | `tú` (amigable) / `usted` (formal) | protagonista amnésico; educado pero decidido |
| Gon Freecss | `Gon` | `tú` (cercano, alegre) | directo, optimista, curioso (`¡Genial!`, `Gon-san` -> `señor`) |
| Killua Zoldyck | `Killua` | `tú` (desenfadado) | irónico, rápido, protector con Gon (`¡Oye!`, `Tch`, `Je`) |
| Kurapika | `Kurapika` | `usted` (adultos/clientes) / `tú` (amigos) | sobrio, preciso, reflexivo; `Ojos Escarlata`, `Brigada Fantasma` / `Araña` |
| Leorio | `Leorio` | `tú` (cercano, expresivo) | coloquial, impulsivo, buen corazón (`¡Oye!`, `Maldición`) |
| Ogyu | `Ogyu` | `usted` / serio | personaje original del juego; sobrio y breve |
| Hisoka | `Hisoka` | `tú` seductor / teatral | juguetón, inquietante; conservar `♥`, `♠`, `♣`, `◆`, `~` |
| Zushi | `Zushi` | `usted` respetuoso (`¡Sí, señor!` / `Maestro`) | disciplinado, aprendiz de Wing |
| Wing | `Wing` | `usted` cortés y docente | amable, formal, maestro de Nen |
| Kastro | `Kastro` | `tú` / `usted` seguro | orgulloso, refinado, obsesionado con superar a Hisoka |
| Hanzo | `Hanzo` | `tú` directo y charlatán | tono shinobi desenfadado (`Ninjato`, `Shukuchi`) |
| Pokkle | `Pokkle` | `tú` pragmático | cazador de bestias míticas; directo |
| Satotz | `Satotz` | `usted` sumamente educado | examinador sereno y formal |
| Ponzu | `Ponzu` | `tú` amable | cazadora de insectos y químicos |
| Menchi | `Menchi` | `tú` exigente y apasionada | Hunter Gourmet; habla de ingredientes y cocina |
| Netero | `Netero` | `tú` jovial de anciano (`Jo, jo, jo`) | presidente de la Asociación; sabio y juguetón |
| Kite | `Kite` | `tú` firme y sereno | mentor experimentado de cazadores |
| Squala / Mayu | `Squala` / `Mayu` | `usted`/`tú`; Mayu infantil | Squala preocupado; Mayu usa `¡Buaaa!`, `Hip...`, `¡Señor!` |
| Neon / Dalzollene / Melody / Basho / Tonpa | conservar nombres | según escena | guarda nombre canon; `Brigada Fantasma`, `Bestias de la Sombra` |

## 5. Distritos (8) y Mazmorras (67)

### 5.1 Distritos
| Inglés | Etiqueta (7 car.) | Forma completa |
| --- | --- | --- |
| Port | `Pto.` | Puerto |
| Desert | `Desrt.` | Desierto |
| City | `Urbe` | Ciudad |
| Snows | `Nieve` | Nieves |
| Jungle | `Jungla` | Jungla |
| Volcano | `Volcán` | Volcán |
| Marsh | `Pant.` | Pantano |
| Mech | `Mec.` | Distrito Mecánico |

### 5.2 Mazmorras y zonas (`Slot 10` + diálogos)
| Inglés | Etiqueta (8 car.) | Forma completa en diálogos |
| --- | --- | --- |
| Yuni | `Yuni` | Llanuras de Yuni |
| Kami | `Kami` | Cueva de Kami |
| Hito | `Hito` | Sendero de Hito |
| Kari | `Kari` | Ruinas de Kari |
| Karido | `Karido` | Ruinas de Karido |
| Raiz | `Raiz` | Llanuras de Raiz |
| Mos | `Mos` | Llanuras de Mos |
| Taru | `Taru` | Llanuras de Taru |
| Ragu | `Ragu` | Sendero de Ragu |
| Port | `Pto.` | Puerto |
| Hai | `Hai` | Desierto de Hai |
| Haido | `Haido` | Oasis de Haido |
| Sekudo | `Sekudo` | Ruinas de Sekudo |
| Sekdoro | `Sekdoro` | Ruinas de Sekdoro |
| BugRuins | `R. Bug` | Ruinas de Bug |
| Tsutan | `Tsutan` | Ruinas de Tsutan |
| Kem | `Kem` | Desierto de Kem |
| Yanus | `Yanus` | Ruinas de Yanus |
| Hakuji | `Hakuji` | Desierto de Hakuji |
| Mitsumi | `Mitsumi` | Pantano de Mitsumi |
| Katsumi | `Katsumi` | Pantano de Katsumi |
| KleidoMr | `M.Kleido` | Mansión de Kleido |
| Aaru | `Aaru` | Ruinas de Aaru |
| ApuTower | `T. Apu` | Torre de Apu |
| ApuUnder | `Sub. Apu` | Subterráneo de Apu |
| Karubu | `Karubu` | Ruinas de Karubu |
| Kanro | `Kanro` | Pantano de Kanro |
| Shikuro | `Shikuro` | Cueva de Shikuro |
| Suzuno | `Suzuno` | Torre de Suzuno |
| TownMall | `Gal.Town` | Galería subterránea de Town |
| JelPlant | `Fáb. Jel` | Fábrica de Jel |
| JelManor | `Mans.Jel` | Mansión de Jel |
| KleidoPl | `FábKleid` | Fábrica de Kleido |
| JelDepot | `Dep. Jel` | Depósito de Jel |
| Tar Plt | `Fáb. Tar` | Fábrica de Tar |
| JelTower | `T. Jel` | Torre de Jel |
| Azuma | `Azuma` | Torre de Azuma |
| Senda | `Senda` | Nieves de Senda |
| Kitamori | `Kitamori` | Ruinas de Kitamori |
| Kitayama | `Kitayama` | Ruinas de Kitayama |
| Akano | `Akano` | Cueva de Akano |
| Shirono | `Shirono` | Nieves de Shirono |
| Suwa | `Suwa` | Nieves de Suwa |
| S. Ice | `Hielo S.` | Cueva de hielo del sur |
| Hinoto | `Hinoto` | Cueva de Hinoto |
| Old Tar | `Ant. Tar` | Mansión antigua de Tar |
| Sedan | `Sedan` | Ciudad de Sedan |
| Girofu | `Girofu` | Jungla de Girofu |
| Noro | `Noro` | Ruinas de Noro |
| Norodo | `Norodo` | Ruinas de Norodo |
| Cross | `Cross` | Cueva de Cross |
| DarkRuin | `R. Osc.` | Ruinas oscuras |
| Riumu | `Riumu` | Cueva de Riumu |
| Sauzu | `Sauzu` | Jungla de Sauzu |
| Puru | `Puru` | Ruinas de Puru |
| Robe | `Robe` | Jungla de Robe |
| WillCave | `C. Will` | Cueva de Will |
| TimuCave | `C. Timu` | Cueva de Timu |
| KusaVolc | `V.Kusat.` | Volcán de Kusatsu |
| Raddo | `Raddo` | Ruinas de Raddo |
| Bone | `Bone` | Ruinas de Bone |
| Bauru | `Bauru` | Cueva de Bauru |
| Rabi | `Rabi` | Ruinas de Rabi |
| Neck | `Neck` | Cueva de Neck |
| Miyase | `Miyase` | Ruinas de Miyase |
| Kusatsu | `Kusatsu` | Volcán de Kusatsu |
| C. Horn | `C. Horn` | Central Horn |

## 6. Tablón de Misiones (65 registros / 64 títulos ingleses únicos en `Slot 10`)

| Inglés | Título español (16 car. máx.) |
| --- | --- |
| Barb Needles | `Agujas espina` |
| Red Herb | `Hierba roja` |
| Carving Stock | `Madera talla` |
| The Emblem | `El emblema` |
| Great Stamps | `Sellos grandes` |
| Green Liquid | `Líquido verde` |
| Rainbow Thread | `Hilo arcoíris` |
| Food Supply | `Provisiones` |
| Bronze Horn | `Cuerno bronce` |
| Black Feather | `Pluma negra` |
| Frostbear Paws | `Zarpas heladas` |
| Blood Bulb | `Bulbo sangre` |
| Akane Stems | `Tallos Akane` |
| Parrots to Stuff | `Loros disecar` |
| Tail Barbs | `Aguijones cola` |
| Silver Tails | `Colas de plata` |
| Dinosaur Hide | `Piel dinosaurio` |
| Flame Crystal | `Cristal fuego` |
| Catch the Hounds | `Atrapa sabuesos` |
| Stolen Gem | `Gema robada` |
| Slime Cull | `Caza de limos` |
| Black Slime | `Limo negro` |
| White Scorpion | `Escorpión blnc.` |
| Red Frog | `Rana roja` |
| Dinosaur Cull | `Cazar dinos.` |
| Foxbear Cull | `Cazar zorros-o.` |
| Avenge a Friend | `Vengar un amigo` |
| Robber Gang | `Banda ladrones` |
| Switch Door | `Puerta palanca` |
| Door Survey | `Contar puertas` |
| Room Count | `Contar salas` |
| Floor Survey | `Inspecc. pisos` |
| Deliver a Letter | `Entregar carta` |
| Deliver Armor | `Entregar armad.` |
| Black Ginkgo | `Ginkgo negro` |
| Potter's Clay | `Arcilla fina` |
| Yellow Wolf | `Lobo amarillo` |
| Black Stamp | `Sello negro` |
| Wraith Curse | `Maldición` |
| Cloud Cull | `Cazar espectros` |
| Amber Cactus | `Cactus ámbar` |
| Millwood Branch | `Rama milenaria` |
| Sleep Ivy | `Hiedra sueño` |
| Poison Ivy | `Hiedra veneno` |
| Thorn Violet | `Violeta espina` |
| Rock Worm | `Gusano roca` |
| Flame Rock | `Roca de llama` |
| Weapon Decor | `Adorno de arma` |
| Rare Delicacy | `Manjar exótico` |
| Missing Peddler | `Vendedor perd.` |
| Lost Pet | `Mascota perdida` |
| Feather Trim | `Adorno de pluma` |
| Meat Survey | `Inspecc. carne` |
| Shape Contest | `Concurso forma` |
| Secret Papers | `Docs. secretos` |
| Desert Horn Bug | `Escarab. cuerno` |
| Green Stone | `Piedra verde` |
| Speed Rat | `Rata veloz` |
| Tasty Lizard | `Lagarto sabroso` |
| Missing Friend | `Amigo perdido` |
| Display Armor | `Armadura exhib.` |
| Missing Trader | `Mercader perd.` |
| Dragon Water | `Agua de dragón` |
| Gelatin Cube | `Cubo gelatina` |

## 7. Habilidades de Nen (65 técnicas en `SLPM_866.51`)

| Inglés | Nombre UI (10 car.) | Descripción en juego (16×3) |
| --- | --- | --- |
| Ten | `Ten` | -  PA 8 / 10 turnos DEF+5 |
| Gyo | `Gyo` | -  PA 5 / Detecta trampas / cercanas. |
| TigerBite | `MordidTigr` | Potenc.  PA 15 / Daña a 1 rival / adyacente. |
| TrueTiger | `TigreReal` | Potenc.  PA 40 / Daña a 1 rival / adyacente. |
| TornadoTop | `TrompoTorn` | Potenc.  PA 30 / Hiere a quien / te ataque. |
| ShotTop | `TrompoDisp` | Potenc.  PA 30 / Ataque a / distancia. |
| WarWaltz | `ValsGuerra` | Potenc.  PA 25 / Ataque a / distancia. |
| BurstStep | `PasoVeloz` | Potenc.  PA 10 / Avanza 5 hexág. / en línea recta. |
| TwinSnakes | `SerpGemela` | Potenc.  PA 30 / Ataque directo. |
| HolyChain | `CadSagrada` | Potenc.  PA 15 / Cura 40% PS máx. / a 1 aliado. |
| Idaten | `Idaten` | Potenc.  PA 20 / 5 turnos AGI+15 |
| Berserker | `Berserker` | Potenc.  PA 30 / 5 turnos ATQ+20 |
| EarthBreak | `RompeTierr` | Potenc.  PA 80 / Daña a 1 rival / adyacente. |
| IronGuard | `EscuHierro` | Potenc.  PA 20 / 5 turnos DEF+30 |
| AngelBreth | `AlientoÁng` | Potenc.  PA 20 / Cura 50% PS máx. / a 1 aliado. |
| Double | `Doble` | Mater.  PA 25 / Ataca a 1 rival / adyacente. |
| VoidSword | `EspadVacío` | Mater.  PA 60 / Daña a 1 rival / adyacente. |
| Imp'sTrap | `TrampaImp` | Mater.  PA 50 / Coloca trampa / explosiva. |
| NeedleBed | `CamaAgujas` | Mater.  PA 25 / Daña a varios / enemigos cerca. |
| NenShield | `EscudoNen` | Mater.  PA 25 / 3 turnos, doble / defensa Nen. |
| NenArmor | `ArmadNen` | Mater.  PA 25 / 3 turnos, doble / defensa física. |
| Handguns | `Pistolas` | Emisión  PA 30 / Daña rivales / frente a ti. |
| SpiralShot | `TiroEspirl` | Emisión  PA 50 / Daña en línea / de 5 hexágonos. |
| Firestorm | `TormFuego` | Emisión  PA 45 / Daña a varios / enemigos cerca. |
| BigBang | `BigBang` | Emisión  PA 50 / Daña enemigos / a distancia. |
| EnergyFlow | `FlujoEnerg` | Emisión  PA 5 / Da 50% de PA a / un aliado cerca. |
| GreenMist | `NieblVerde` | Emisión  PA 15 / Baja 30% punter. / a 1 enemigo. |
| DowseChain | `CadZahorí` | Manipul  PA 25 / 5 turnos, / evasión x1.5. |
| JudgeChain | `CadJuicio` | Manipul  PA 35 / Efecto especial / por 5 turnos. |
| Lullaby | `Arrullo` | Manipul  PA 25 / Puede dormir / por 5 turnos. |
| BlackSheep | `OvejaNegra` | Manipul  PA 25 / Puede confundir / por 5 turnos. |
| SnakeGlare | `MiradaSerp` | Manipul  PA 25 / Puede paralizar / por 5 turnos. |
| ShadowSew | `CoserSombr` | Manipul  PA 25 / Puede inmoviliz. / por 5 turnos. |
| Cleansing | `Purificar` | Manipul  PA 20 / Cura estados / a 1 unidad. |
| BungeeGum | `BungeeGum` | Transm.  PA 15 / Atrae a 1 rival / y lo daña. |
| TextureSrp | `TextSorpr` | Transm.  PA 30 / Levanta un muro / por 10 turnos. |
| HundredFce | `CienCaras` | Transm.  PA 40 / 5 turnos, toma / forma de unidad. |
| Chameleon | `Camaleón` | Transm.  PA 25 / 5T intocable, / solo te mueves. |
| SaintCare | `CuidSanto` | Transm.  PA 20 / Cura 30% PS máx. / a 1 unidad. |
| 6thSense | `6oSentido` | Transm.  PA 30 / Muestra rivales / de este piso. |
| EmperorTme | `HoraEmper` | Espec.  PA 25 / Afinidad 100%, / pero PA-2/turno. |
| Prison | `Prisión` | Espec.  PA 30 / Sella ataques / por 5 turnos. |
| Warp | `Teletransp` | Espec.  PA MÁX / Escapa de la / mazmorra. |
| LimbBend | `DoblBrazos` | -  PA 10 / Ataca con +20% / de precisión. |
| Shukuchi | `Shukuchi` | -  PA 10 / Avanza 3 hexág. / en línea recta. |
| Skill3 | `Técnica 3` | Pend. |
| IaiSlash | `CorteIai` | -  PA 10 / Daña 1 rival / a distancia. |
| IronCutter | `CortHierro` | -  PA 20 / Daña 1 rival, / ignora defensa. |
| VoidSlash | `TajoVacío` | -  PA 30 / Daña 3 rivales / frente a ti. |
| TwinSlash | `TajoDoble` | -  PA 10 / Daña a 1 rival / adyacente. |
| SwallowCut | `CortGolond` | -  PA 20 / Daña 1 rival / a distancia. |
| TwinDance | `DanzaDoble` | -  PA 30 / Daña a varios / enemigos cerca. |
| FirstAid | `PrimAuxil` | Potenc.  PA 10 / Cura 30% PS máx. / a 1 unidad. |
| EdgeBlade | `FiloAgudo` | Potenc.  PA 30 / Atraviesa 3 / hexág. a dist. |
| WhiteTiger | `TigreBlnc` | -  PA 10 / Daña a 1 rival / adyacente. |
| BlueDragon | `DragónAzul` | -  PA 20 / Empuja 1 rival / 2 hexágonos. |
| BlackTort | `TortugNegr` | -  PA 30 / Daña 1 rival / a distancia. |
| RapidBow | `ArcoVeloz` | -  PA 10 / Hiere 2 veces / a distancia. |
| ThunderBow | `ArcoTrueno` | -  PA 30 / Ataca a 1 / rival adyacente. |
| GroundFlip | `GiroTierra` | Potenc.  PA 10 / Ataca a 1 / rival adyacente. |
| Pull | `Atracción` | Potenc.  PA 20 / Atrae rivales / a 3 hexágonos. |
| FourGates | `4Puertas` | Mater.  PA 20 / Daña rivales / a distancia. |
| EraserEdge | `FiloBorrad` | -  PA 20 / Daña 1 rival, / puede paralizar. |
| WindBlade | `FiloViento` | -  PA 30 / Daña a 1 rival / adyacente. |
| Spare | `Reserva` | Pend. |

## 8. Armas, armaduras, accesorios y objetos (`SLPM_866.51`)

### 8.1 Armas y equipamiento (`000`–`133`)
| Inglés | Etiqueta (8 car.) | Descripción / Nombre completo |
| --- | --- | --- |
| Bamboo | `Bambú` | Bambú |
| FlyRod | `CañaMosc` | Caña de mosca |
| GlassRod | `CañaVidr` | Caña de vidrio |
| CarbonRd | `CañaCarb` | Caña de carbono |
| CustomRd | `CañaEsp.` | Caña especial |
| IronClaw | `GarrHier` | Garra de hierro |
| SteelClw | `GarrAcer` | Garra de acero |
| RockClaw | `GarrRoca` | Garra de roca |
| OniWail | `Lamento` | Lamento Oni |
| CutClaw | `GarrFilo` | Garra afilada |
| Bokken | `Bokken` | Bokken |
| Chukara | `Chukara` | Chukara |
| Yatagan | `Yatagán` | Yatagán |
| Kindjal | `Kindjal` | Kindjal |
| Kadara | `Kadara` | Kadara |
| Knife | `Cuchillo` | Cuchillo |
| MainGche | `DagaMano` | Daga de mano |
| TitanScl | `BistTitn` | Bisturí titán |
| StunEdge | `FiloAtur` | Filo aturdidor |
| LasrScal | `BistLás.` | Bisturí láser |
| Staff | `Bastón` | Bastón |
| SummnRod | `VarInvoc` | Vara invocadora |
| DruidStf | `BastDrui` | Bastón druida |
| AmonRod | `VaraAmon` | Vara de Amon |
| DragnStf | `BastDrag` | Bastón dragón |
| Cards | `Cartas` | Cartas |
| BluffCrd | `CartEng.` | Carta de engaño |
| Tarot | `Tarot` | Tarot |
| HellJdge | `JuezInfi` | Juez infernal |
| EdgeDevl | `FiloDiab` | Filo demoníaco |
| Knuckle | `Nudillos` | Nudillos |
| SteelFst | `PuñoAcer` | Puño de acero |
| MetaKnkl | `NudilMet` | Nudillo de metal |
| ThndrFst | `PuñoRayo` | Puño del trueno |
| HellKnkl | `PuñoInfi` | Puño infernal |
| Sap | `Cachip.` | Cachiporra |
| BombGlov | `GuanBomb` | Guante bomba |
| SealGntl | `GuantSel` | Guantelete sello |
| ExGlove | `GuantEx` | Guante Ex |
| Suzaku | `Suzaku` | Suzaku |
| IronFang | `ColmHier` | Colmillo hierro |
| SteelFng | `ColmAcer` | Colmillo acero |
| WhiteFng | `ColmBlnc` | Colmillo blanco |
| TigerFng | `ColmTigr` | Colmillo tigre |
| BlackFng | `ColmNegr` | Colmillo negro |
| Ninjato | `Ninjato` | Ninjato |
| Kotetsu | `Kotetsu` | Kotetsu |
| Shiranui | `Shiranui` | Shiranui |
| Asura | `Asura` | Asura |
| Murasame | `Murasame` | Murasame |
| ShortBow | `ArcoCort` | Arco corto |
| LongBow | `ArcoLarg` | Arco largo |
| Crossbow | `Ballesta` | Ballesta |
| AeroBow | `ArcoAér.` | Arco aéreo |
| WindBow | `ArcoVien` | Arco del viento |
| Whip | `Látigo` | Látigo |
| ChainWhp | `LátigCad` | Látigo cadena |
| FlameWhp | `LátigFue` | Látigo de fuego |
| Tentacle | `Tentácul` | Tentáculo |
| Spiral | `Espiral` | Espiral |
| Hornet | `Avispón` | Avispón |
| EdgeBee | `AbejaFil` | Abeja de filo |
| KillrBee | `AbejAses` | Abeja asesina |
| AncntBee | `AbejAnc.` | Abeja ancestral |
| ChaosBee | `AbejCaos` | Abeja del caos |
| VegKnife | `CuchVerd` | Cuch. verdura |
| Sashimi | `Sashimi` | Cuch. sashimi |
| Utility | `Multiuso` | Cuch. multiuso |
| SobaKnif | `CuchSoba` | Cuchillo soba |
| Cleaver | `Hachuela` | Hachuela |
| Katana | `Katana` | Katana |
| Tachi | `Tachi` | Tachi |
| Kikuichi | `Kikuichi` | Kikuichimonji |
| Masamune | `Masamune` | Masamune |
| Muramasa | `Muramasa` | Muramasa |
| Cloth | `Tela` | Defensa: 5 / Especial: / - |
| LthrVest | `ChalCuer` | Defensa: 8 / Especial: / - |
| HardLthr | `CuerDuro` | Defensa: 10 / Especial: / - |
| EdgeWear | `TrajFilo` | Defensa: 13 / Especial: / - |
| Combat | `Combate` | Defensa: 15 / Especial: / FUE+2 |
| NinjaGrb | `TrajNinj` | Defensa: 18 / Especial: / AGI+3 |
| BlackGrb | `TrajNegr` | Defensa: 20 / Especial: / - |
| LiteGard | `ProtLige` | Defensa: 20 / Especial: / Contraat. 5% |
| HvyGuard | `ProtPesa` | Defensa: 25 / Especial: / Contraat. 10% |
| MrtsGrd | `ProtMart` | Defensa: 25 / Especial: / Contraat. 20% |
| MtlGuard | `ProtMet.` | Defensa: 28 / Especial: / AGI-2 |
| SigmaGrd | `ProtSigm` | Defensa: 18 / Especial: / Regen. PA +5% |
| MysteryG | `ProtMist` | Defensa: 15 / Especial: / Regen. PA +15% |
| OmegaGrd | `ProtOmeg` | Defensa: 20 / Especial: / Regen. PA +25% |
| LthrCap | `GorrCuer` | Defensa: 3 / Especial: / - |
| Bandana | `Bandana` | Defensa: 4 / Especial: / - |
| Helmet | `Casco` | Defensa: 5 / Especial: / Sin derrumbes |
| Headgear | `Yelmo` | Defensa: 7 / Especial: / - |
| PlumeCap | `GorrPlum` | Defensa: 3 / Especial: / AGI+1 |
| Crimson | `Carmesí` | Defensa: -5 / Especial: / FUE+3 AGI+1 |
| DeltaGer | `EquipDel` | Defensa: 15 / Especial: / - |
| CatsEye | `OjoGato` | Defensa: 2 / Especial: / - |
| Fngrless | `SinDedos` | Defensa: 5 / Especial: / DES+1 |
| LthrGlov | `GuanCuer` | Defensa: 6 / Especial: / - |
| PwrGlove | `GuanFuer` | Defensa: 8 / Especial: / FUE+2 |
| ArmGuard | `Brazal.` | Defensa: 10 / Especial: / - |
| Gauntlet | `Guantele` | Defensa: 12 / Especial: / DES-2 |
| HvnGlove | `GuantCie` | Defensa: 10 / Especial: / CON+2 |
| GodGlove | `GuanDios` | Defensa: 5 / Especial: / FUE+5 |
| CatsPaw | `GarraGat` | Defensa: 2 / Especial: / - |
| Shoes | `Zapatos` | Defensa: 3 / Especial: / - |
| LthrBoot | `BotCuero` | Defensa: 5 / Especial: / - |
| Climbers | `BotEscal` | Defensa: 5 / Especial: / Sin empuje |
| Steeltoe | `BotAcero` | Defensa: 8 / Especial: / - |
| HovrBoot | `BotFlot.` | Defensa: 3 / Especial: / Movim. x2 |
| TigrBoot | `BotTigre` | Defensa: 3 / Especial: / Sin trampas |
| WardCoat | `AbrProt` | Defensa: 3 / Especial: / Sin ventiscas |
| PwrRing | `AnilFuer` | Defensa: 2 / Especial: / FUE+5 |
| GardRing | `AnilProt` | Defensa: 2 / Especial: / DES+5 |
| WindAnkl | `TobVien.` | Defensa: 3 / Especial: / AGI+5 |
| WiseBand | `CintSab.` | Defensa: 3 / Especial: / CON+5 |
| WardBand | `BndProt` | Defensa: 3 / Especial: / RDM+5 |
| Moonlite | `LuzLuna` | Defensa: 2 / Especial: / PS+10 por turno |
| AuraRing | `AnilAura` | Defensa: 2 / Especial: / Costo PA -75% |
| AngelEgg | `HuevoÁng` | Defensa: 2 / Especial: / EXP +10% |
| RedEyes | `OjosRojo` | Defensa: 2 / Especial: / Sin sueño |
| DarkLens | `LntOscur` | Defensa: 2 / Especial: / Sin parálisis |
| MageBead | `CntMago` | Defensa: 2 / Especial: / Sin confusión |
| AntiPosn | `AntVen` | Defensa: 2 / Especial: / Sin veneno |
| SmithBnd | `BndHerr` | Defensa: 2 / Especial: / Sin desgaste |
| HeijiBnd | `BndHeiji` | Defensa: 2 / Especial: / Tiro penetrante |
| GodsBrth | `AlntDiv` | Defensa: 2 / Especial: / Sin alterac. |

### 8.2 Consumibles, orbes, llaves, mapas y encargos (`134`–`364`)
| Inglés | Etiqueta (8 car.) | Descripción en juego |
| --- | --- | --- |
| Herb | `Hierba` | Recupera 25 PS |
| Extract | `Extracto` | Recupera 100 PS |
| SuperHrb | `SúpHierb` | Recupera todos / los PS |
| Tonic | `Tónico` | Recupera 20 PA |
| LipotanA | `LipotanA` | Recupera 50 PA |
| HenklMed | `MedHenkl` | Recupera todos / los PA |
| Elixir | `Elixir` | Recupera 50 PS / y 50 PA |
| DrgnPill | `PíldDrag` | Recupera todos / los PS y PA |
| Decoy1 | `Señuelo1` | Al equipar, / revive una vez / con pocos PS |
| Decoy2 | `Señuelo2` | Al equipar, / revive al máx. / una vez |
| Salts | `Sales` | Despierta a un / aliado dormido |
| Antidote | `Antídoto` | Cura el veneno / de un aliado |
| ToadOil | `AcSapo` | Cura parálisis / de un aliado |
| CoolHerb | `HrbFresc` | Cura confusión / de un aliado |
| Panacea | `Panacea` | Cura todos los / estados |
| Stone | `Piedra` | Lanza para / causar daño |
| DeathStn | `PiedMuer` | Atraviesa muros / y enemigos, / causando daño |
| HandBomb | `BombMano` | Daña a todo / enemigo en la / sala |
| SleepBmb | `BmbSueño` | Lanza para / dormir rivales |
| StunGrnd | `GranAtur` | Lanza para / paralizar |
| SlowStne | `PiedLent` | Lanza para / ralentizar |
| LifeUp | `MásVida` | PS máx. +5 |
| AuraUp | `MásAura` | PA máx. +10 |
| MuscleUp | `MásFuerz` | FUE +5 |
| BrainUp | `MásSabid` | CON +5 |
| BoostUp | `MásÁgil` | AGI +5 |
| GuardUp | `MásDef.` | DES +5 |
| HardCoat | `CapDura` | Mejora el arma / del usuario |
| YggFruit | `FrutYgg.` | Sube de nivel |
| SatelEye | `OjoSatél` | Muestra el mapa / de este piso |
| TrapScan | `DetTramp` | Muestra trampas / de este piso |
| ItemScan | `DetObjet` | Muestra objetos / de este piso |
| FoeScan | `DetEnem.` | Muestra rivales / de este piso |
| Warper | `Teletr.` | Escapa de la / mazmorra |
| Recorder | `Grabador` | Permite guardar / al cambiar de / piso |
| WindBomb | `BmbVient` | Lanza lejos a / una unidad |
| WarpOrb | `OrbeTele` | Intercambia / posiciones |
| Hatchet | `Hacha` | Puede talar / árboles |
| BlastWav | `OndaExp.` | Daña 3 hexág. / en línea recta |
| AirField | `CampAire` | Anula el daño / por 5 turnos |
| NPScroll | `PergPN` | Ganas 50 PN |
| WarpStne | `PiedTele` | Lanza para ir / a otro sitio / del piso |
| Pickaxe | `Pico` | Rompe rocas y / hielo |
| Tonkin | `Tonkín` | Objeto de nivel: / Caña de bambú |
| GlassFbr | `FibVidr.` | Objeto de nivel: / Caña de mosca |
| Carbon | `Carbono` | Objeto de nivel: / Caña de vidrio |
| Reel | `Carrete` | Objeto de nivel: / Caña de carbono |
| IronOre | `MinHierr` | Sube GarraHier, / Chukara, Ninjato / y Katana |
| KlausStl | `AceroKls` | Objeto de nivel: / Garra de acero |
| OniClaw | `GarrOni` | Objeto de nivel: / Garra de roca |
| CutOrb | `OrbeFilo` | Objeto de nivel: / Lamento Oni |
| IronSand | `ArenHier` | Mejora Bokken y / Cuchillo |
| MeteorIr | `HierMet.` | Objeto de nivel: / Yatagán |
| TwinOrb | `OrbeGem.` | Objeto de nivel: / Kindjal |
| Titanium | `Titanio` | Objeto de nivel: / Daga de mano |
| BoltStne | `PiedRayo` | Sube BistTitán y / Nudillo de metal |
| RedOrb | `OrbeRojo` | Objeto de nivel: / Filo aturdidor |
| PurplEye | `OjoPúrp.` | Objeto de nivel: / Bastón |
| GreenHrt | `CorazVrd` | Objeto de nivel: / Vara invocad. |
| DevilSol | `AlmDiab.` | Objeto de nivel: / Bastón druida |
| DragnOrb | `OrbeDrag` | Objeto de nivel: / Vara Amon |
| DummyCrd | `CartSeñ.` | Objeto de nivel: / Cartas |
| HexPowdr | `PolvEmbr` | Objeto de nivel: / Carta engaño |
| DarkFire | `FuegOsc.` | Objeto de nivel: / Tarot |
| WindOrb | `OrbeVien` | Objeto de nivel: / Juez infernal |
| SteelStn | `PiedAcer` | Sube Nudillos, / ColmHier y / Sashimi |
| DremCrwn | `CorSueño` | Objeto de nivel: / Puño de acero |
| GarmHand | `ManoGarm` | Objeto de nivel: / Puño trueno |
| BlastRck | `RocaExp.` | Objeto de nivel: / Cachiporra |
| PureSeal | `SellPuro` | Objeto de nivel: / Guante bomba |
| FlameStn | `PiedLlam` | Objeto de nivel: / Guantelete sello |
| PhnixOrb | `OrbeFén.` | Objeto de nivel: / Guante Ex |
| WolfFang | `ColmLobo` | Objeto de nivel: / Colmillo acero |
| TigerEye | `OjoTigre` | Objeto de nivel: / Colmillo blanco |
| DragnFng | `ColmDrag` | Objeto de nivel: / Colmillo tigre |
| FireStl | `AceroFue` | Sube Kotetsu y / Cuchillo soba |
| RakshStl | `AcRaksh.` | Objeto de nivel: / Shiranui |
| TrueIron | `HierReal` | Sube Asura y / Masamune |
| MillTree | `ÁrbMilen` | Objeto de nivel: / Arco corto |
| SteelStr | `CuerAcer` | Objeto de nivel: / Arco largo |
| AirBurst | `RáfagAir` | Objeto de nivel: / Ballesta |
| WindIdol | `ÍdoloVie` | Objeto de nivel: / Arco aéreo |
| SheetMtl | `LámMetal` | Objeto de nivel: / Látigo |
| FlareStn | `PiedBeng` | Objeto de nivel: / Látigo cadena |
| BioChip | `Biochip` | Objeto de nivel: / Látigo fuego |
| DHM-666 | `DHM-666` | Objeto de nivel: / Tentáculo |
| A-Plate | `Placa-A` | Objeto de nivel: / Avispón |
| B-Plate | `Placa-B` | Objeto de nivel: / Abeja filo |
| S-Plate | `Placa-S` | Objeto de nivel: / Abeja asesina |
| O-Plate | `Placa-O` | Objeto de nivel: / Abeja ancestral |
| Whetston | `Afilador` | Objeto de nivel: / Cuch. verdura |
| Diamond | `Diamante` | Objeto de nivel: / Cuch. multiuso |
| IceSteel | `AceroHie` | Objeto de nivel: / Tachi |
| AsuraStl | `AceroAsu` | Objeto de nivel: / Kikuichimonji |
| Letter1 | `Carta 1` | Una carta con / información. |
| Letter2 | `Carta 2` | Una carta con / información. |
| Letter3 | `Carta 3` | Una carta con / información. |
| FireDrgn | `DragFueg` | Carta para el / juego de cartas. |
| DarkBlow | `GolpOsc.` | Carta para el / juego de cartas. |
| AngelSng | `CantÁng.` | Carta para el / juego de cartas. |
| GoldSwrd | `EspadOro` | Carta para el / juego de cartas. |
| ChaosHrn | `CuerCaos` | Carta para el / juego de cartas. |
| HarmnySd | `SemArmon` | Objeto pedido / por Melody. |
| BlueKey | `LlaveAz.` | Llave azul. |
| RedKey | `LlaveRj.` | Llave roja. |
| PurplKey | `LlaveMrd` | Llave morada. |
| GreenKey | `LlaveVrd` | Llave verde. |
| YellwKey | `LlaveAm.` | Llave amarilla. |
| WhiteKey | `LlaveBl.` | Llave blanca. |
| BlackKey | `LlaveNg.` | Llave negra. |
| SailCrst | `EmblMar.` | Objeto pedido / por el Capitán. |
| GarugaWg | `AlaGarug` | Objeto pedido / por Neon. |
| CyclaBud | `BrotCícl` | Objeto pedido / por Neon. |
| CrocFang | `ColmCoc.` | Objeto pedido / por Neon. |
| MeriTail | `ColaMeri` | Objeto pedido / por Neon. |
| HippoEar | `OrejHip.` | Objeto pedido / por Neon. |
| ToppoiWk | `MechaTop` | Objeto pedido / por Neon. |
| KarupLeg | `PataKaru` | Objeto pedido / por Neon. |
| TreekBr | `RamaTree` | Objeto pedido / por Neon. |
| GongorEy | `OjoGong.` | Objeto pedido / por Neon. |
| Kumoidri | `Kumoidr.` | Objeto pedido / por Basho. |
| FactMap | `MapaFáb.` | Mapa de Fábrica / de Kleido. |
| BugMap | `MapaRuín` | Mapa de Ruinas / de Bug. |
| SnowMap | `MapaNiev` | Mapa de Nieves / de Shirono. |
| TimuMap | `MapaTimu` | Mapa de Cueva / de Timu. |
| BarbNedl | `Espina` | Encargo de Las / Mil Orejas. |
| RedHerb | `HrbRoja` | Encargo de Las / Mil Orejas. |
| Icicle | `Carámb.` | Encargo de Las / Mil Orejas. |
| Emblem | `Emblema` | Encargo de Las / Mil Orejas. |
| GretStmp | `SellGran` | Encargo de Las / Mil Orejas. |
| GrnLiqid | `LíqVerde` | Encargo de Las / Mil Orejas. |
| RbowThrd | `HiloArco` | Encargo de Las / Mil Orejas. |
| StlthFrg | `RanaSig.` | Encargo de Las / Mil Orejas. |
| BrnzHorn | `CuerBrnc` | Encargo de Las / Mil Orejas. |
| BlackFtr | `PlumNegr` | Encargo de Las / Mil Orejas. |
| FrostPaw | `ZarpHiel` | Encargo de Las / Mil Orejas. |
| BloodBlb | `BulbSang` | Encargo de Las / Mil Orejas. |
| AkaneStm | `TallAkan` | Encargo de Las / Mil Orejas. |
| Parrot | `Loro` | Encargo de Las / Mil Orejas. |
| TailBarb | `AguijCol` | Encargo de Las / Mil Orejas. |
| SlvrTail | `ColaPlat` | Encargo de Las / Mil Orejas. |
| DinoHide | `PielDino` | Encargo de Las / Mil Orejas. |
| KillDoll | `Muñeco` | Encargo de Las / Mil Orejas. |
| FireCrys | `CrisFueg` | Encargo de Las / Mil Orejas. |
| Hound | `Sabueso` | Encargo de Las / Mil Orejas. |
| Gem | `Gema` | Encargo de Las / Mil Orejas. |
| TarSlime | `LimoAlq.` | Encargo de Las / Mil Orejas. |
| SaltBarb | `EspiSal` | Encargo de Las / Mil Orejas. |
| BasilFrg | `RanaBas.` | Encargo de Las / Mil Orejas. |
| Document | `Docum.` | Encargo de Las / Mil Orejas. |
| FrndLetr | `CartAmig` | Encargo de Las / Mil Orejas. |
| Armor | `Armadura` | Encargo de Las / Mil Orejas. |
| GinkgoLf | `HojaGink` | Encargo de Las / Mil Orejas. |
| DarkClay | `ArcilOsc` | Encargo de Las / Mil Orejas. |
| YelowWlf | `LoboAm.` | Encargo de Las / Mil Orejas. |
| BlackStp | `SellNegr` | Encargo de Las / Mil Orejas. |
| AmbrCact | `CactÁmb.` | Encargo de Las / Mil Orejas. |
| MillWood | `MadMilen` | Encargo de Las / Mil Orejas. |
| SleepIvy | `HiedSueñ` | Encargo de Las / Mil Orejas. |
| PoisnIvy | `HiedVen.` | Encargo de Las / Mil Orejas. |
| Violet | `Violeta` | Encargo de Las / Mil Orejas. |
| RockWorm | `GusaRoca` | Encargo de Las / Mil Orejas. |
| FlameRck | `RocaLlam` | Encargo de Las / Mil Orejas. |
| IcePilar | `PilarHie` | Encargo de Las / Mil Orejas. |
| SoftBetl | `EscSuave` | Encargo de Las / Mil Orejas. |
| Relic | `Reliquia` | Encargo de Las / Mil Orejas. |
| WhitBetl | `EscBlnco` | Encargo de Las / Mil Orejas. |
| EmpParrt | `LoroEmp.` | Encargo de Las / Mil Orejas. |
| Raven | `Cuervo` | Encargo de Las / Mil Orejas. |
| ThndrBrd | `AveTruen` | Encargo de Las / Mil Orejas. |
| UltrStmp | `SellUltr` | Encargo de Las / Mil Orejas. |
| KillStmp | `SellAses` | Encargo de Las / Mil Orejas. |
| Kiriko1 | `Kiriko 1` | Encargo de Las / Mil Orejas. |
| Kiriko2 | `Kiriko 2` | Encargo de Las / Mil Orejas. |
| Kiriko3 | `Kiriko 3` | Encargo de Las / Mil Orejas. |
| HornBug | `EscCuern` | Encargo de Las / Mil Orejas. |
| GreenStn | `PiedVerd` | Encargo de Las / Mil Orejas. |
| SpeedRat | `RataVel.` | Encargo de Las / Mil Orejas. |
| TastyLzd | `Lagartij` | Encargo de Las / Mil Orejas. |
| ToroChan | `ToroChan` | Encargo de Las / Mil Orejas. |
| DragnWtr | `AguaDrag` | Encargo de Las / Mil Orejas. |
| GelCube | `CuboGel.` | Encargo de Las / Mil Orejas. |

## 9. Lista explícita de formas a evitar

| Evitar | Usar en su lugar | Motivo |
| --- | --- | --- |
| Tener Island / Isla Tener | `Greed Island` | Título propio oficial |
| Vínculo de herrero (`SmithBnd`) | `Banda de herrero` (`BndHerr`) | Es una muñequera/banda de equipo (`Sin desgaste`), no un vínculo social |
| Lente oscura (`DarkLens`) | `Lente oscuro` (`LntOscur`) | Español latino neutro usa el masculino `el lente` |
| `alhajas` en menú | `Accesorios` (`joyería` solo en encargos) | Coherencia de interfaz RPG |
| `PM` / `MP` | `PA` (Aura) / `PN` (Nen) / `PS` (Salud) | Sistema oficial de puntos del juego |
| `vosotros`, *voseo* (`tenés`, `podés`, `sos`) | `tú` / `usted` / `ustedes` | Español latinoamericano neutro |
| Signos faltantes o sin tilde | `¿...?`, `¡...!`, `ÁÉÍÓÚÜÑáéíóúüñ` | Fuente 2bpp ya soporta los 16 glifos completos |

## 10. Términos fuera de alcance (arcos posteriores del manga, ausentes en PS1 2000)

Este juego de octubre de 2000 antecede a los arcos de Greed Island del manga (2001+) y posteriores. Los siguientes términos tienen **0 apariciones** en `SLPM_866.51` y `FILE.ARC` (no deben aparecer inventados en el guion): `Biscuit Krueger`, `Razor` (GM), `Genthru`, `Abengane`, `Goreinu`, `Tsezguerra`, `Battera`, `Jajanken`, `Skill Hunter`, `Lightning Palm`, `Guardias Reales`, `Zodiaco`, `Continente Oscuro`, `Binder`/`Gain` (sistema de cartas del manga posterior).

Última actualización: 2026-12-06 (Edición completa sincronizada con Batches 01–05).
