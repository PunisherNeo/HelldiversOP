

# ---------------------------------------------------------------- chegada da estrategia e comando para zerar recargas
# No jogo, a recarga so comeca depois que a estrategia chega (o hellpod cai, o ataque comeca).
# A contagem passa a ter duas fases: "chegando" (tempo ate lancar + tempo de chegada) e a recarga.
# Tempos de chegada: helldivers.wiki.gg/wiki/Stratagem_Previews (dezembro de 2026), que ja inclui a queda.
# Modulos: Atualizacao do Software de Direcionamento (-1 s nos orbitais) e os tres de "desce na hora"
# (-3 s: armas de suporte, sentinelas e posicionamentos), como nas fichas da wiki (7,75 s -> 4,75 s).
# Pacote de C4 e Bandeira chegam em 9,75 s e caem para os mesmos 4,75 s com o modulo (-5 s).
# Aguias e Rearmar Aguia nao tem fase de chegada aqui: o intervalo entre usos conta desde o envio.

UI_CALLIN_DEFAULT = {'Suporte': 7.75, 'Mochila': 9.75, 'Sentinela': 7.75, 'Defesa': 7.75, 'Veículo': 10.5}
UI_CALLIN = {
    'Geral | Reabastecimento': 8,
    'Suporte | EAT-17 Antitanque descartável': 6.75, 'Suporte | MGX-42 Tempestade de balas': 6.75,
    'Suporte | B/MD Pacote de C4': 9.75, 'Suporte | CQC-1 Bandeira Única e Verdadeira': 9.75,
    'Defesa | MD-8 Minas de gás': 3,
    'Orbital | Barragem orbital DT de 120 mm': 7.45, 'Orbital | Barragem orbital DT de 380 mm': 8.45,
    'Orbital | Ataque orbital de explosão aérea': 4.45, 'Orbital | Ataque orbital PEM': 4.45,
    'Orbital | Ataque orbital de gás': 4.45, 'Orbital | Barragem orbital Gatling': 3.05, 'Orbital | Laser orbital': 2,
    'Orbital | Barragem orbital de napalm': 7.45, 'Orbital | Ataque orbital de precisão': 4.45,
    'Orbital | Ataque orbital de canhão eletromagnético': 0, 'Orbital | Ataque orbital de fumaça': 4.45,
    'Orbital | Barragem orbital móvel': 5.45,
}
UI_CALLIN_MODULE = {'Orbital': ('ponte', 1, 1), 'Suporte': ('engenharia', 5, 3), 'Sentinela': ('robotica', 1, 3),
                    'Defesa': ('engenharia', 3, 3)}
UI_CALLIN_CUT = {'Suporte | B/MD Pacote de C4': 5, 'Suporte | CQC-1 Bandeira Única e Verdadeira': 5}
UI_RESET_ID = -3
DEFAULT_RESET_VOICE = 'zerar recarga'
UI_RESET = {'on': True, 'phrase': DEFAULT_RESET_VOICE}  # lido por overlay_voice_mapping, que nao recebe o App


def ui_callin(name, levels):
    """Segundos ate a estrategia chegar depois de lancada, com os modulos. None: sem fase de chegada."""
    if name == UI_REARM or name in UI_EAGLE_USES:
        return None
    group = name.split(' | ', 1)[0]
    base = UI_CALLIN.get(name, UI_CALLIN_DEFAULT.get(group))
    if base is None:
        return None
    module = UI_CALLIN_MODULE.get(group)
    if module and levels.get(module[0], 0) >= module[1]:
        base = max(0.0, base - UI_CALLIN_CUT.get(name, module[2]))
    return base


def ui_throw_seconds(self):
    try:
        return float(ui_number(self.throw_seconds.get(), 0, 20, 2))
    except (tk.TclError, ValueError):
        return 2.0


