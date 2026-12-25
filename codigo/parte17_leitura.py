

import operator
import struct

# ---------------------------------------------------------------- acertar a recarga pela tela do jogo
# Com o menu de estrategias aberto, o jogo escreve o tempo real: "Tempo de espera T-06:41". De tempo em tempo, so com
# os atalhos ativos e o jogo em primeiro plano, uma thread copia o canto superior esquerdo da janela e procura
# esse desenho. Nada e salvo nem enviado, e nada e lido da memoria do jogo: so a imagem da tela.
#   1. acha "T-dd:dd" pela forma (letra, traco, dois numeros, dois pontos, dois numeros), em qualquer idioma;
#   2. le os numeros comparando com UI_READ_DIGITS;
#   3. descobre a estrategia pelo icone ao lado, entre as da lista; em recarga ele fica com a moldura branca;
#   4. so vale depois de duas leituras seguidas que batem com o relogio.
# Na duvida, nao muda nada: a contagem continua como estava.

UI_READ = {'on': False, 'active': False, 'names': (), 'equipped': (), 'waiting': False, 'sending': 0, 'stop': False,
           'geometry': None, 'results': queue.Queue(), 'refs': {}}
UI_READ_CELL = (10, 14)
UI_READ_ICON = 36
UI_READ_PITCH = 49.25   # medidas com a tela em 1080 linhas e 49,4 pontos do meio do T ao meio do ultimo numero
UI_READ_WIDTH = 49.4
UI_READ_TEXT = 141.0    # do comeco de 'Tempo de espera' ao T
UI_READ_LIMITS = (140, 185, 215)
UI_READ_SHORT = 20      # tempos menores que isto podem ser a chegada, nao a recarga
UI_READ_DIGITS = (
    'Jv~u%dU|?mMLa!OujJm|-rkByOQratetv$*^mkaz%{VtWHCg|kS<ApUJUu!{_n}zJz&JcTI!X7SSj)gTJUlu{_n=kFz&JcSI!X7SRLa0OJUlu{'
    '_n=tIzc)NQI!N}QSk2EiH8wL?|DH>u_@R7#eZ}*5J6N&g+1c6Qk4ZW_PkDZQes4rMTU&R8e|ThBT3K6NzW4FuepOmoTU?Hy(ENo}T3TFPT2izB'
    'gjHKxTwGgKwf=-wTUuOPTUE9GgjHKwT3uXKwf=-vT3cIPTUNIIgjQNxTwPpNwf}=vTUuOQTvoOIgjHNxTwGXCvi^ZkSzB9LdyCEfpoec+Szp8U'
    '^!V%KidI`;j-8sCo0xW4P+512jg5g@OG{g$;_mD0^0Hk@TBW0Sb8@i%o=#3sO-oBhS>(Y}PEJlvPD)bT!c<O9PE1KkaP_)UPEAQtbg%60e@aeM'
    'fx++Rxp_}ZPL%WBr*TqAOiWkO=xItxOioTrTiD1;NlQyhOif(a*o26OhlqGiTfE=Y+}qsVtyNQNczJqydU|wJQ(bg|h=_x7Qd3oa!rb27;mU7R'
    'RgtQKX=st((N|MdRaI3|UYqJ(R8vw?R8m=w?Os$<R8>qwU$W&{R8&(;iMz|%ms3<!Q%sZ0)!n6DQ&dz^TV89c{d-hWQ&Uq?OK9|yR8>_}Q&UcF'
    '@RC)LaaB%CS)BihRk!Wj&dl8LyIoarp0KjAw4`WKS5{VEg@0I9R#sM4SC8d|RaRD3R#ack-(6HzR#sJ1f&7?KQ&Uw|QeC?4VpL^lSyfSa?y*r='
    'w7g<cSgiVSQdiN{U{Z13$5K;P&(mK~obQ8ER#?x|VN<&Q>*?v~_4et4d7PY_oSW9!pl(%HSXWk9&eUR3R8vz^QdZ2#U{F+4R8&+|e0y3_OJ#qF'
    'ii(PebxTQ))7#S1)X|+sNtN55advijX-P?x-h@C%NJ&afNtE7(MovvjOHD_W<jbwHtA$cbMtQ*3+1>N;nM+GeQc_Y*Y0C6tO-)QoOiM(Q{&G!A'
    'OiWEpLyi7&N@P|=NJdMd|8YdF%A}ExvhB`PNOrm1;NaxIYD-K`WO;vodu2;aGc{Urb8}@yGc+`F((mf)<*iULS?J`Ce}k&ha4v@Ye<&?3FFQ9g'
    'iSThRJUlrvGBkwes;tV)!-F$1f%*E+x3=8>jxK}pl0Z8-Qqk}}gX(iAF)uTv{zrrBbt*J5G@|}TgY|nQE-N#x{zYZ$%xhp@iSf@jHHYKq+uiQg'
    'UoA2<XNrr9gIO&yVt<Z|jEsznd}dm==ilJr-R;wBTbZ`8v9Yi8|6yKUTU%OGc;VbpTw!2fU|6d5npa$4U|?Hy<L6ymTVP;bRHpW(R9#zMUR!I^'
    '-Dz4~SzcaLpYpC#TwGaQTwv1Wb5~qkSX@<>@3T}}U0hpTPsHwpR9swLTwPJM(Rx>0TU=aRS#x}4T3cLOF)dAUeSLLKEH5ulx9H{N?Y&PcGPLlL'
    'RaA}jw=FZ{vqC5;GOpM}G~lpAEG#go)<rPH-E1>6X5q*>F<;>S<>de1W-BnX`L>OYu<^J+Rq>`nGBh)y>}gx+gEBBNCy4QJRq&)bCn+kH_H0GC'
    '<gAa5t?<P>G+wRE%F5HVST8g-QD<yyXH76NK1+IykdTglQ9eYC*3!nu(%hX$UGA-0Lqk=Z>~d@BX+A$cI$Pg`ZRuh=KR-EG--d7LUpYNJHdEe*'
    'VDObrK0r!>>4;0V(WjG^pTX&fK3K5F$H=^|+J-+nKub_hKTqC=KR`i0K0Z2K>V`jeg<VNSSEK)OK!nuf;NRxvo<~1Yb&i#mm4i?|'
)
ui_read_dot = lambda a, b: sum(map(operator.mul, a, b))


