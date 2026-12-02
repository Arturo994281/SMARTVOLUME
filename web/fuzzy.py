"""Sistema de logica difusa Mamdani (scikit-fuzzy) para SMARTVOLUME.

Entradas (escala 0-10): fatiga muscular y recuperacion muscular.
Salida: series semanales por grupo muscular (4-20).
Mamdani: AND = minimo, agregacion = maximo, desdifusificacion = centroide
(son los valores por defecto de scikit-fuzzy).
"""
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

SERIES_MIN = 4
SERIES_MAX = 20

# Variables
fatiga = ctrl.Antecedent(np.arange(0, 10.1, 0.5), 'fatiga')
recuperacion = ctrl.Antecedent(np.arange(0, 10.1, 0.5), 'recuperacion')
series = ctrl.Consequent(np.arange(SERIES_MIN, SERIES_MAX + 0.1, 0.5), 'series')

# Funciones de pertenencia
for variable in (fatiga, recuperacion):
    variable['baja'] = fuzz.trimf(variable.universe, [0, 0, 5])
    variable['media'] = fuzz.trimf(variable.universe, [2.5, 5, 7.5])
    variable['alta'] = fuzz.trimf(variable.universe, [5, 10, 10])

series['pocas'] = fuzz.trimf(series.universe, [4, 4, 10])
series['moderadas'] = fuzz.trimf(series.universe, [7.5, 11.5, 15.5])
series['muchas'] = fuzz.trimf(series.universe, [13, 20, 20])

# Reglas: (fatiga, recuperacion, resultado). Las reglas 1 a 8 son las del
# documento. La regla 9 (baja, baja) NO esta en el documento: se agrego para
# que el sistema siempre tenga una respuesta.
TABLA_REGLAS = [
    ('baja', 'alta', 'muchas'),
    ('baja', 'media', 'moderadas'),
    ('media', 'alta', 'moderadas'),
    ('media', 'media', 'moderadas'),
    ('media', 'baja', 'pocas'),
    ('alta', 'baja', 'pocas'),
    ('alta', 'media', 'pocas'),
    ('alta', 'alta', 'moderadas'),
    ('baja', 'baja', 'moderadas'),
]

reglas = [ctrl.Rule(fatiga[f] & recuperacion[r], series[s]) for f, r, s in TABLA_REGLAS]

sistema = ctrl.ControlSystem(reglas)

FRASES = {'pocas': 'pocas series', 'moderadas': 'series moderadas', 'muchas': 'muchas series'}


def evaluar(fat, rec):
    sim = ctrl.ControlSystemSimulation(sistema)
    sim.input['fatiga'] = fat
    sim.input['recuperacion'] = rec
    sim.compute()
    valor = sim.output['series']

    grados = {
        t: float(fuzz.interp_membership(series.universe, series[t].mf, valor))
        for t in series.terms
    }
    etiqueta = max(grados, key=grados.get)
    return valor, etiqueta, grados


def _pertenencia(antecedente, valor):
    return {
        t: float(fuzz.interp_membership(antecedente.universe, antecedente[t].mf, valor))
        for t in antecedente.terms
    }


def recomendar(fat, rec):
    """Devuelve (series, categoria, explicacion) para usar en las vistas."""
    valor, etiqueta, _ = evaluar(fat, rec)
    total = max(SERIES_MIN, min(SERIES_MAX, int(round(valor))))
    return total, etiqueta.capitalize(), _explicar(fat, rec, total, etiqueta)


def _explicar(fat, rec, total, etiqueta):
    gf = _pertenencia(fatiga, fat)
    gr = _pertenencia(recuperacion, rec)

    def niveles(d):
        activos = sorted(((n, v) for n, v in d.items() if v > 0), key=lambda t: -t[1])
        return ', '.join('%s (%d%%)' % (n, round(v * 100)) for n, v in activos)

    disparadas = []
    for i, (f, r, s) in enumerate(TABLA_REGLAS, start=1):
        fuerza = min(gf[f], gr[r])
        if fuerza > 0:
            disparadas.append((i, f, r, s, fuerza))
    disparadas.sort(key=lambda t: -t[4])

    lineas = [
        'Fatiga %s/10: %s.' % (fat, niveles(gf)),
        'Recuperaci\u00f3n %s/10: %s.' % (rec, niveles(gr)),
        'Reglas activadas:',
    ]
    for i, f, r, s, fuerza in disparadas:
        lineas.append('- Regla %d: fatiga %s y recuperaci\u00f3n %s \u2192 %s (%d%%).'
                      % (i, f, r, FRASES[s], round(fuerza * 100)))
    lineas.append('Se combinaron las reglas con el m\u00e9todo Mamdani y el resultado '
                  '(centroide) fue de %d series semanales, es decir, %s.' % (total, FRASES[etiqueta]))
    return '\n'.join(lineas)


if __name__ == '__main__':
    casos = [(2, 9), (5, 5), (8, 2), (9, 9)]
    for fat, rec in casos:
        valor, etiqueta, grados = evaluar(fat, rec)
        detalle = ', '.join('%s %d%%' % (t, round(g * 100)) for t, g in grados.items() if g > 0)
        print('Fatiga %s, recuperacion %s -> %.1f series | %s (%s)'
              % (fat, rec, valor, etiqueta.upper(), detalle))
