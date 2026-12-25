

# ---------------------------------------------------------------- tempos de recarga e o efeito dos modulos da nave
# Recargas base de helldivers.wiki.gg (pagina Stratagems e paginas de cada estrategia, dezembro de 2026).
# As reducoes dos modulos se multiplicam (480 s com -10% e -5% = 410,4 s), como nas tabelas da wiki.
# Excecao: no intervalo das Aguias as reducoes se somam (15 s com -50% e -5% = 6,75 s na wiki).
# Aguias: 15 s entre usos, N usos por rearme; o rearme (150 s) e o tempo que pesa.

UI_COOLDOWN = {
    'Geral | Reabastecimento': 180,
    'Orbital | Ataque orbital de precisão': 80, 'Orbital | Ataque orbital de explosão aérea': 90,
    'Orbital | Ataque orbital de gás': 75, 'Orbital | Ataque orbital de fumaça': 75, 'Orbital | Ataque orbital PEM': 75,
    'Orbital | Barragem orbital Gatling': 70, 'Orbital | Barragem orbital DT de 120 mm': 180,
    'Orbital | Barragem orbital DT de 380 mm': 240, 'Orbital | Barragem orbital móvel': 240,
    'Orbital | Barragem orbital de napalm': 240, 'Orbital | Laser orbital': 300,
    'Orbital | Ataque orbital de canhão eletromagnético': 180,
    'Sentinela | A/MG-43 Metralhadora sentinela': 90, 'Sentinela | A/G-16 Gatling sentinela': 150,
    'Sentinela | A/M-12 Morteiro sentinela': 180, 'Sentinela | A/M-23 Morteiro PEM sentinela': 180,
    'Sentinela | A/AC-8 Canhão automático sentinela': 150, 'Sentinela | A/MLS-4X Foguetes sentinela': 150,
    'Sentinela | A/FLAM-40 Lança-chamas sentinela': 100, 'Sentinela | A/LAS-98 Laser sentinela': 150,
    'Sentinela | A/GM-17 Morteiro de gás sentinela': 180, 'Sentinela | A/ARC-3 Torre Tesla': 120,
    'Defesa | MD-6 Campo minado antipessoal': 120, 'Defesa | MD-I4 Minas incendiárias': 120,
    'Defesa | MD-17 Minas antitanque': 120, 'Defesa | MD-8 Minas de gás': 120, 'Defesa | FX-12 Relé gerador de escudo': 90,
    'Defesa | E/MG-101 Plataforma de metralhadora pesada': 180, 'Defesa | E/AT-12 Plataforma antitanque': 180,
    'Defesa | E/GL-21 Plataforma de lança-granadas': 120,
    'Veículo | EXO-45 Exotraje Patriota': 420, 'Veículo | EXO-49 Exotraje Emancipador': 420,
    'Veículo | EXO-51 Exotraje Lenhador': 420, 'Veículo | EXO-55 Exotraje de Ruptura': 420,
    'Veículo | M-102 Veículo de reconhecimento rápido': 480, 'Veículo | M-103 Veículo de suprimentos': 480,
    'Veículo | M-104 Veículo Incinerador': 480, 'Veículo | TD-220 Tanque Bastião MK XVI': 780,
    'Veículo | TD-110 Tanque Maelstrom': 780,
    'Mochila | SH-20 Mochila de escudo balístico': 240, 'Mochila | SH-51 Escudo direcional': 300,
    'Mochila | B-100 Hellbomb portátil': 300,
    'Suporte | EAT-17 Antitanque descartável': 70, 'Suporte | MGX-42 Tempestade de balas': 70,
    'Suporte | EAT-700 Napalm descartável': 100, 'Suporte | MLS-4X Comando': 120, 'Suporte | EAT-411 Nivelador': 140,
    'Suporte | MS-11 Silo individual': 180,
}
UI_EAGLE_USES = {
    'Águia | Metralhamento da Águia': 4, 'Águia | Ataque aéreo da Águia': 2, 'Águia | Bomba de fragmentação da Águia': 4,
    'Águia | Ataque aéreo de napalm da Águia': 2, 'Águia | Ataque de fumaça da Águia': 2,
    'Águia | Ataque aéreo de gás da Águia': 2, 'Águia | Foguetes de 110 mm da Águia': 3, 'Águia | Bomba de 500 kg da Águia': 1,
}
UI_EAGLE_GAP, UI_EAGLE_REARM = 15, 150
# categoria -> (secao, nivel) do modulo que reduz a recarga em 10%
UI_COOLDOWN_MODULE = {'Suporte': ('admin', 2), 'Mochila': ('admin', 3), 'Orbital': ('orbital', 3),
                      'Sentinela': ('engenharia', 1), 'Defesa': ('engenharia', 1)}