def ui_read_unit(values):
    mean = sum(values) / len(values)
    values = [v - mean for v in values]
    size = math.sqrt(sum(v * v for v in values)) or 1.0
    return [v / size for v in values]


def ui_read_digits_load():
    raw = base64.b85decode(UI_READ_DIGITS)
    n = UI_READ_CELL[0] * UI_READ_CELL[1]
    return {str(i): ui_read_unit([b - 128 for b in raw[i * n:i * n + n]]) for i in range(10)}


UI_READ_MODELS = ui_read_digits_load()


def ui_read_blobs(gray, limit):
    """Manchas claras ligadas: listas [x0, y0, x1, y1]. None se houver demais (cena muito clara)."""
    w, h = gray.size
    data = gray.point(lambda v: 255 if v >= limit else 0).tobytes()
    parent, box, before = [], [], []

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for y in range(h):
        row = []
        for match in re.finditer(b'\xff+', data[y * w:y * w + w]):
            a, b = match.span()
            mine = -1
            for c, d, other in before:
                if c > b:
                    break
                if d >= a:
                    other = root(other)
                    if mine < 0:
                        mine = other
                    elif other != mine:
                        parent[other] = mine
                        p, q = box[mine], box[other]
                        box[mine] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]
            if mine < 0:
                mine = len(parent)
                parent.append(mine)
                box.append([a, y, b, y + 1])
            p = box[mine]
            p[0], p[2], p[3] = min(p[0], a), max(p[2], b), y + 1
            row.append((a, b, mine))
        before = row
        if len(parent) > 6000:
            return None
    return [box[i] for i in range(len(parent)) if parent[i] == i]


