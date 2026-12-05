# Pronóstico del tipo de cambio FIX con regresión lineal

## Objetivo

Predecir el tipo de cambio FIX (pesos por dólar) del día siguiente a partir de sus valores de los días anteriores, y comprobar si una regresión lineal mejora a una línea base que simplemente repite el último valor conocido.

## Datos

| | |
|---|---|
| Fuente | API del Sistema de Información Económica (SIE) de Banxico |
| Serie | **SF43718**: tipo de cambio para solventar obligaciones denominadas en moneda extranjera, fecha de determinación (FIX) |
| Unidad | Pesos mexicanos por dólar estadounidense |
| Periodo descargado | 12/11/1991 – 30/11/2026 (días hábiles) |
| Registros | 8,809 |
| Valores nulos o inválidos | 0 fechas, 0 valores |
| Mínimo / máximo | 3.0606 / 25.1185 (24/03/2020) |

## Cómo reproducirlo

Requiere Python 3 y un token del SIE de Banxico. El token es gratuito y se solicita en <https://www.banxico.org.mx/SieAPIRest/service/v1/token>.

```bash
# 1. Crear y activar el entorno virtual
python -m venv venv
source venv/bin/activate          # en fish: source venv/bin/activate.fish

# 2. Instalar dependencias
python -m pip install -r requirements.txt

# 3. Guardar el token en un archivo .env en la raíz del proyecto
echo "BANXICO_TOKEN=tu_token_aqui" > .env

# 4. Ejecutar el flujo en orden
python src/descargar.py   # descarga la serie a data/raw/
python src/explorar.py    # limpia, resume, guarda data/processed/ y la gráfica
python src/modelos.py     # crea rezagos, divide, entrena y evalúa
```

El archivo `.env` y las carpetas `data/raw/`, `data/processed/` y `venv/` están en `.gitignore`. El token nunca se sube al repositorio, y los datos se regeneran con los scripts.

## Estructura

```
src/
├── config.py      Lee BANXICO_TOKEN desde el archivo .env
├── descargar.py   Descarga la serie SF43718 de la API y guarda el JSON crudo
├── explorar.py    Convierte tipos, revisa nulos, guarda el CSV limpio y grafica
├── dividir.py     Filtra desde 1996, crea rezagos y divide 80/20 en orden cronológico
└── modelos.py     Línea base, regresión lineal y evaluación con MAE y MSE
reports/figures/   Gráficas generadas
```

## Procedimiento

### 1. Exploración

Las fechas llegan como texto con formato `dd/mm/aaaa` y los valores también como texto. Se convirtieron con un formato explícito (`%d/%m/%Y`). Sin él, pandas interpreta las fechas como mes/día y cambia o pierde más de la mitad de ellas sin dar ningún error. Después de la conversión no quedó ningún valor nulo.

![Tipo de cambio FIX, 1991–2026](reports/figures/analisis_cambio_dolar.png)

En la gráfica se observa lo siguiente:

- **Hasta diciembre de 1994** el valor casi no se mueve: el peso operaba dentro de una banda controlada por Banxico.
- **En diciembre de 1994** hay un salto brusco de ≈3.4 a ≈7 pesos. Es la devaluación (el "Error de diciembre") y el paso a un régimen de libre flotación.
- **A partir de 1995** la serie sube y baja de forma irregular. Destacan los picos de **2008** (crisis financiera global) y **2020** (pandemia de COVID-19, máximo histórico de 25.12).

### 2. Selección del periodo: desde 1996

Antes y después de 1994 la serie sigue reglas distintas, es decir, hay un **cambio de régimen**. Los datos de la banda controlada le enseñarían al modelo que "el peso casi no se mueve", algo que hoy es falso. También se excluyó 1995, porque es la transición inmediata a la devaluación y no un comportamiento representativo del régimen de flotación.

Resultado: 7,776 registros, del 02/01/1996 al 30/11/2026.

### 3. Variables: rezagos

