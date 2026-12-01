"""Construye el índice del buscador global: `assets/busqueda_indice.js` (se carga con <script>, así que también funciona desde file://).

  python herramientas/construir_busqueda.py

Lee todas las páginas de `temas/` (y glosario, chuletas, notación) y guarda una entrada por tema, apartado (h2/h3), caja (definición, ley, ejemplo, truco…) y
ejercicio. Cada entrada: [tipo, tema, url, título, texto corto, fórmulas]. El navegador normaliza y busca (assets/busqueda.js).
"""
import html
import json
import pathlib
import re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / 'assets' / 'busqueda_indice.js'
SIMBOLOS = {r'\mu': 'μ', r'\alpha': 'α', r'\beta': 'β', r'\gamma': 'γ', r'\theta': 'θ', r'\omega': 'ω', r'\Omega': 'Ω', r'\lambda': 'λ',
            r'\rho': 'ρ', r'\sigma': 'σ', r'\tau': 'τ', r'\phi': 'φ', r'\pi': 'π', r'\epsilon': 'ε', r'\eta': 'η', r'\Delta': 'Δ', r'\delta': 'δ',
            r'\sum': 'Σ', r'\cdot': '·', r'\times': '×', r'\le': '≤', r'\ge': '≥', r'\ne': '≠', r'\approx': '≈', r'\Rightarrow': '⇒',
            r'\rightarrow': '→', r'\to': '→', r'\infty': '∞', r'\sqrt': '√', r'\sin': 'sen', r'\cos': 'cos', r'\tan': 'tan', r'\ln': 'ln',
            r'\pm': '±', r'\vec': '', r'\text': '', r'\mathbf': '', r'\left': '', r'\right': '', r'\,': ' ', r'\;': ' ', r'\ ': ' ', r'\quad': ' '}


def limpiar_latex(s):
    """LaTeX -> texto legible aproximado (solo para mostrar y buscar)."""
    for k in sorted(SIMBOLOS, key=len, reverse=True):
        s = s.replace(k, SIMBOLOS[k])
    s = re.sub(r'([\^_])\{([^{}]*)\}', r'\1\2', s)
    s = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'(\1)/(\2)', s)
    s = re.sub(r'\\[a-zA-Z]+', '', s)
    return re.sub(r'[{}$]', '', s)


def compactar(s):
    return re.sub(r'\s+', ' ', s).strip()


def texto_plano(h):
    h = re.sub(r'<span class="(?:src|prio)[^"]*"[^>]*>.*?</span>', '', h, flags=re.S)
    return compactar(html.unescape(re.sub(r'<[^>]+>', ' ', h)))


def formulas_de(texto):
    out = []
    for m in re.finditer(r'\$\$(.+?)\$\$|\$([^$\n]{3,80})\$', texto, re.S):
        f = compactar(m.group(1) or m.group(2))
        if '=' in f or '^' in f or '\\' in f:
            out.append(limpiar_latex(f))
    return out