def ui_read_shapes(gray, limit):
    """Linhas com a forma T-dd:dd: dict(digits, t, left), com left = comeco do texto."""
    blobs = ui_read_blobs(gray, limit) or []
    small = sorted((b for b in blobs if b[2] - b[0] <= 9 and b[3] - b[1] <= 9), key=lambda b: b[0])
    tall = [b for b in blobs if 6 <= b[3] - b[1] <= 48 and b[2] - b[0] <= (b[3] - b[1]) * 1.15]
    found = []
    for i, a in enumerate(small):
        for b in small[max(0, i - 40):i + 40]:
            if b[1] <= a[3] or b[1] - a[3] > 20 or abs((a[0] + a[2]) - (b[0] + b[2])) > 2:
                continue
            near = [d for d in tall if d[1] < a[1] and d[3] >= b[3] - 1 and d[3] <= b[3] + (d[3] - d[1]) * .25]
            right = sorted((d for d in near if d[0] >= b[2] - 1), key=lambda d: d[0])
            left = sorted((d for d in near if d[2] <= a[0] + 1), key=lambda d: -d[0])
            if len(right) < 2 or len(left) < 3:
                continue
            digits, t = [left[1], left[0], right[0], right[1]], left[2]
            size = right[0][3] - right[0][1]
            if any(abs(d[3] - d[1] - size) > max(1, size * .12) or abs(d[3] - right[0][3]) > max(1, size * .1) for d in digits + [t]):
                continue
            gaps = (right[0][0] - b[2], a[0] - left[0][2], right[1][0] - right[0][2], left[0][0] - left[1][2])
            if max(gaps) > size * .6:
                continue
            middle = (left[1][1] + left[1][3]) / 2
            if not any(t[2] - 1 <= d[0] and d[2] <= left[1][0] + 1 and d[3] - d[1] <= size * .35 and d[2] - d[0] >= size * .2
                       and abs((d[1] + d[3]) / 2 - middle) < size * .25 for d in blobs):
                continue
            # Comeco do texto: segue as letras para a esquerda enquanto o vao for de letra ou de espaco.
            start = t[0]
            for d in sorted((d for d in blobs if d[2] <= t[0] + 1 and d[3] > t[1] and d[1] < t[3] and d[3] - d[1] <= size * 1.5),
                            key=lambda d: -d[2]):
                if start - d[2] > size * .85:
                    break
                start = min(start, d[0])
            found.append(dict(digits=digits, t=t, left=start))
    return found


def ui_read_lines(gray):
    """Junta as linhas achadas com dois limiares: em fundo claro, so o mais alto separa o texto."""
    lines = []
    for limit in UI_READ_LIMITS:
        for new in ui_read_shapes(gray, limit):
            size = new['t'][3] - new['t'][1]
            if not any(abs(new['t'][3] - old['t'][3]) < size * .6 and abs(new['t'][0] - old['t'][0]) < size for old in lines):
                lines.append(new)
    return sorted(lines, key=lambda l: l['t'][3])


def ui_read_time(gray, line):
    """Segundos escritos na linha, ou None se algum numero nao ficou claro."""
    from PIL import Image
    tops, ends = sorted(d[1] for d in line['digits']), sorted(d[3] for d in line['digits'])
    top, end = (tops[1] + tops[2]) / 2, (ends[1] + ends[2]) / 2
    half = (end - top) * .40
    text = ''

    def cell(middle, dx, dy):
        area = (middle + dx - half, top - .6 + dy, middle + dx + half, end + .6 + dy)
        if area[0] < 0 or area[1] < 0 or area[2] > gray.width or area[3] > gray.height:
            return None
        return ui_read_unit(gray.resize(UI_READ_CELL, Image.Resampling.BICUBIC, box=area).tobytes())

    for d in line['digits']:
        middle = (d[0] + d[2]) / 2
        center = cell(middle, 0, 0)
        if center is None:
            return None
        rank = sorted(UI_READ_MODELS, key=lambda c: -ui_read_dot(center, UI_READ_MODELS[c]))[:4]
        views = [v for v in (cell(middle, dx, dy) for dx in (-.8, -.4, 0, .4, .8) for dy in (-.8, -.4, 0, .4, .8)) if v]
        score = sorted(((max(ui_read_dot(v, UI_READ_MODELS[c]) for v in views), c) for c in rank), reverse=True)
        if score[0][0] < .72 or score[0][0] - score[1][0] < .06:
            return None
        text += score[0][1]
    minutes, seconds = int(text[:2]), int(text[2:])
    return minutes * 60 + seconds if seconds < 60 else None


# Miolo do icone: sem a moldura e sem o canto do contador de usos.
UI_READ_CORE = [y * UI_READ_ICON + x for y in range(4, UI_READ_ICON - 4) for x in range(4, UI_READ_ICON - 4)
                if not (x > UI_READ_ICON * .62 and y > UI_READ_ICON * .60)]