def ui_eagles_equipped(self):
    """Aguias que contam para o rearme: as das linhas 4 a 7 e qualquer outra ja usada."""
    rows = [s['strategy'] for s in self.slots[3:7] if s.get('code') and s.get('strategy') in UI_EAGLE_USES]
    return list(dict.fromkeys(rows + list(self.ui_eagle_left)))


def ui_rearm_start(self, now, total):
    """Comeca o rearme; enquanto ele corre, nenhuma Aguia esta disponivel."""
    for eagle in UI_EAGLE_USES:
        self.ui_timers.pop(eagle, None)
    self.ui_timers[UI_REARM] = dict(start=now, end=now + total, total=total, kind='rearm')


def ui_timer_started(self, name):
    """Uma sequencia foi enviada por inteiro: fase de chegada (se houver) e depois a recarga."""
    if not name or name == CATALOG[0][0]:
        return
    levels = ui_ship_levels(self.cfg)
    now = time.monotonic()
    timer = self.ui_timers.get(name)
    if timer and timer['end'] > now:
        # Ainda chegando ou recarregando: o jogo recusa. Mas se falta pouco, quem esta atrasado e o contador
        # (o jogo ja liberou): vale como chamada nova, senao a proxima contagem se perderia.
        if timer['kind'] != 'cool' or timer['end'] - now > max(15, timer['total'] * .15):
            return
    if name in UI_EAGLE_USES and UI_REARM in self.ui_timers:
        return  # em rearme
    info = ui_cooldown(name, levels)
    if not info:
        return
    if name == UI_REARM:
        # -10% se ainda sobra uso em qualquer Aguia equipada, mesmo numa que nem foi usada.
        partial = any(self.ui_eagle_left.get(e, 1) > 0 for e in self.ui_eagles_equipped())
        self.ui_rearm_start(now, info['later'] if partial and info.get('later') else info['now'])
    elif 'uses' in info:
        left = self.ui_eagle_left.get(name, info['uses_now']) - 1
        self.ui_eagle_left[name] = max(0, left)
        if left > 0:
            self.ui_timers[name] = dict(start=now, end=now + info['now'], total=info['now'], kind='gap')
        else:
            self.ui_timers.pop(name, None)
            if all(self.ui_eagle_left.get(e, 1) == 0 for e in self.ui_eagles_equipped()):
                # Todas esgotadas: o jogo manda a Aguia rearmar sozinha.
                self.ui_rearm_start(now, ui_cooldown(UI_REARM, levels)['now'])
    else:
        callin = ui_callin(name, levels)
        start = now + (self.ui_throw_seconds() + callin if callin is not None else 0)
        self.ui_timers[name] = dict(start=start, end=start + info['now'], total=info['now'], kind='cool')
    self.ui_timer_paint()


def ui_timer_text(self, name):
    """'chega 8 s' na fase de chegada, o tempo da recarga depois, 'rearmar' para Aguia sem usos."""
    timer = self.ui_timers.get(name)
    if timer:
        now = time.monotonic()
        if now < timer.get('start', 0):
            return 'chega ' + ui_clock(timer['start'] - now)
        return ui_clock(timer['end'] - now)
    if name in UI_EAGLE_USES:
        if UI_REARM in self.ui_timers:
            return ui_clock(self.ui_timers[UI_REARM]['end'] - time.monotonic())
        if self.ui_eagle_left.get(name) == 0:
            return 'rearmar'
    return 'pronta' if self.ui_ready_now(name) else ''


UI_CHECK = '\u00a0✓'        # tempo conferido com o que o jogo mostra
UI_FIXED_COLOR = '#4fc3ff'  # por um instante, quando a leitura corrigiu o valor


def ui_timer_checked(self, name):
    """(conferido, corrigido agora) da contagem que a estrategia mostra; para Aguia em rearme, a do rearme."""
    key = UI_REARM if name in UI_EAGLE_USES and UI_REARM in self.ui_timers else name
    timer = self.ui_timers.get(key)
    now = time.monotonic()
    if not timer or not timer.get('checked') or now < timer.get('start', 0):
        return False, False
    return True, now < timer.get('fixed', 0)


