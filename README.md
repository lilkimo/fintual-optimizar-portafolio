## Uso

La API está publicada en https://fintual-optimizar-portafolio.fastapicloud.dev ([docs](https://fintual-optimizar-portafolio.fastapicloud.dev/docs)).

Se consideró que siempre se entregarán los archivos en el formato correcto, por lo que no hay validación de la estructura del csv.

```bash
curl -X POST https://fintual-optimizar-portafolio.fastapicloud.dev/optimize-portfolio \
  -F "file=@returns.csv" \
  -F "risk_level=1.0" \
  -F "max_weight=0.15"
```

Para correrla en local:

```bash
pip install -r requirements.txt
fastapi dev
```

## Qué método usé y por qué

Maximicé el retorno con un límite de CVaR al 95% (Rockafellar-Uryasev). Como `risk_level` es un riesgo máximo, me pareció más lógico aprovecharlo que minimizar la varianza y dejar parte sin usar.

El límite es relativo a 1/N: con `risk_level=1.0` la cartera puede tener hasta el mismo CVaR que la equiponderada.

Lo que menos me convence es usar la media histórica, porque dos años es muy poco y a los datos parecen faltarles los dividendos. `max_weight` ayuda a que ese error no pese tanto.