def ui_read_mask(gray):
    """So o desenho do icone, medido contra o fundo de cada linha: vale pronto (fundo escuro) e em recarga (cinza)."""
    n, data, out = UI_READ_ICON, gray.tobytes(), []
    for y in range(n):
        row = data[y * n:y * n + n]
        floor = sorted(row[3:-3])[1]  # o ponto mais escuro da linha e fundo, mesmo com desenho de lado a lado
        out += [max(0, min(255, (v - floor - 35) * 5)) for v in row]
    return ui_read_unit([out[i] for i in UI_READ_CORE])


def ui_read_ref(name):
    """Desenho de referencia da estrategia (o do catalogo ou o que voce cadastrou). O arquivo e conferido so de
    tempo em tempo: olhar os 100 icones do disco a cada linha do menu era o que mais demorava."""
    from PIL import Image
    now = time.monotonic()
    old = UI_READ['refs'].get(name)
    if old and now < old[2]:
        return old[1]
    file = hashlib.sha256(name.encode('utf-8')).hexdigest()[:20] + '.png'
    path = HOME / 'referencias' / file
    if not path.is_file():
        path = HOME / 'referencias' / 'ui' / file  # Reabastecimento e outras so tem a imagem usada na tela
    stamp = mask = None
    try:
        stamp = os.stat(path).st_mtime_ns
        if old and old[0] == stamp:
            mask = old[1]
        else:
            with Image.open(path) as im:
                size = (UI_READ_ICON, UI_READ_ICON)
                mask = ui_read_mask(im.convert('RGB').convert('L').resize(size, Image.Resampling.LANCZOS))
    except (OSError, ValueError):
        pass
    # Prazos espalhados (20 a 40 s), para nao conferir todos na mesma leitura.
    UI_READ['refs'][name] = (stamp, mask, now + 20 + hash(name) % 20)
    return mask


def ui_read_icon(gray, x, end, scale, names):
    """(estrategia ou None, em_recarga, desvio vertical) do icone da linha cujo texto comeca em x e termina embaixo em end."""
    from PIL import Image
    refs = {n: r for n, r in ((n, ui_read_ref(n)) for n in names) if r}
    left, top, size = x - 65 * scale, end - 40 * scale, 43 * scale
    if not refs or left < 0 or top < 0 or left + size > gray.width or top + size > gray.height + 1:
        return None, False, 0
    # Moldura de baixo: branca em recarga, colorida quando pronta. Uma das linhas da faixa tem de ser toda branca.
    first, last = max(0, int(end - 2 * scale)), min(gray.height, int(end + 7 * scale) + 1)
    border = gray.crop((int(left + 4 * scale), first, int(left + 28 * scale), last)).resize((6, max(1, last - first)), Image.Resampling.BOX).tobytes()
    rows = [border[i:i + 6] for i in range(0, len(border), 6)]
    cooling = any(min(row) >= 215 for row in rows)
    # Onde a moldura acaba (o brilho cai de uma vez) fica o pe do icone: um ponto fora do lugar ja estraga a comparacao.
    drops = [(sorted(a)[2] - sorted(b)[3], first + i + 1) for i, (a, b) in enumerate(zip(rows, rows[1:]))]
    drop, foot = max(drops) if drops else (0, 0)
    base = foot - size - top if drop >= 35 else 0
    # Seis alturas proximas: as imagens de referencia tambem tem ate 2 pontos de diferenca entre si. Medido com os prints
    # contra as 101 estrategias, assim a certa sempre ganha por 0,11 ou mais.
    moved = [base + d * scale for d in (-2, -1.2, -.4, .4, 1.2, 2)]
    best, view, masks = {}, {}, []
    for dy in moved:
        area = (left, max(0, top + dy), left + size, min(gray.height, top + dy + size))
        mask = ui_read_mask(gray.resize((UI_READ_ICON, UI_READ_ICON), Image.Resampling.LANCZOS, box=area))
        masks.append(mask)
        for name, ref in refs.items():
            value = ui_read_dot(mask, ref)
            if value > best.get(name, -1):
                best[name], view[name] = value, mask
    rank = sorted(best, key=best.get, reverse=True)
    if not rank or best[rank[0]] < .66 or (len(rank) > 1 and best[rank[0]] - best[rank[1]] < .06):
        return None, cooling, 0
    # Pode ser outra estrategia, que nem esta na lista: nenhuma do catalogo pode parecer mais.
    others = [r for r in (ui_read_ref(item[0]) for item in CATALOG[1:] if item[0] not in refs) if r]
    others.sort(key=lambda r: -ui_read_dot(view[rank[0]], r))
    if any(ui_read_dot(mask, ref) > best[rank[0]] - .04 for ref in others[:10] for mask in masks):
        return None, cooling, 0
    return rank[0], cooling, base if drop >= 35 else 0