def ui_ship_name(key, level):
    for k, _, mods in UI_SHIP:
        if k == key:
            return mods[level - 1][0]
    return key


def ui_seconds(v):
    text = ('%.2f' % v).rstrip('0').rstrip('.')
    return text.replace('.', ',') + ' s'


def ui_short_seconds(v):
    return '%d s' % round(v) if v >= 10 else ui_seconds(round(v, 1))


def ui_cooldown(name, levels):
    """Recarga de uma estrategia com os modulos marcados. None se o programa nao tem o tempo dela.

    Devolve dict(base, now, cuts) e, para Aguias, uses/uses_now (a recarga e o tempo entre usos).
    O Rearmamento da Aguia devolve o tempo de rearme; 'later' e o tempo quando se rearma antes de esgotar.
    """
    has = lambda key, level: levels.get(key, 0) >= level
    morale = has('ponte', 5)
    if name == UI_REARM:
        now, cuts = UI_EAGLE_REARM, []
        if has('hangar', 2):
            now, cuts = now * .8, cuts + [(ui_ship_name('hangar', 2), 20)]
        later = now * .9 if has('hangar', 5) else None
        return dict(base=UI_EAGLE_REARM, now=now, cuts=cuts, later=later)
    group = name.split(' | ', 1)[0]
    if name in UI_EAGLE_USES:
        now, cuts = UI_EAGLE_GAP, []
        if has('hangar', 1):
            now, cuts = now * .5, cuts + [(ui_ship_name('hangar', 1), 50)]
        if morale:
            now, cuts = now - UI_EAGLE_GAP * .05, cuts + [(ui_ship_name('ponte', 5), 5)]
        uses = UI_EAGLE_USES[name]
        return dict(base=UI_EAGLE_GAP, now=now, cuts=cuts, uses=uses, uses_now=uses + (1 if has('hangar', 3) else 0))
    base = UI_COOLDOWN.get(name)
    if base is None and group in ('Suporte', 'Mochila'):
        base = 480  # quase todas as armas de suporte e mochilas
    if base is None:
        return None
    now, cuts = base, []
    module = 'engenharia', 1
    module = UI_COOLDOWN_MODULE.get(group) if name != 'Geral | Reabastecimento' else module
    if module and has(*module):
        now, cuts = now * .9, cuts + [(ui_ship_name(*module), 10)]
    if morale:
        now, cuts = now * .95, cuts + [(ui_ship_name('ponte', 5), 5)]
    return dict(base=base, now=now, cuts=cuts)


def ui_cooldown_cell(info):
    """Texto curto da coluna RECARGA."""
    if not info:
        return '—'
    if 'uses' in info:
        return '%d× %s' % (info['uses_now'], ui_short_seconds(info['now']))
    return ui_short_seconds(info['now'])


def ui_cooldown_tip(name, info):
    if not info:
        return 'O programa ainda não tem o tempo de recarga desta estratégia.'
    lines = []
    if name == UI_REARM:
        lines.append('Rearme das Águias: %s' % ui_seconds(info['now']) +
                     ('' if info['now'] == info['base'] else ' (base %s)' % ui_seconds(info['base'])))
        if info.get('later'):
            lines.append('%s se você rearmar antes de esgotar as Águias.' % ui_seconds(info['later']))
    elif 'uses' in info:
        lines.append('%d usos por rearme%s' % (info['uses_now'], '' if info['uses_now'] == info['uses'] else ' (base %d)' % info['uses']))
        lines.append('%s entre usos%s' % (ui_seconds(info['now']), '' if info['now'] == info['base'] else ' (base %s)' % ui_seconds(info['base'])))
    else:
        lines.append('Recarga: %s' % ui_seconds(info['now']) +
                     ('' if info['now'] == info['base'] else ' (base %s, −%s)' % (ui_seconds(info['base']),
                                                                                    ui_seconds(info['base'] - info['now']))))
    if info['cuts']:
        lines.append('Módulos: ' + ', '.join('%s −%d%%' % c for c in info['cuts']))
    else:
        lines.append('Nenhum módulo marcado na aba Nave reduz este tempo.')
    best = ui_cooldown(name, {key: len(mods) for key, _, mods in UI_SHIP})
    missing = [c for c in best['cuts'] if c not in info['cuts']]
    if missing:
        lines.append('Não marcado na aba Nave: ' + ', '.join('%s −%d%%' % c for c in missing))
    return '\n'.join(lines)


