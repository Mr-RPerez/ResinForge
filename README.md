# ResinForge
Blender tools for resin 3D printing

**3D Collectors Team · v0.1.1 beta · Gratis / Free**

[Descargar complemento / Download ZIP](https://github.com/Mr-RPerez/ResinForge/raw/refs/heads/main/downloads/ResinForge-0.1.1-beta.zip) · [Kit de calibración STL](https://github.com/Mr-RPerez/ResinForge/raw/refs/heads/main/downloads/ResinForge-Calibracion.zip)

Divide una figura sólida en dos piezas con espiga y alojamiento ajustables. Conserva el original y prueba tres holguras con el kit incluido.

[Reportar un problema](https://github.com/Mr-RPerez/ResinForge/issues/new) · [Consultas de modelado e impresión por encargo](https://www.instagram.com/3d.collector/)

Plane cuts and cylindrical joints in Blender 4.3.2. Spanish UI. Extract the archive, install resin_forge.py from disk and open the Resin Forge sidebar in Object mode. Use a closed solid before hollowing. Check scale and supports before printing. Digital tests only.

## Recursos de 3D Collectors Team

- [Descargar calculadora gratuita de impresión en resina / Free resin pricing calculator](https://github.com/Mr-RPerez/ResinForge/raw/refs/heads/main/ResinForge-Calculadora.html) · Guarda el HTML y ábrelo en tu navegador. Introduce los ml del lote, el costo de la resina, tu tiempo y el margen deseado. Ejemplo con dos piezas y USD 7,60 de costo total al 20 % de margen → USD 4,75 por pieza. Funciona sin Blender.

- [Kit gratuito de 6 STL para resina](https://3dcollectors.gumroad.com/l/tuhoe?utm_source=github&utm_medium=readme&utm_campaign=primeras10) · Compara cinco holguras de 0,10 a 0,30 mm por lado. Puedes descargarlo por USD 0. No necesitas Blender.
- [Resin Forge Studio para Blender · USD 19](https://3dcollectors.gumroad.com/l/ztvxeg?utm_source=github&utm_medium=readme&utm_campaign=primeras10) · Si trabajas por encargo, usa el consumo de tu laminador para cotizar en PDF, registrar pedidos y descontar resina. Incluye Studio 0.9.1 beta y la versión experimental 0.10.0 con distribución en bandeja.

La descarga gratuita de este repositorio sigue disponible arriba. Studio se instala por separado. Las pruebas físicas siguen pendientes.

## Inicio rápido
Extrae el ZIP, instala resin_forge.py desde las preferencias de Blender y pulsa N en la vista 3D. Sigue [la guía](LEEME.txt). Prueba una copia de tu figura. Los cálculos se hacen localmente.

## Alcance
El plano atraviesa toda la figura. No identifica brazos, no comprueba todas las paredes laterales ni detecta islas. Se muestrea el material en 33 puntos por cara para exigir 1 mm detrás del alojamiento y bajo la base de la espiga. Una malla defectuosa o demasiado densa puede fallar. Revisa siempre el resultado en el laminador.

## Validación reproducible
En esta carpeta con Blender 4.3.2 ejecuta en una sesión nueva y vacía:
    
    blender -b --factory-startup --python-exit-code 1 -P verify.py

No ejecutes las pruebas en tu escena de trabajo, eliminan los objetos de la sesión de prueba. Para regenerar los cuatro STL de calibración usa kit.py en lugar de verify.py. test.py regenera las muestras A y B de 30 mm.

| Caso | 0.1 | 0.1.1 |
|---|---|---|
| Cubo, esfera inclinada, escala 1000 y corte sin espiga | 4/4 | 4/4 |
| Cabeza Suzanne remallada y anillo con cursor desplazado | 0/2 | 2/2 |
| Rechazo de plano abierto, espiga excesiva y centro vacío | 3/3 | 3/3 |
| Rechazo de fondo de solo 0,05 mm | 0/1 | 1/1 |

Se comprobó el volumen y continuidad de aristas tras exportar e importar las dos mitades en seis casos. En cuatro rechazos se comprobó que el original seguía visible y el número de objetos no cambiaba. La prueba de escala reinicia el cursor antes de cada caso en ambas versiones. Los resultados no acreditan un ajuste físico ni garantizan la impresión.

## Calibración
[Instrucciones para los cuatro STL](kit/GUIA.txt). Si pruebas el complemento, indica versión, dimensiones, resina, holgura y resultado. No adjuntes diseños privados en incidencias públicas.

Código GPL-3.0-or-later. [3D Collectors Team](https://www.instagram.com/3d.collector/)