def ui_read_menu(gray, names, equipped=(), known=None):
    """Le o menu numa imagem em tons de cinza na escala de 1080 linhas.

    Devolve dict(times={estrategia: segundos}, ready=[...], geometry) ou None se o menu nao aparece.
    """
    rows, geometry = [], known
    for line in ui_read_lines(gray):
        seconds = ui_read_time(gray, line)
        last = line['digits'][3]
        # De centro a centro das letras: as bordas variam um ponto conforme o fundo, e o 1 e mais estreito.
        scale = ((last[0] + last[2]) - (line['t'][0] + line['t'][2])) / 2 / UI_READ_WIDTH
        ends = sorted(d[3] for d in line['digits'])
        rows.append((seconds, line['left'], (ends[1] + ends[2]) / 2, scale, line['t'][0]))
    times, unknown, used = {}, [], []
    for seconds, x, end, scale, line_t in rows:
        name, cooling, _ = ui_read_icon(gray, x, end, scale, names)
        if name is None:  # algo claro atras do texto pode ter esticado o comeco: usa a distancia do texto em portugues
            x = line_t - UI_READ_TEXT * scale
            name, cooling, _ = ui_read_icon(gray, x, end, scale, names)
        used.append(end)
        if name is None or not cooling:
            if name is None and cooling and seconds is not None:
                unknown.append((seconds, end))
            continue
        geometry, known = (x, end, scale), None
        if seconds is not None:
            times[name] = seconds
    if geometry is None:
        return None
    # As outras linhas do menu ficam a distancias fixas; ali estao as estrategias prontas.
    x, start, scale = geometry
    if len(used) > 1:  # duas linhas dao a escala com mais precisao que a largura do texto
        steps = round((used[-1] - used[0]) / (UI_READ_PITCH * scale))
        if steps:
            scale = (used[-1] - used[0]) / (UI_READ_PITCH * steps)
            geometry = (x, start, scale)
    pitch, ready = UI_READ_PITCH * scale, []
    left = [n for n in names if n not in times]
    for step in (-pitch, pitch):
        end = start + step
        while 41 * scale < end < gray.height - 3 * scale and left:
            if not any(abs(end - y) < pitch * .3 for y in used):
                name, cooling, moved = ui_read_icon(gray, x, end, scale, names)
                if name and not cooling and name not in ready:
                    ready.append(name)
                    end += moved  # acompanha a linha de verdade, sem somar meio ponto a cada passo
            end += step
    if known:
        name, cooling, _ = ui_read_icon(gray, x, start, scale, names)
        if name and not cooling:
            ready.append(name)
    if not rows and len(set(ready)) < 3:
        return None  # sem nenhum tempo na tela, exige tres icones conhecidos para dizer que o menu esta aberto
    missing = [n for n in equipped if n not in times and n not in ready]
    if len(unknown) == 1 and len(missing) == 1 and len(equipped) >= 3:
        times[missing[0]] = unknown[0][0]  # so sobrou uma linha e uma estrategia do equipamento
    return dict(times=times, ready=ready, geometry=geometry)


# ------------------------------------------------ captura do canto da tela