Para cada día se crearon 5 columnas con el valor de los 5 días hábiles anteriores (`rezago_1` … `rezago_5`), que son las variables de entrada del modelo. Los rezagos se crearon **antes** de dividir los datos, para que el primer día de test conserve el valor del día anterior, igual que en un uso real. Se eliminaron las 5 primeras filas, porque no tienen historia suficiente. Quedan 7,771 registros.

### 4. División train/test cronológica

| Conjunto | Periodo | Registros |
|---|---|---|
| Train (80 %) | 09/01/1996 – 23/09/2020 | 6,216 |
| Test (20 %) | 24/09/2020 – 30/11/2026 | 1,555 |

La división se hizo por posición en el tiempo y **no al azar**. El tipo de cambio de un día se parece mucho al del día anterior (autocorrelación). Con una división aleatoria, cada día de test tendría a sus vecinos, anterior y posterior, en train: el modelo estaría "rellenando huecos" con información del futuro (*data leakage*) y las métricas saldrían engañosamente buenas. La división cronológica reproduce la situación real: aprender del pasado y predecir un futuro que no se ha visto.

### 5. Modelos

**Línea base (modelo ingenuo o de persistencia):** el valor de hoy es igual al de ayer.

ŷₜ = yₜ₋₁

No se entrena. Es la referencia mínima que cualquier modelo debe superar.

**Regresión lineal** con 5 rezagos, entrenada solo con train:

ŷₜ = b₀ + b₁·yₜ₋₁ + b₂·yₜ₋₂ + b₃·yₜ₋₃ + b₄·yₜ₋₄ + b₅·yₜ₋₅

Coeficientes aprendidos:

| b₀ | b₁ | b₂ | b₃ | b₄ | b₅ |
|---|---|---|---|---|---|
| 0.0028 | 1.0534 | −0.0533 | −0.0065 | −0.0199 | 0.0263 |

b₁ ≈ 1 y el resto ≈ 0: la regresión aprendió por sí sola una fórmula casi idéntica a la línea base.

## Resultados

Evaluación sobre el conjunto de test (1,555 días):

| Modelo | MAE (pesos) | MSE (pesos²) |
|---|---|---|
| **Línea base** | **0.092675** | **0.016144** |
| Regresión lineal | 0.092887 | 0.016167 |

- **MAE** (error absoluto medio): cuánto se equivoca el modelo en un día típico, en pesos.
- **MSE** (error cuadrático medio): castiga más los errores grandes. Es la cantidad que la regresión minimiza al entrenar.

La línea base gana en las dos métricas, aunque la diferencia es mínima: alrededor de 0.02 centavos, un 0.2 %.

## Conclusiones

- Si se predice que el FIX de mañana será igual al de hoy, el error promedio es de **unos 9.3 centavos**.
- Una regresión lineal con los 5 días anteriores **no mejora** ese pronóstico. La hipótesis inicial era que la regresión le ganaría con claridad a la línea base, y no se cumplió.
- Las razones probables son dos:
  1. El tipo de cambio se comporta aproximadamente como una **caminata aleatoria**: los cambios diarios son casi impredecibles a partir de los valores pasados. Si los últimos días permitieran anticipar el siguiente movimiento, los participantes del mercado lo aprovecharían y el patrón desaparecería.
  2. Los coeficientes distintos de b₁ reflejan **ruido** del periodo 1996–2020 que no se repite en 2020–2026. Por eso desviarse de "hoy = ayer" empeora ligeramente la predicción en lugar de mejorarla.

## Limitaciones

- **El periodo de test no incluye crisis.** El pico del COVID (marzo de 2020) quedó en train, y en test el mayor salto diario es la mitad del mayor salto de train. En un periodo de crisis los errores de ambos modelos serían probablemente mayores que los reportados.
- **El modelo solo usa valores pasados del propio FIX.** No considera tasas de interés, inflación, noticias ni otras variables, así que no puede anticipar choques externos.
- **La regresión lineal solo captura relaciones lineales** entre los rezagos y el valor del día.
- Se evaluó con una sola división train/test. Otra fecha de corte daría métricas distintas.
