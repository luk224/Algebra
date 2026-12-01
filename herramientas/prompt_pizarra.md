# Reescribir ejercicios «paso a paso, como en la pizarra» (bloque de tema X.Y)

Tema asignado: **X.Y** (`datos/X_Y/ejercicios.yaml`). Proyecto: `/home/luk/UNED/ALGEBRA/claude`. Español. Python: `~/venv/bin/python`.

## Qué pide el usuario
Las soluciones deben estar resueltas **sin saltar un solo paso, como si se resolviese en el examen escribiendo todas las operaciones**, con alguna explicación breve para entenderlo y estudiarlo. Modelo: `ex-feb20b-5` en `datos/5_1/ejercicios.yaml` y los parches de ese estilo (ver `herramientas/ver_ejercicios.py datos/5_1/ejercicios.yaml ex-feb20b-5 ex-sep19a-5 ex-ene22a-pb`... el último está en 5_2). Cada paso = frase corta de qué se hace y por qué + cálculo en `$$…$$` aparte + frase de conclusión.

## Qué reescribir
- Todo ejercicio `clase: examen`: reescribe el bloque `redaccion` (lista de pasos).
- Ejercicios `libro` y `propio`: reescribe el bloque `pasos` solo si salta pasos. Si ya es completo, déjalo.
- Ver el estado con: `~/venv/bin/python herramientas/ver_ejercicios.py datos/X_Y/ejercicios.yaml [ids…]` (muestra enunciado, redaccion/comentarios/pasos).

## Qué significa «sin saltar pasos»
- Gauss/Gauss-Jordan: escribe **cada matriz intermedia** con la operación elemental encima de `\sim` (matriz ampliada con barra: `\left(\begin{array}{ccc|c}…\end{array}\right)`), y la sustitución hacia atrás ecuación a ecuación.
- Determinantes: indica el desarrollo (fila/columna, signos, menores) o los pasos de Sarrus/Gauss.
- Productos de matrices: muestra la entrada a entrada (fila·columna) cuando no sea trivial.
- Polinomio característico: la expansión, factorización y raíces; subespacios propios: sistema, matriz escalonada, base.
- Gram-Schmidt, proyecciones, integrales (primitiva evaluada en los límites), formas cuadráticas (completar cuadrados/Sylvester con cada menor), cónicas/cuádricas (invariantes con su cálculo): cada cálculo visible.
- Una conclusión explícita al final (resultado en negrita o `\boxed`).
- **Notación sin colisiones:** si una letra se usa para dos cosas dentro del mismo ejercicio (p. ej. parámetros α,β de unas ecuaciones y coeficientes α,β de una combinación), cambia una (subíndice α₁ o letras distintas) y di brevemente por qué.
- Prefiere el método «de manual/pizarra» (el que enseña U o el curso) como vía principal; atajos y otras vías van a `comentarios` (sin borrarlos).
- Nada de digresiones en `redaccion`; los controles/comprobaciones extra van a `comentarios`.

## Reglas duras
- **No cambies ningún resultado**: recalcula con sympy cada cálculo que escribas (`~/venv/bin/python`) y si encuentras un error en el contenido actual, escribe lo correcto (regla 8 bis de CLAUDE.md: sin mencionar erratas ni comparar fuentes).
- No borres ejercicios ni cambies `id`; el nº de registros no baja. No toques `plan`, `receta`, `error`, `pista`, `enunciado` salvo error real.
- Todo texto en YAML va en bloques literales; usa cadenas `r'''…'''` en Python (los `\b`, `\t`, `\f` de LaTeX se rompen sin raw).
- Matrices ampliadas con línea divisoria (regla 13). Las matrices con `\\` (filas) dentro de r'''…'''.
- No ejecutes `datos_tema.py extraer` ni `plantilla`. **No hagas commit ni push** (lo hace quien te llama).

## Cómo aplicar los cambios (no edites el YAML a mano)
Escribe un parche Python en el directorio de scratchpad que te den (o `/tmp/claude-1000/…/scratchpad`), con diccionarios:
```python
R={'id-ejercicio-examen':[r'''<p>…</p>$$…$$''', r'''…'''], …}   # redaccion
C={'id':[…]}                                                   # comentarios (opcional, si reubicas contenido)
P={'id':[…]}                                                   # pasos de libro/propio
```
y aplícalo: `~/venv/bin/python herramientas/aplica_redaccion.py X_Y parche.py`. Luego:
```
~/venv/bin/python herramientas/datos_tema.py validar X.Y     # 0 errores
~/venv/bin/python herramientas/datos_tema.py construir X.Y
```
Informa al final: nº de ejercicios reescritos (por clase), cuáles dejaste sin tocar y por qué, y cualquier duda o error de contenido detectado.