def indexar(ruta):
    txt = ruta.read_text(encoding='utf8')
    txt = re.sub(r'<(svg|script|style)\b.*?</\1>', '', txt, flags=re.S)
    url = ruta.relative_to(RAIZ).as_posix()
    titulo = compactar(re.sub(r'^Álgebra\s*·\s*', '', html.unescape(re.search(r'<title>(.*?)</title>', txt, re.S).group(1))))
    main = txt[txt.index('<main'):] if '<main' in txt else txt
    desc = re.search(r'<header class="hero">.*?<p>(.*?)</p>', main, re.S)
    ents = [['tema', '', url, titulo, limpiar_latex(texto_plano(desc.group(1)))[:200] if desc else '', '']]
    # apartados: texto hasta el siguiente encabezado
    heads = list(re.finditer(r'<h([23])(?: id="([^"]+)")?[^>]*>(.*?)</h\1>', main, re.S))
    # destinos: assets/resumen.js da id «bq-sN» a los h2/h3 sin id y «bq-cN» a las cajas (.box) sin id, en orden de documento
    n_head = {m.start(): i for i, m in enumerate(re.finditer(r'<h[23]\b', main))}
    n_box = {m.start(): i for i, m in enumerate(re.finditer(r'<\w+\b[^>]*\sclass="(?:[^"]*\s)?box(?:\s[^"]*)?"', main))}
    for i, m in enumerate(heads):
        t = limpiar_latex(re.sub(r'^\S{1,2}\s', '', texto_plano(m.group(3)))) if re.match(r'<span class="n">', m.group(3)) else limpiar_latex(texto_plano(m.group(3)))
        fin = heads[i + 1].start() if i + 1 < len(heads) else len(main)
        cuerpo = limpiar_latex(texto_plano(main[m.end():fin]))[:200]
        if t:
            hid = re.search(r'\sid="([^"]+)"', main[m.start():main.index('>', m.start())])
            ents.append(['sec', '', url + '#' + (hid.group(1) if hid else 'bq-s%d' % n_head[m.start()]), t, cuerpo, ''])
    # cajas
    pos_heads = [(m.start(), m.group(2)) for m in heads if m.group(1) == '2' and m.group(2)]
    def ancla_en(pos):
        a = ''
        for p, i in pos_heads:
            if p < pos:
                a = i
        return a
    for m in re.finditer(r'<div class="box (\w+)"[^>]*><span class="h">(.*?)</span>(.*?)</div>', main, re.S):
        mi = re.search(r'\sid="([^"]+)"', main[m.start():main.index('>', m.start())])
        t = limpiar_latex(texto_plano(m.group(2)))
        ents.append(['caja', m.group(1), url + '#' + (mi.group(1) if mi else 'bq-c%d' % n_box[m.start()]), t, limpiar_latex(texto_plano(m.group(3)))[:200],
                     ' '.join(formulas_de(m.group(3)))[:160]])
    # ejercicios (tarjetas article.ejer; los antiguos details.sol también)
    for m in re.finditer(r'<article class="ejer"(?: id="([^"]+)")?[^>]*>(.*?)</article>', main, re.S):
        a = m.group(1) or ancla_en(m.start())
        tit = re.search(r'<span class="tit">(.*?)</span>', m.group(2), re.S)
        enun = re.search(r'<p class="enun">(.*?)</p>', m.group(2), re.S)
        ents.append(['ej', '', url + ('#' + a if a else ''), limpiar_latex(texto_plano(tit.group(1))) if tit else '',
                     limpiar_latex(texto_plano(enun.group(1)))[:200] if enun else '', ' '.join(formulas_de(m.group(2)))[:160]])
    for m in re.finditer(r'<details class="sol"(?: id="([^"]+)")?><summary>(.*?)</summary>(.*?)</details>', main, re.S):
        a = m.group(1) or ancla_en(m.start())
        ents.append(['ej', '', url + ('#' + a if a else ''), limpiar_latex(texto_plano(m.group(2))), '', ' '.join(formulas_de(m.group(3)))[:160]])
    return titulo, ents


def generar_texto():
    temas, todo = [], []
    for ruta in sorted((RAIZ / 'temas').glob('*.html')) + [RAIZ / f for f in ('glosario.html', 'chuletas.html', 'notacion.html') if (RAIZ / f).exists()]:
        titulo, ents = indexar(ruta)
        temas.append(titulo)
        n = len(temas) - 1
        for e in ents:
            todo.append([e[0], e[1], n, e[2], e[3], e[4], e[5]])
    datos = {'v': 1, 'temas': temas, 'e': todo}
    return 'window.BUSQUEDA=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':')) + ';\n', len(todo)


def main():
    texto, n = generar_texto()
    SALIDA.write_text(texto, encoding='utf8')
    print('OK', SALIDA.relative_to(RAIZ), n, 'entradas,', SALIDA.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