def ui_read_screen(box):
    """Copia so o pedaco pedido da tela. ImageGrab copiaria os dois monitores inteiros a cada segundo."""
    from PIL import Image
    x, y, w, h = box[0], box[1], box[2] - box[0], box[3] - box[1]
    u, g = C.WinDLL('user32', use_last_error=True), C.WinDLL('gdi32', use_last_error=True)
    for call, result, args in (
            (u.GetDC, W.HDC, [W.HWND]), (u.ReleaseDC, C.c_int, [W.HWND, W.HDC]),
            (g.CreateCompatibleDC, W.HDC, [W.HDC]), (g.CreateCompatibleBitmap, W.HBITMAP, [W.HDC, C.c_int, C.c_int]),
            (g.SelectObject, W.HGDIOBJ, [W.HDC, W.HGDIOBJ]), (g.DeleteObject, W.BOOL, [W.HGDIOBJ]), (g.DeleteDC, W.BOOL, [W.HDC]),
            (g.BitBlt, W.BOOL, [W.HDC, C.c_int, C.c_int, C.c_int, C.c_int, W.HDC, C.c_int, C.c_int, W.DWORD]),
            (g.GetDIBits, C.c_int, [W.HDC, W.HBITMAP, W.UINT, W.UINT, C.c_void_p, C.c_void_p, W.UINT])):
        call.restype, call.argtypes = result, args
    screen = u.GetDC(None)
    memory = bitmap = None
    try:
        memory = g.CreateCompatibleDC(screen)
        bitmap = g.CreateCompatibleBitmap(screen, w, h)
        if not screen or not memory or not bitmap:
            raise OSError('Sem acesso à imagem da tela.')
        old = g.SelectObject(memory, bitmap)
        done = g.BitBlt(memory, 0, 0, w, h, screen, x, y, 0x00CC0020)
        g.SelectObject(memory, old)
        header = struct.pack('<IiiHHIIiiII', 40, w, -h, 1, 32, 0, 0, 0, 0, 0, 0) + bytes(16)
        info, pixels = C.create_string_buffer(header, len(header)), C.create_string_buffer(w * h * 4)
        if not done or g.GetDIBits(memory, bitmap, 0, h, pixels, info, 0) != h:
            raise OSError('A cópia da tela falhou.')
        return Image.frombuffer('RGB', (w, h), pixels, 'raw', 'BGRX', 0, 1)
    finally:
        if bitmap:
            g.DeleteObject(bitmap)
        if memory:
            g.DeleteDC(memory)
        if screen:
            u.ReleaseDC(None, screen)


def ui_read_gray(image, height):
    """Tons de cinza na escala de 1080 linhas, seja qual for a resolucao do jogo."""
    from PIL import Image
    gray = image.convert('L')
    ratio = 1080 / height
    if abs(ratio - 1) > .01:
        size = (max(1, round(gray.width * ratio)), max(1, round(gray.height * ratio)))
        gray = gray.resize(size, Image.Resampling.LANCZOS if ratio < 1 else Image.Resampling.BICUBIC)
    return gray


def ui_read_once(probe):
    """Uma leitura. Devolve True se viu o menu (a proxima vem mais cedo, para confirmar)."""
    bounds = probe.game_bounds()
    if not bounds:
        return False
    x0, y0, x1, y1 = bounds
    height = y1 - y0
    image = ui_read_screen((x0, y0, min(x1, x0 + round(height * .46)), y0 + round(height * .62)))
    when = time.monotonic()
    gray = ui_read_gray(image, height)
    known = UI_READ['geometry']
    known = known[1] if known and known[0] == bounds and UI_READ['waiting'] else None
    result = ui_read_menu(gray, UI_READ['names'], UI_READ['equipped'], known)
    if result is None:
        return False
    UI_READ['geometry'] = (bounds, result['geometry'])
    UI_READ['results'].put((when, result))
    return True


def ui_read_loop(app):
    try:
        u = C.WinDLL('user32')
        u.SetThreadDpiAwarenessContext.restype, u.SetThreadDpiAwarenessContext.argtypes = C.c_void_p, [C.c_void_p]
        u.SetThreadDpiAwarenessContext(C.c_void_p(-4))  # pontos reais da tela, mesmo com o Windows em 125%
    except Exception:
        pass
    probe, failures, following, eager = None, 0, 0.0, 0.0
    while not UI_READ['stop']:
        time.sleep(.1)
        now = time.monotonic()
        # O menu abre com o Ctrl ou durante um envio: ai le a cada 0,7 s. Fora disso, de 3 em 3 s, para ficar leve.
        if down(17) or UI_READ['sending']:
            eager = now + 4
            following = min(following, now + .3)
        if now < following or UI_READ['sending'] or not (UI_READ['on'] and UI_READ['active'] and UI_READ['names']):
            continue
        try:
            probe = probe or LoadoutOverlay(app)
            if ui_read_once(probe):
                eager = now + 4
            failures = 0
            following = now + (.7 if now < eager else 3.0)
        except Exception:
            failures += 1
            if failures in (1, 20):
                log_activation('Leitura da recarga: ' + traceback.format_exc())
            following = now + min(30.0, 2.0 * failures)