def ui_cooldown_refresh(self):
    cells = getattr(self, 'ui_cool_cells', None)
    if not cells:
        return
    levels = ui_ship_levels(self.cfg)
    for i, w in enumerate(cells):
        name = self.slots[i]['strategy'] if i < len(self.slots) and self.slots[i].get('code') else ''
        info = ui_cooldown(name, levels) if name else None
        w.configure(text=ui_cooldown_cell(info) if name else '',
                    font=('Segoe UI', 9, 'bold'),
                    fg=GOLD if info and (info['now'] < info['base'] or info.get('uses_now', 0) > info.get('uses', 0)) else MUTED)
        w.ui_name, w.ui_info = name, info
        if i == 10:  # a linha 11 so existe com Aguia na lista
            w.grid() if len(self.slots) > 10 else w.grid_remove()


def ui_cooldown_column(self, grid):
    """Coluna RECARGA da aba Operacoes: so leitura, com o detalhe na dica."""
    grid.columnconfigure(5, weight=0, minsize=58)
    head = self.label(grid, 'RECARGA', MUTED, ('Segoe UI', 8, 'bold'))
    head.grid(row=0, column=5, sticky='w', padx=5, pady=(1, 2))
    UiTip(head, 'Tempo de recarga com os módulos marcados na aba Nave. Dourado: algum módulo reduz o tempo.\n'
                'Águias: usos por rearme e tempo entre usos. Passe o mouse para ver o detalhe.\n'
                'Depois de enviar uma estratégia, mostra a contagem (6:41); clique nela para zerar.')
    self.ui_cool_cells = []
    for i in range(11):
        w = tk.Label(grid, text='', bg=PANEL, fg=MUTED, anchor='e', font=('Segoe UI', 9, 'bold'), padx=2)
        w.grid(row=i + 1, column=5, sticky='nsew', padx=3, pady=1)
        w.ui_name, w.ui_info = '', None
        UiTip(w, lambda w=w: (ui_cooldown_tip(w.ui_name, w.ui_info) +
                              ('\nContando: clique para zerar.' if getattr(w, 'ui_timing', False) else ''))
              if w.ui_name else '')
        w.bind('<Button-1>', lambda e, w=w: self.ui_timer_clear(w.ui_name) if w.ui_name else None)
        self.ui_cool_cells.append(w)
    self.ui_cooldown_refresh()


def ui_module_effect(self, key, level):
    """Dica de um modulo na aba Nave: quanto ele muda nas estrategias do perfil atual."""
    levels = ui_ship_levels(self.cfg)
    without, with_ = dict(levels), dict(levels)
    without[key] = min(levels[key], level - 1)
    with_[key] = max(levels[key], level)
    names = [s['strategy'] for s in self.slots[:11] if s.get('code')]
    if any(n in UI_EAGLE_USES for n in names) and UI_REARM not in names:
        names.append(UI_REARM)
    lines = []
    for name in dict.fromkeys(names):
        a, b = ui_cooldown(name, without), ui_cooldown(name, with_)
        if not a or not b:
            continue
        short = name.split(' | ', 1)[-1]
        if b['now'] != a['now']:
            lines.append('%s: %s → %s' % (short, ui_seconds(a['now']), ui_seconds(b['now'])))
        if b.get('uses_now') != a.get('uses_now'):
            lines.append('%s: %d → %d usos' % (short, a['uses_now'], b['uses_now']))
        if b.get('later') != a.get('later') and b.get('later'):
            lines.append('%s: %s se rearmar antes de esgotar' % (short, ui_seconds(b['later'])))
    return ('No perfil atual:\n' + '\n'.join(lines)) if lines else 'Não muda a recarga das estratégias do perfil atual.'