def ui_timer_paint(self):
    for w in getattr(self, 'ui_cool_cells', ()):
        text = self.ui_timer_text(w.ui_name) if w.ui_name else ''
        if text:
            if text == 'rearmar':
                w.configure(text='rearmar', fg=UI_ERR)
            elif text == 'pronta':
                w.configure(text='✔ pronta', fg=UI_OK)
            elif text.startswith('chega '):
                w.configure(text='↓ ' + text[6:], fg='#6cb8ff')
            else:
                checked, fixed = self.ui_timer_checked(w.ui_name)
                w.configure(text='⏱ ' + text + (UI_CHECK if checked else ''), fg=UI_FIXED_COLOR if fixed else '#ff9b3d')
            w.ui_timing = True
        elif getattr(w, 'ui_timing', False):
            w.ui_timing = False
            self.ui_cooldown_refresh()
    alive = []
    for label, name, base in self.ui_overlay_cool:
        try:
            if not label.winfo_exists():
                continue
            text = self.ui_timer_text(name)
            fixed = False
            if text == 'rearmar':
                extra = '  ·  rearmar'
            elif text == 'pronta':
                extra = '  ·  ✔\u00a0pronta'
            elif text.startswith('chega '):
                extra = '  ·  ↓\u00a0' + text[6:].replace(' ', '\u00a0')
            elif text:
                checked, fixed = self.ui_timer_checked(name)
                extra = '  ·  ⏱\u00a0' + text.replace(' ', '\u00a0') + (UI_CHECK if checked else '')
            else:
                extra = ''
            if not hasattr(label, 'ui_color'):
                label.ui_color = str(label.cget('fg'))
            label.configure(text=base + extra, fg=UI_FIXED_COLOR if fixed else label.ui_color)
            alive.append((label, name, base))
        except tk.TclError:
            pass
    self.ui_overlay_cool = alive
    self.ui_ready_paint()


def ui_timers_reset(self, spoken=False):
    """Zera todas as contagens e devolve os usos das Aguias (fim de partida, por voz ou pelo botao)."""
    had = bool(self.ui_timers) or bool(self.ui_eagle_left)
    self.ui_timers.clear()
    self.ui_eagle_left.clear()
    self.ui_ready_until.clear()
    self.ui_peek_until = 0.0
    self.ui_timer_paint()
    self.status.config(text=('Recargas zeradas' + (' por voz.' if spoken else '.')) if had else 'Nenhuma recarga em contagem.')


def run_macro(self, i, keyboard=True, *args, **kwargs):
    """Comando de voz para zerar recargas usa um indice proprio; o resto segue para o envio de sempre."""
    if not keyboard and UI_MUTE['on']:
        return None  # fala que terminou de ser avaliada logo depois de silenciar
    if i == UI_RESET_ID:
        self.ui_timers_reset(spoken=True)
        return None
    return ui_original_run_macro(self, i, keyboard, *args, **kwargs)


ui_original_overlay_voice_mapping = overlay_voice_mapping


def overlay_voice_mapping(voice_enabled, overlay_voice_enabled, phrase):
    """Frases especiais da voz: a do overlay (original) e a de zerar recargas."""
    mapping = dict(ui_original_overlay_voice_mapping(voice_enabled, overlay_voice_enabled, phrase) or {})
    reset = normalize(UI_RESET['phrase'])
    if voice_enabled and UI_RESET['on'] and reset:
        mapping.setdefault(reset, UI_RESET_ID)
    return mapping


ui_original_duplicate_voice_message = duplicate_voice_message


def duplicate_voice_message(phrase, first, second):
    message = ui_original_duplicate_voice_message(phrase, first, second)
    code = str(UI_RESET_ID + 1)
    for before in ('linha ' + code, code):
        for end in (' ', '.'):
            message = message.replace(' %s%s' % (before, end), ' zerar recargas (comando configurado)%s' % end)
    return message