# ------------------------------------------------ aplicar na contagem

def ui_read_start(self):
    self.ui_read_last = None   # (momento, resultado) da leitura anterior
    if sys.platform == 'win32':
        threading.Thread(target=ui_read_loop, args=(self,), daemon=True).start()


def ui_read_step(self):
    """A cada 250 ms: passa a lista para a thread e aplica o que ela leu."""
    names = [s['strategy'] for s in self.slots if s.get('code') and s.get('strategy') and s['strategy'] != UI_REARM]
    UI_READ.update(on=self.read_game.get(), active=self.active, names=tuple(dict.fromkeys(names)),
                   equipped=tuple(s['strategy'] for s in self.slots[3:7] if s.get('code')), waiting=bool(self.ui_timers))
    try:
        while True:
            when, result = UI_READ['results'].get_nowait()
            if UI_READ['on']:
                self.ui_read_apply(when, result)
    except queue.Empty:
        pass


def ui_read_apply(self, when, result):
    before, self.ui_read_last = self.ui_read_last, (when, result)
    if not before or not .3 < when - before[0] < 6:
        return
    passed = when - before[0]
    old = before[1]
    fixed = 0
    seen = {n: t for n, t in result['times'].items() if n in old['times'] and abs(old['times'][n] - t - passed) <= 1.2}
    eagles = [t for n, t in seen.items() if n in UI_EAGLE_USES]
    for name, left in seen.items():
        if name not in UI_EAGLE_USES:
            fixed += self.ui_read_sync(name, when + left, left)
    if eagles and (UI_REARM in self.ui_timers or max(eagles) > UI_READ_SHORT):
        # Tempo curto numa Aguia e so o intervalo entre usos; o rearme e longo e aparece em todas.
        fixed += self.ui_read_sync(UI_REARM, when + max(eagles), max(eagles))
    for name in set(result['ready']) & set(old['ready']):
        fixed += self.ui_read_free(UI_REARM if name in UI_EAGLE_USES else name)
    if seen:
        self.ui_read_var.set('%s — %s' % (time.strftime('%H:%M:%S'), '1 tempo lido' if len(seen) == 1 else '%d tempos lidos' % len(seen)))
    if fixed:
        self.ui_timer_paint()


def ui_read_sync(self, name, end, left):
    """Acerta (ou comeca) a contagem com o tempo que o jogo mostra. Devolve True se mudou algo."""
    now = time.monotonic()
    timer = self.ui_timers.get(name)
    if left <= UI_READ_SHORT and (not timer or timer['end'] - end > 30):
        return False  # tempo curto sem explicacao: pode ser a chegada
    if timer and timer.get('start', 0) <= now and abs(timer['end'] - end) <= 1.5:
        news = not timer.get('checked')
        timer['checked'] = True  # ja estava certo: so ganha o visto
        return news
    if name == UI_REARM and not timer:
        self.ui_rearm_start(now, left)
        timer = self.ui_timers[name]
    total = max(left, timer['total'] if timer else 0)
    self.ui_timers[name] = dict(start=min(now, timer['start']) if timer and 'start' in timer else now, end=end, total=total,
                                kind='rearm' if name == UI_REARM else 'cool', checked=True, fixed=now + 1.2)
    self.ui_ready_until.pop(name, None)
    return True


def ui_read_free(self, name):
    """O jogo mostra a estrategia pronta: encerra a contagem que sobrou (inclui a que voce nao chegou a lancar)."""
    now = time.monotonic()
    timer = self.ui_timers.get(name)
    if not timer or timer['kind'] == 'gap' or now < timer.get('start', 0) + 8 or timer['end'] - now < 1.5:
        return False
    timer['end'] = now  # ui_timer_step termina como sempre: som, aviso e, no rearme, os usos de volta
    return True
