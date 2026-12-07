# Cotejo con DeepL en v1.0.10

El XLIFF de DeepL en español de España contiene las 5,582 entradas del parche inglés v1.1. Se verificaron el identificador y el texto inglés exacto de cada unidad. El [XLIFF recibido](https://drive.google.com/file/d/1LOEB0EF6r6rOM0xfJ4AJ88R3al1qISPh/view?usp=drivesdk) está en la carpeta de Drive del proyecto.

El [comparador](../tools/compare_deepl.py) genera `analysis/DEEPL_COMPARISON.jsonl` con el inglés, nuestra versión, la propuesta de DeepL y los resultados del validador por entrada. En el cotejo con v1.0.9, 889 entradas coincidían al normalizar espacios y saltos de línea, 4,693 diferían y 3,152 propuestas de DeepL tenían al menos un error según el validador. El cotejo de texto completo se complementó con una revisión editorial dirigida por escenas y grupos de frases.

- En la taberna, el empleado avisa que no hay nadie que pueda acompañar al jugador. La versión anterior daba a entender que buscaban a alguien para llevarlo.
- En el prólogo, «Nunca pensé que acabaría rastreando el Nen desde fuera del juego» recupera el contraste entre lo que esperaba Shim y lo que terminó haciendo.
- En 45 descripciones de objetos, «Mejora para» indica la función del objeto con los nombres de equipo del glosario.
- Algunas propuestas de DeepL excedían el ancho admitido, empleaban formas de vosotros o cambiaban marcadores como `<PLAYER>` por `<JUGADOR>`. El validador y el glosario orientaron las adaptaciones al español latinoamericano.