def ui_reset_changed(self, *_):
    UI_RESET['on'] = self.reset_voice_enabled.get()
    UI_RESET['phrase'] = self.reset_phrase.get()
    self.cfg['reset_voice_enabled'] = UI_RESET['on']
    self.cfg['reset_voice_phrase'] = UI_RESET['phrase']
    self.cfg['reset_on_capture'] = self.reset_on_capture.get()
    self.cfg['read_game'] = self.read_game.get()
    self.cfg['ready_peek'] = self.ready_peek.get()
    if not self.ready_peek.get():
        self.ui_peek_until = 0.0
    self.cfg['throw_seconds'] = ui_number(self.throw_seconds.get(), 0, 20, 2)
    self.save()


def ui_build_timer_settings(self, cards):
    """Quadro RECARGA na aba Configuracoes."""
    box = cards.card('RECARGA')
    row = self.ui_line(box, (2, 2))
    self.label(row, 'Segundos até lançar a estratégia', INK, ('Segoe UI', 9)).pack(side='left')
    self.ui_info(row, 'Tempo médio entre o fim das setas e você jogar a estratégia no chão. Soma com o tempo de '
                      'chegada de cada estratégia antes de a recarga começar.').pack(side='left', padx=5)
    self.ui_spin(row, self.throw_seconds, 0, 20, 1, self.ui_reset_changed, lock=False).pack(side='right')
    self.ui_switch(box, 'Acertar a recarga pela tela do jogo', self.read_game, self.ui_reset_changed, lock=False,
                   tip='Com o menu de estratégias aberto, o programa lê o tempo que o jogo mostra (T-06:41) e acerta a '
                       'contagem. Vale para modificadores de missão e para estratégias chamadas à mão.\n'
                       'Lê só o canto da tela do jogo, com os atalhos ativos. Nada é salvo nem enviado.').pack(anchor='w', pady=(4, 0))
    self.ui_fact(box, 'Última leitura', self.ui_read_var)
    self.ui_switch(box, 'Mostrar o overlay quando uma recarga terminar', self.ready_peek, self.ui_reset_changed, lock=False,
                   tip='Com o overlay desligado, ele aparece sozinho quando uma estratégia fica pronta, pisca a linha dela em '
                       'verde e some depois de 5 segundos.\nVale para as estratégias que o overlay mostra. Com o overlay '
                       'ligado, nada muda.').pack(anchor='w', pady=(4, 0))
    self.ui_switch(box, 'Zerar recargas ao confirmar a captura', self.reset_on_capture, self.ui_reset_changed, lock=False,
                   tip='A captura só funciona na tela de equipamento, então uma missão nova vai começar: as contagens da '
                       'anterior são zeradas e as Águias voltam com todos os usos.').pack(anchor='w', pady=(4, 0))
    self.ui_switch(box, 'Zerar recargas por comando de voz', self.reset_voice_enabled, self.ui_reset_changed,
                   tip='Fale o comando abaixo (por exemplo, no fim da partida) para zerar todas as contagens e '
                       'devolver os usos das Águias. Vale na próxima vez que a voz for ativada.\n'
                       'Use palavras comuns em português: o modelo de voz não conhece algumas, como "resetar", '
                       'e aí o comando nunca é reconhecido.').pack(anchor='w', pady=(4, 0))
    row = self.ui_line(box, (2, 2))
    self.label(row, 'Comando de voz', INK, ('Segoe UI', 9)).pack(side='left')
    entry = self.entry(row, self.reset_phrase, GOLD)
    entry.configure(width=18)
    entry.pack(side='right')
    entry.bind('<FocusOut>', self.ui_reset_changed)
    entry.bind('<Return>', self.ui_reset_changed)
    self.ui_reset_entry = entry
    UiButton(box, 'Zerar recargas agora', self.ui_timers_reset, width=190, height=30).pack(anchor='w', pady=(6, 0))
