

# ---------------------------------------------------------------- perfis de combate

def ui_number(value, low, high, default):
    try:
        return max(low, min(high, int(value)))
    except (TypeError, ValueError, OverflowError):
        return default


def ui_slot_clean(slot, fallback):
    """Copia de um slot so com os campos conhecidos e validos."""
    slot = slot if isinstance(slot, dict) else {}
    code = str(slot.get('code', ''))
    mod, key = ui_number(slot.get('mod'), 0, 7, 0), ui_number(slot.get('key'), 0, 255, 0)
    return dict(
        mod=mod if valid_key(mod, key) else 0, key=key if valid_key(mod, key) else 0,
        code=code if len(code) <= 32 and set(code) <= set(ARROWS) else '',
        phrase=str(slot.get('phrase', '')), strategy=str(slot.get('strategy') or fallback),
        interval=clamp_interval(slot.get('interval', 50)))


def profile_data(self):
    return dict(slots=[ui_slot_clean(s, CATALOG[0][0]) for s in self.slots[:10]],
                overlay_loadout=list(self.cfg.get('overlay_loadout') or []))


def ui_profiles_start(self):
    """Na primeira abertura, a configuracao atual vira o perfil 'Configuracao padrao'."""
    profiles = self.cfg.get('profiles')
    if not isinstance(profiles, dict):
        profiles = {}
    profiles = {str(k): v for k, v in profiles.items()
                if isinstance(v, dict) and isinstance(v.get('slots'), list) and len(v['slots']) == 10}
    if not profiles:
        profiles[UI_DEFAULT_PROFILE] = self.profile_data()
    self.cfg['profiles'] = profiles
    if self.cfg.get('profile') not in profiles:
        self.cfg['profile'] = next(iter(profiles))


def profile_dirty(self):
    saved = self.cfg['profiles'][self.cfg['profile']]['slots']
    return any(ui_slot_clean(a, CATALOG[0][0]) != ui_slot_clean(b, CATALOG[0][0]) for a, b in zip(saved, self.slots))


def profile_refresh(self):
    self.ui_profile_box.configure(values=list(self.cfg['profiles']))
    self.ui_profile_var.set(self.cfg['profile'])
    self.ui_dirty.configure(text='● não salvo' if self.profile_dirty() else '')


def profile_locked(self):
    if self.active or self.capture_busy:
        self.profile_refresh()
        self.status.config(text='Pause os atalhos para mexer nos perfis.')
        return True
    return False


def profile_save(self):
    if self.profile_locked():
        return
    self.cfg['profiles'][self.cfg['profile']] = self.profile_data()
    self.save()
    self.profile_refresh()
    self.status.config(text='Perfil "%s" salvo.' % self.cfg['profile'])


def profile_apply(self, name):
    """Carrega os slots do perfil. Microfone, licenca e demais opcoes globais nao mudam."""
    data = self.cfg['profiles'][name]
    words = self.cfg['voice_by_strategy']
    self.ui_loading = self.bulk_edit = True
    try:
        for i, raw in enumerate(data['slots']):
            slot = ui_slot_clean(raw, CATALOG[0][0])
            if slot['strategy'] not in CATALOG_MAP:
                slot['strategy'] = CATALOG[0][0]
            self.slots[i].clear()
            self.slots[i].update(slot)
            if CATALOG_MAP[slot['strategy']][0]:
                words[slot['strategy']] = slot['phrase']
            hv, nv, sv, pv, iv = self.rows[i]
            hv.set(key_name(slot['mod'], slot['key']))
            nv.set(slot['strategy'])
            sv.set(self.show_code(slot['code']))
            pv.set(slot['phrase'])
            iv.set(str(slot['interval']))
        gear = [s['strategy'] for s in self.slots[3:7]]
        ready = len(set(gear)) == 4 and all(CATALOG_MAP[n][0] for n in gear)
        self.cfg['overlay_loadout'] = gear if ready else list(data.get('overlay_loadout') or [])
        self.cfg['profile'] = name
    finally:
        self.ui_loading = self.bulk_edit = False
    self.save()  # persiste e recalcula a linha do Rearmar Aguia
    self.profile_refresh()
    self.status.config(text='Perfil "%s" carregado. Ative os atalhos e a voz para jogar.' % name)


def profile_pick(self, name):
    self.ui_profile_box.selection_clear()
    if self.profile_locked() or name not in self.cfg['profiles']:
        return
    if self.profile_dirty():
        answer = messagebox.askyesnocancel(
            'Perfis', 'O perfil "%s" tem alterações não salvas.\n\nSim: salvar antes de continuar.\n'
            'Não: descartar as alterações.\nCancelar: ficar como está.' % self.cfg['profile'], parent=self.root)
        if answer is None:
            return self.profile_refresh()
        if answer:
            self.cfg['profiles'][self.cfg['profile']] = self.profile_data()
    elif name == self.cfg['profile']:
        return
    self.profile_apply(name)


def profile_new(self):
    if self.profile_locked():
        return
    name = self.ui_ask_name('Novo perfil')
    if name:
        self.cfg['profiles'][name] = self.profile_data()
        self.cfg['profile'] = name
        self.save()
        self.profile_refresh()
        self.status.config(text='Perfil "%s" criado a partir da lista atual.' % name)


def profile_duplicate(self):
    if self.profile_locked():
        return
    current = self.cfg['profile']
    base, number = current[:32] + ' (cópia)', 2
    while base.casefold() in [n.casefold() for n in self.cfg['profiles']]:
        base, number = current[:30] + ' (cópia %d)' % number, number + 1
    name = self.ui_ask_name('Duplicar perfil', base)
    if name:
        self.cfg['profiles'][name] = json.loads(json.dumps(self.cfg['profiles'][current]))
        self.profile_refresh()
        self.save()
        self.profile_pick(name)


def profile_rename(self):
    if self.profile_locked():
        return
    old = self.cfg['profile']
    name = self.ui_ask_name('Renomear perfil', old)
    if name and name != old:
        self.cfg['profiles'] = {name if k == old else k: v for k, v in self.cfg['profiles'].items()}
        self.cfg['profile'] = name
        self.save()
        self.profile_refresh()


def profile_delete(self):
    if self.profile_locked():
        return
    name = self.cfg['profile']
    if len(self.cfg['profiles']) == 1:
        messagebox.showinfo('Perfis', 'Este é o único perfil. Crie outro antes de excluir.', parent=self.root)
        return
    if not messagebox.askyesno('Excluir perfil', 'Excluir o perfil "%s"?\n\nAs estratégias, os atalhos, os comandos de voz e os '
                               'intervalos guardados nele serão perdidos.' % name, icon='warning', default='no', parent=self.root):
        return
    del self.cfg['profiles'][name]
    self.profile_apply(next(iter(self.cfg['profiles'])))


def profile_menu(self):
    menu = tk.Menu(self.root, tearoff=False, bg=FIELD, fg=INK, activebackground='#725c18', activeforeground='#ffffff',
                   bd=0, font=('Segoe UI', 10))
    for text, command in (('Novo perfil…', self.profile_new), ('Duplicar…', self.profile_duplicate),
                          ('Renomear…', self.profile_rename), ('Excluir…', self.profile_delete)):
        menu.add_command(label=text, command=command)
    w = self.ui_profile_more
    menu.tk_popup(w.winfo_rootx(), w.winfo_rooty() + w.winfo_height() + 2)


# ---------------------------------------------------------------- overlay

def overlay_style(cfg):
    raw = cfg.get('overlay_style')
    raw = raw if isinstance(raw, dict) else {}
    style = dict(UI_OVERLAY_DEFAULT)
    style['scale'] = ui_number(raw.get('scale'), 70, 160, 100)
    style['alpha'] = ui_number(raw.get('alpha'), 30, 100, 88)
    if raw.get('theme') in UI_OVERLAY_THEMES:
        style['theme'] = raw['theme']
    if raw.get('layout') in UI_OVERLAY_LAYOUTS:
        style['layout'] = raw['layout']
    for key in ('title', 'icon', 'name', 'phrase', 'arrows', 'base', 'extras', 'cooldown', 'ready'):
        if isinstance(raw.get(key), bool):
            style[key] = raw[key]
    if not (style['icon'] or style['name'] or style['phrase'] or style['arrows']):
        style['name'] = True
    return style


def overlay_draw(app, parent, items, style):
    """Monta o conteudo do overlay. Usado pela janela do jogo e pela pre-visualizacao."""
    k = style['scale'] / 100
    px = lambda n: max(1, round(n * k))
    font = lambda n, *more: ('Segoe UI', max(6, round(n * k)), *more)
    colors = UI_OVERLAY_THEMES[style['theme']]
    panel = tk.Frame(parent, bg=colors['bg'], padx=px(8), pady=px(6), highlightthickness=1,
                     highlightbackground=colors['border'])
    panel.pack(fill='both', expand=True)
    side = style['layout'] == 'Horizontal'  # lado a lado, para a borda de cima ou de baixo da tela
    if style['title']:
        if side:
            tk.Label(panel, text='ESTRATÉGIAS\n/  VOZ', bg=colors['bg'], fg=GOLD, font=font(8, 'bold'),
                     justify='left').pack(side='left', padx=(0, px(6)))
        else:
            tk.Label(panel, text='ESTRATÉGIAS  /  VOZ', bg=colors['bg'], fg=GOLD, font=font(9, 'bold'),
                     anchor='w').pack(fill='x', pady=(0, px(5)))
    real = parent is not getattr(app, 'ui_sample', None)  # a previa nao conta nem pisca
    if real and app.ui_mute_visible():
        mute = tk.Label(panel, text='VOZ\nMUDA' if side else 'VOZ MUDA', bg='#8f2a20', fg='#ffffff', font=font(9, 'bold'), padx=px(6), pady=px(3))
        mute.pack(side='left', fill='y', padx=(0, px(4))) if side else mute.pack(fill='x', pady=(0, px(4)))
    for name, phrase, code in items:
        row = tk.Frame(panel, bg=colors['row'], padx=px(5), pady=px(4))
        if side:
            row.pack(side='left', fill='y', padx=px(2))
        else:
            row.pack(fill='x', pady=px(2))
        if real and hasattr(app, 'ui_overlay_rows'):
            app.ui_overlay_rows.append((row, name, colors['row']))
        if style['icon']:
            tk.Label(row, image=app.strategy_icon(name, px(34)), bg=colors['row'], takefocus=False).pack(
                side='left', padx=(0, px(7) if style['name'] or style['phrase'] or style['arrows'] else 0))
        if not (style['name'] or style['phrase'] or style['arrows']):
            continue
        col = tk.Frame(row, bg=colors['row'])
        col.pack(side='left', fill='x', expand=True)
        kw = dict(bg=colors['row'], wraplength=px(118 if side else 166), justify='left', anchor='w')
        cool = ''
        if style.get('cooldown'):
            info = ui_cooldown(name, ui_ship_levels(app.cfg))
            cool = ui_cooldown_cell(info).replace(' ', '\u00a0') if info else ''  # o tempo nao quebra no meio
        if style['name'] or cool:
            title = ([overlay_name(name)] if style['name'] else []) + ([cool] if cool else [])
            tk.Label(col, text='  ·  '.join(title), fg=colors['name'], font=font(8), **kw).pack(fill='x')
        spot, place = row, dict(side='right', padx=(px(8), px(2)), before=col)
        if style['phrase']:
            line = tk.Frame(col, bg=colors['row'])
            line.pack(fill='x')
            label = tk.Label(line, text=phrase or 'Sem comando de voz', fg=GOLD if phrase else MUTED, font=font(11, 'bold'),
                             **kw)
            label.pack(side='left')
            if side:  # lado a lado, o tempo cabe na linha do comando de voz sem alargar tanto o painel
                spot, place = line, dict(side='right', padx=(px(8), 0), before=label)
        if real and (style['name'] or cool or style['phrase']) and hasattr(app, 'ui_overlay_cool'):
            # Contagem da recarga: so aparece enquanto corre (ui_timer_paint, a cada 250 ms).
            timer = tk.Label(spot, text='', bg=colors['row'], padx=0, pady=0, bd=0)
            timer.ui_sizes = (max(8, round((13 if side else 15) * k)), max(7, round(9 * k)))
            app.ui_overlay_cool.append((timer, name, place))
        if style['arrows']:
            tk.Label(col, text=app.show_code(code).replace('  ', ' '), fg=GOLD, font=font(9),
                     **kw).pack(fill='x')
    return panel


def overlay_fit(app, parent, items, style, height, width=1920):
    """Desenha o painel e, se nao couber no jogo (altura, ou largura quando lado a lado), reduz ate caber."""
    style = dict(style)
    side = style['layout'] == 'Horizontal'
    while True:
        panel = overlay_draw(app, parent, items, style)
        # Mede com todos os tempos na tela: o painel nao pode passar da borda quando eles aparecerem.
        timers = [t for t in getattr(app, 'ui_overlay_cool', ()) if t[0].winfo_exists() and str(t[0]).startswith(str(panel) + '.')]
        for label, _, place in timers:
            label.configure(text='0:00' + UI_CHECK, font=ui_timer_font(label.ui_sizes[0]))
            label.pack(**place)
        panel.update_idletasks()
        need, room = (panel.winfo_reqwidth(), width) if side else (panel.winfo_reqheight(), height)
        if need <= room or style['scale'] <= 40:
            panel.ui_scale = style['scale']
            for label, _, _ in timers:
                label.configure(text='')
                label.pack_forget()
            return panel
        panel.destroy()
        style['scale'] = max(40, min(style['scale'] - 4, int(style['scale'] * room / need)))


def overlay_render(self, items):
    """Substitui LoadoutOverlay.render: a mesma janela passiva, com aparencia configuravel."""
    style = overlay_style(self.app.cfg)
    if self.win is None:
        self.win = tk.Toplevel(self.app.root)
        self.win.withdraw()
        self.win.overrideredirect(True)
        self.win.configure(takefocus=False)
        self.win.attributes('-toolwindow', True)
        self.win.attributes('-topmost', True)
    win = self.win
    win.configure(bg=UI_OVERLAY_THEMES[style['theme']]['bg'])
    # Nunca 1.0: o Tk retiraria o modo em camadas, que passive_style religa, e a janela sumiria.
    win.attributes('-alpha', min(0.99, style['alpha'] / 100))
    for child in win.winfo_children():
        child.destroy()
    bounds = self.game_bounds()
    overlay_fit(self.app, win, items, style, bounds[3] - bounds[1] if bounds else 1080,
                bounds[2] - bounds[0] - 24 if bounds else 1896)
    if hasattr(self.app, 'ui_overlay_cool'):
        self.app.ui_timer_paint()  # os tempos que ja estao correndo aparecem junto
    win.update_idletasks()
    self.content = items
    self.position = None


def overlay_items(cfg, slots):
    """Itens do overlay: toda linha preenchida da lista atual, venha da captura, do perfil ou da mao.

    As linhas 1 a 3 (Reforco, S.O.S. e Reabastecimento) so entram com a opcao da aba Overlay ligada.
    """
    style = overlay_style(cfg)
    rows = list(slots[0 if style['base'] else 3:7])
    if style['extras']:
        rows += slots[7:10]
    # A linha 11 (Rearmar Aguia) so aparece se alguma Aguia mostrada precisar dela.
    if len(slots) > 10 and any(str(s.get('strategy', '')).startswith('Águia | ') and s.get('code') for s in rows):
        rows += slots[10:]
    return tuple((s.get('strategy') or CATALOG[0][0], str(s.get('phrase', '')).strip(), s['code'])
                 for s in rows if s.get('code'))


def overlay_name(name):
    return 'Personalizada' if name == CATALOG[0][0] else name.split(' | ', 1)[-1]


def ui_build_overlay(self, page):
    scroll = UiScroll(page, BG)
    scroll.pack(fill='both', expand=True)
    cards = UiCards(scroll.body, self)
    cards.pack(fill='both', expand=True)
    style = overlay_style(self.cfg)
    self.ui_style = {k: (tk.BooleanVar if isinstance(v, bool) else tk.StringVar if isinstance(v, str) else tk.IntVar)(
        self.root, v) for k, v in style.items()}

    box = cards.card('EXIBIÇÃO', tip='O painel aparece sobre o jogo, mostra as estratégias da lista atual e não '
                     'recebe cliques. Entram as linhas 4 a 10 preenchidas (por captura, perfil ou à mão) e o Rearmar Águia; '
                     'desligue Linhas 8 a 10 para mostrar só as 4 equipadas.')
    self.ui_switch(box, 'Ativar overlay de estratégias', self.overlay_enabled, self.overlay_changed, lock=False).pack(anchor='w')
    self.ui_switch(box, 'Ligar e desligar por voz', self.overlay_voice_enabled, self.save).pack(anchor='w')
    row = self.ui_line(box, (5, 2))
    self.label(row, 'Palavra ou frase', INK, ('Segoe UI', 9)).pack(side='left')
    phrase = self.entry(row, self.overlay_phrase, INK)
    phrase.configure(width=20)
    phrase.pack(side='right', ipady=3)
    phrase.bind('<FocusOut>', lambda e: self.save())
    phrase.bind('<Return>', lambda e: self.save())
    self.fields.append((phrase, 'normal'))
    row = self.ui_line(box)
    self.label(row, 'Tempo na tela quando chamado por voz (s)', INK, ('Segoe UI', 9)).pack(side='left')
    self.ui_spin(row, self.overlay_seconds, 3, 120, 1, self.ui_overlay_seconds, lock=False).pack(side='right')

    def slider(parent, text, var, low, high, command):
        line = self.ui_line(parent, 1)
        self.label(line, text, INK, ('Segoe UI', 9)).pack(side='left')
        tk.Label(line, textvariable=var, bg=PANEL, fg=GOLD, width=4, anchor='e', font=('Segoe UI', 9, 'bold')).pack(side='right')
        tk.Scale(line, from_=low, to=high, orient='horizontal', variable=var, command=command, showvalue=False, bg=GOLD,
                 activebackground='#ffe15b', troughcolor='#2a2f37', highlightthickness=0, bd=0, sliderrelief='flat',
                 sliderlength=14, width=9, length=185).pack(side='right', pady=4)

    box = cards.card('POSIÇÃO NA TELA DO JOGO')
    slider(box, 'Horizontal (%)', self.overlay_x, 0, 100, self.ui_overlay_changed)
    slider(box, 'Vertical (%)', self.overlay_y, 0, 100, self.ui_overlay_changed)
    row = self.ui_line(box, (5, 0))
    for text, x, y in (('Esquerda', 0, 50), ('Centro', 50, 50), ('Direita', 100, 50), ('Topo', 50, 0)):
        UiButton(row, text, lambda x=x, y=y: self.ui_overlay_place(x, y), width=80, height=28).pack(side='left', padx=(0, 5))

    box = cards.card('APARÊNCIA')
    slider(box, 'Tamanho (%)', self.ui_style['scale'], 70, 160, self.ui_overlay_changed)
    slider(box, 'Opacidade (%)', self.ui_style['alpha'], 30, 100, self.ui_overlay_changed)
    row = self.ui_line(box, (5, 2))
    self.label(row, 'Tema', INK, ('Segoe UI', 9)).pack(side='left')
    theme = ttk.Combobox(row, textvariable=self.ui_style['theme'], values=list(UI_OVERLAY_THEMES), state='readonly', width=16)
    theme.pack(side='right')
    theme.bind('<<ComboboxSelected>>', self.ui_overlay_changed)
    row = self.ui_line(box, (3, 2))
    self.label(row, 'Disposição', INK, ('Segoe UI', 9)).pack(side='left')
    self.ui_info(row, 'Vertical: um embaixo do outro. Horizontal: lado a lado, para a borda de cima da tela. '
                      'Ao trocar, o painel vai para o lugar mais comum de cada uma; depois é só arrastar.').pack(side='left', padx=5)
    layout = ttk.Combobox(row, textvariable=self.ui_style['layout'], values=UI_OVERLAY_LAYOUTS, state='readonly', width=16)
    layout.pack(side='right')
    layout.bind('<<ComboboxSelected>>', self.ui_overlay_layout)
    self.label(box, 'Informações exibidas', MUTED, ('Segoe UI', 9)).pack(anchor='w', pady=(6, 1))
    row = self.ui_line(box, 0)
    for j, (key, text) in enumerate((('title', 'Título'), ('icon', 'Ícone'), ('name', 'Nome'), ('phrase', 'Comando de voz'),
                                     ('arrows', 'Setas'), ('base', 'Linhas 1 a 3'), ('extras', 'Linhas 8 a 10'), ('cooldown', 'Recarga'), ('ready', 'Piscar ao ficar pronta'))):
        self.ui_switch(row, text, self.ui_style[key], self.ui_overlay_changed, lock=False).grid(
            row=j // 3, column=j % 3, sticky='w', padx=(0, 12))

    box = cards.card('PRÉ-VISUALIZAÇÃO', 'right', 'A tela representa o jogo: arraste para posicionar o painel. Abaixo, o '
                     'painel no tamanho real. A opacidade só é vista no jogo.')
    self.ui_overlay_job = self.ui_preview_job = None
    self.ui_preview_busy = False
    self.ui_screen_map = None
    self.ui_screen = canvas = tk.Canvas(box, height=170, bg=PANEL, highlightthickness=0, cursor='fleur')
    canvas.pack(fill='x')
    canvas.bind('<Configure>', self.ui_overlay_soon)
    canvas.bind('<Button-1>', self.ui_overlay_drag)
    canvas.bind('<B1-Motion>', self.ui_overlay_drag)
    self.ui_sample = tk.Frame(box, bg=PANEL, width=440, height=120)
    self.ui_sample.pack_propagate(False)  # tamanho definido a cada desenho; nao acompanha o conteudo enquanto ele e trocado
    self.ui_sample.pack(pady=(8, 4))
    self.ui_sample_note = self.label(box, '', MUTED, ('Segoe UI', 9))
    self.ui_sample_note.configure(wraplength=440, justify='left')
    self.ui_sample_note.pack(anchor='w')
    UiButton(box, 'Restaurar padrão do overlay', self.ui_overlay_reset, width=215, height=30).pack(anchor='w', pady=(6, 0))


def ui_overlay_sample(self):
    """Itens reais; com a lista vazia, as linhas fixas servem de exemplo."""
    items = overlay_items(self.cfg, self.slots)
    if items:
        return items, ''
    items = tuple((s['strategy'], s['phrase'].strip(), s['code']) for s in self.slots[:3] if s['code'])
    return items, 'Exemplo: preencha as linhas 4 a 10 em Operações para ver as suas.'


def ui_overlay_soon(self, event=None):
    """Agrupa os redesenhos pedidos por mudancas de tamanho. So a largura da tela em miniatura importa."""
    if event is not None:
        if getattr(self, 'ui_screen_width', None) == event.width:
            return
        self.ui_screen_width = event.width
    if self.ui_preview_job is None:
        self.ui_preview_job = self.root.after(60, self.ui_overlay_preview)


def ui_overlay_preview(self):
    if self.ui_preview_job is not None:
        self.root.after_cancel(self.ui_preview_job)
        self.ui_preview_job = None
    if self.ui_preview_busy or self.ui_page != 'overlay':
        return
    self.ui_preview_busy = True
    try:
        self.ui_overlay_paint()
    finally:
        self.ui_preview_busy = False


def ui_overlay_paint(self):
    for child in self.ui_sample.winfo_children():
        child.destroy()
    items, note = self.ui_overlay_sample()
    style = overlay_style(self.cfg)
    room = 1896
    if style['layout'] == 'Horizontal':
        # Lado a lado o painel real passa da largura do quadro: a amostra encolhe para caber.
        room = 430  # fixo: medir o quadro faria a amostra e o quadro se redimensionarem um ao outro sem parar
        real = overlay_draw(self, self.ui_sample, items, style)
        real.update_idletasks()
        real_size = (real.winfo_reqwidth(), real.winfo_reqheight())
        real.destroy()
        if real_size[0] > room:
            note = ((note + ' ') if note else '') + 'Amostra reduzida para caber aqui; no jogo fica no tamanho escolhido.'
    panel = overlay_fit(self, self.ui_sample, items, style, 1080, room)
    shown, small = len(items), dict(style, scale=panel.ui_scale)
    while style['layout'] == 'Horizontal' and shown > 1 and panel.winfo_reqwidth() > room:
        # Nem no menor tamanho cabem todas: a amostra mostra as primeiras e avisa quantas ficaram de fora.
        panel.destroy()
        shown -= 1
        panel = overlay_draw(self, self.ui_sample, items[:shown], small)
        panel.update_idletasks()
    if shown < len(items):
        note += ' Na amostra aparecem %d de %d.' % (shown, len(items))
    self.ui_sample_note.configure(text=note)
    panel.pack_configure(fill='none', expand=True)
    panel.update_idletasks()
    size = (max(440, panel.winfo_reqwidth() + 2), panel.winfo_reqheight() + 2)
    if (int(self.ui_sample.cget('width')), int(self.ui_sample.cget('height'))) != size:
        self.ui_sample.configure(width=size[0], height=size[1])
    real_size = real_size if style['layout'] == 'Horizontal' else (panel.winfo_reqwidth(), panel.winfo_reqheight())
    canvas, w = self.ui_screen, self.ui_screen.winfo_width()
    if w < 50:
        return
    # A tela em miniatura equivale a 1920 x 1080.
    h = round(w * 9 / 16)
    if h > 190:
        h = 190
    if int(canvas.cget('height')) != h:
        canvas.configure(height=h)
    k = h / 1080
    sw = round(1920 * k)
    left = (w - sw) // 2
    canvas.delete('all')
    canvas.create_rectangle(left, 1, left + sw, h, outline=MUTED, fill='#0b0f12')
    for line in ((left + sw // 2, 4, left + sw // 2, h - 4), (left + 4, h // 2, left + sw - 4, h // 2)):
        canvas.create_line(*line, fill=EDGE, dash=(3, 4))
    x, y, pw, ph = overlay_position((0, 0, 1920, 1080), *real_size, self.overlay_x.get(), self.overlay_y.get())
    colors = UI_OVERLAY_THEMES[style['theme']]
    canvas.create_rectangle(left + x * k, y * k, left + (x + pw) * k, (y + ph) * k, fill=colors['row'], outline=GOLD)
    canvas.create_text(left + (x + pw / 2) * k, (y + ph / 2) * k, text='PAINEL', fill=GOLD, font=('Segoe UI', 7, 'bold'))
    self.ui_screen_map = (left, k, pw, ph)


def ui_overlay_drag(self, event):
    if self.ui_screen_map is None:
        return
    left, k, pw, ph = self.ui_screen_map
    x = (event.x - left) / k - pw / 2
    y = event.y / k - ph / 2
    self.overlay_x.set(ui_number(round(100 * x / max(1, 1920 - pw)), 0, 100, 0))
    self.overlay_y.set(ui_number(round(100 * y / max(1, 1080 - ph)), 0, 100, 50))
    self.ui_overlay_changed()


def ui_overlay_place(self, x, y):
    self.overlay_x.set(x)
    self.overlay_y.set(y)
    self.ui_overlay_changed()


def ui_overlay_changed(self, _event=None):
    """Aplica na hora e grava uma vez, quando o ajuste para."""
    self.cfg['overlay_style'] = {k: v.get() for k, v in self.ui_style.items()}
    if self.overlay is not None:
        self.overlay.content = None  # redesenha no proximo ciclo do overlay
    if self.ui_overlay_job is not None:
        self.root.after_cancel(self.ui_overlay_job)

    def finish():
        self.ui_overlay_job = None
        self.save()
        if self.ui_page == 'overlay':
            self.ui_overlay_preview()

    self.ui_overlay_job = self.root.after(120, finish)


def ui_overlay_layout(self, _event=None):
    """Trocar a disposicao leva o painel ao lugar comum dela: topo no meio, ou esquerda no meio."""
    if self.ui_style['layout'].get() == 'Horizontal':
        self.ui_overlay_place(50, 0)
    else:
        self.ui_overlay_place(0, 50)


def ui_overlay_seconds(self):
    value = ui_number(self.overlay_seconds.get(), 3, 120, 10)
    if self.overlay_seconds.get() != str(value):
        self.overlay_seconds.set(str(value))
    self.cfg['overlay_voice_seconds'] = value
    self.save()


def ui_overlay_reset(self):
    if not messagebox.askyesno('Restaurar overlay', 'Voltar posição, tamanho, opacidade, tema, informações exibidas e tempo na '
                               'tela ao padrão?\n\nEstratégias, perfis, ações, comandos de voz e licença não são afetados.',
                               parent=self.root):
        return
    for key, value in UI_OVERLAY_DEFAULT.items():
        self.ui_style[key].set(value)
    self.overlay_seconds.set('10')
    self.cfg['overlay_voice_seconds'] = 10
    self.ui_overlay_place(0, 50)


def overlay_changed(self, keep=False):
    """O painel foi ligado ou desligado (chave ou voz)."""
    if self.overlay_timer is not None:
        self.root.after_cancel(self.overlay_timer)
        self.overlay_timer = None
    self.save()
    if not keep:
        self.ui_peek_until = 0.0  # desligou agora: some na hora, mesmo no meio de um aviso
    if not self.overlay_enabled.get() and self.overlay is not None and not self.ui_peek_visible():
        self.overlay.hide()


def toggle_overlay_voice(self):
    """Comando de voz do painel: aparece e some sozinho depois do tempo configurado."""
    seconds = ui_number(self.overlay_seconds.get(), 3, 120, 10)
    if self.overlay_enabled.get():
        self.overlay_enabled.set(False)
        self.overlay_changed()
        self.voice_status.config(text='Overlay desativado.')
        return
    self.overlay_enabled.set(True)

    def expire():
        self.overlay_timer = None
        self.overlay_enabled.set(False)
        self.overlay_changed(keep=True)  # acabou o tempo do comando de voz: nao corta um aviso de pronta
        self.voice_status.config(text='Overlay ocultado após %d segundos.' % seconds)

    self.overlay_timer = self.root.after(seconds * 1000, expire)
    self.save()
    self.voice_status.config(text='Overlay ativado por %d segundos.' % seconds)


# ---------------------------------------------------------------- acoes personalizadas

def ui_build_actions(self, page):
    top = tk.Frame(page, bg=PANEL, padx=12, pady=7, highlightthickness=1, highlightbackground=EDGE)
    top.pack(fill='x', pady=(0, 6))
    tk.Frame(top, bg=GOLD, width=3).pack(side='left', fill='y', padx=(0, 9))
    titles = tk.Frame(top, bg=PANEL)
    titles.pack(side='left')
    head = tk.Frame(titles, bg=PANEL)
    head.pack(anchor='w')
    self.label(head, 'Ações personalizadas', INK, ('Segoe UI', 12, 'bold')).pack(side='left')
    self.ui_info(head, 'Cada ação envia uma tecla ou uma combinação quando você diz o comando ou usa o atalho.\n'
                       'Exemplos: Curar → V; Salvar clipe → Alt+F10.').pack(side='left', padx=6)
    self.ui_action_count = self.label(titles, '', MUTED, ('Segoe UI', 9))
    self.ui_action_count.pack(anchor='w')
    self.ui_action_buttons = {}
    for key, text, command, width, primary in (('delete', 'Excluir', self.action_delete, 90, False),
                                               ('test', 'Testar (3 s)', self.action_test, 115, False),
                                               ('new', 'Nova ação', self.action_new, 115, True)):
        w = UiButton(top, text, command, primary=primary, width=width, height=32)
        w.pack(side='right', padx=(6, 0))
        self.ui_action_buttons[key] = w
        self.fields.append((w, 'normal'))
    UiTip(self.ui_action_buttons['test'], 'Envia a tecla em 3 segundos. Deixe a janela do jogo em foco.')

    editor = tk.Frame(page, bg=PANEL, padx=12, pady=8, highlightthickness=1, highlightbackground=EDGE)
    editor.pack(side='bottom', fill='x', pady=(6, 0))
    self.ui_action_title = self.label(editor, '', GOLD, ('Segoe UI', 10, 'bold'))
    self.ui_action_title.pack(anchor='w')
    grid = tk.Frame(editor, bg=PANEL)
    grid.pack(fill='x', pady=(4, 2))
    self.ui_action_vars = {k: tk.StringVar(self.root) for k in ('phrase', 'output', 'hot', 'interval')}
    self.ui_action_index, self.ui_action_draft = None, None
    phrase = self.entry(grid, self.ui_action_vars['phrase'], INK)
    output = self.entry(grid, self.ui_action_vars['output'], GOLD, True)
    hot = self.entry(grid, self.ui_action_vars['hot'], INK, True)
    interval = self.ui_spin(grid, self.ui_action_vars['interval'], 10, 500, 5, lambda: None, width=6)
    for j, (title, weight, w, tip) in enumerate((
            ('Comando de voz', 3, phrase, 'Palavra ou frase. Pode ficar vazio se houver atalho.'),
            ('Tecla a enviar', 2, output, 'Clique e pressione a tecla, sozinha ou combinada (Alt+F10). Botão direito limpa.'),
            ('Atalho opcional', 2, hot, 'Clique e pressione a combinação. Backspace limpa.'),
            ('Intervalo (ms)', 0, interval, 'Tempo em que a tecla fica pressionada.'))):
        grid.columnconfigure(j, weight=weight, uniform='a' if weight else '')
        self.label(grid, title, MUTED, ('Segoe UI', 9)).grid(row=0, column=j, sticky='w', padx=3)
        w.grid(row=1, column=j, sticky='nsew', padx=3, pady=2, ipady=4)
        UiTip(w, tip)
    mods = tk.Frame(grid, bg=PANEL)
    mods.grid(row=2, column=1, sticky='w', padx=3)
    self.ui_action_mods = {}
    for bit, _, name in UI_COMBO:
        var = self.ui_action_mods[bit] = tk.BooleanVar(self.root, False)
        w = ttk.Checkbutton(mods, text=name, variable=var, command=self.action_output_mods, style='OpsSwitch.TCheckbutton')
        w.pack(side='left', padx=(0, 10))
        UiTip(w, 'Marque para enviar %s junto com a tecla. Útil quando outro programa pega a combinação antes de ela '
                 'chegar aqui.' % name)
        self.fields.append((w, 'normal'))
    self.fields.extend([(phrase, 'normal'), (output, 'readonly'), (hot, 'readonly')])
    self.ui_action_phrase = phrase
    output.bind('<KeyPress>', self.action_output)
    output.bind('<Button-3>', lambda e: self.action_output(None))
    hot.bind('<KeyPress>', self.action_hot)
    phrase.bind('<Return>', lambda e: self.action_save())
    row = self.ui_line(editor, (4, 0))
    save = UiButton(row, 'Salvar ação', self.action_save, primary=True, width=125, height=30)
    save.pack(side='right')
    undo = UiButton(row, 'Descartar', lambda: self.action_show(self.ui_action_index), width=100, height=30)
    undo.pack(side='right', padx=6)
    self.fields.extend([(save, 'normal'), (undo, 'normal')])
    self.ui_action_note = self.label(row, '', MUTED, ('Segoe UI', 9))
    self.ui_action_note.pack(side='left')

    box = tk.Frame(page, bg=FIELD, highlightthickness=1, highlightbackground=EDGE)
    box.pack(fill='both', expand=True)
    self.ui_action_list = tree = ttk.Treeview(box, columns=('output', 'hot', 'interval'), show='tree headings',
                                              selectmode='browse', style='OpsList.Treeview', height=4)
    for key, title, width, stretch in (('#0', 'COMANDO DE VOZ', 300, True), ('output', 'TECLA', 150, False),
                                       ('hot', 'ATALHO', 170, False), ('interval', 'ms', 70, False)):
        tree.heading(key, text=title, anchor='w')
        tree.column(key, width=width, minwidth=60, stretch=stretch, anchor='w')
    bar = ttk.Scrollbar(box, orient='vertical', style='Ops.Vertical.TScrollbar', command=tree.yview)

    def moved(first, last):
        bar.set(first, last)
        if float(first) <= 0 and float(last) >= 1:
            bar.pack_forget()
        else:
            bar.pack(side='right', fill='y', before=tree)

    tree.configure(yscrollcommand=moved)
    tree.pack(side='left', fill='both', expand=True)
    tree.bind('<<TreeviewSelect>>', self.action_select)
    self.action_list()
    used = self.action_used()
    self.action_show(used[0] if used else None)


def action_used(self):
    return [i for i, a in enumerate(self.actions) if a['output'] or a['phrase'].strip() or a['key']]


def action_list(self):
    tree, used = self.ui_action_list, self.action_used()
    tree.delete(*tree.get_children())
    for i in used:
        a = self.actions[i]
        tree.insert('', 'end', iid=str(i), text='  ' + (a['phrase'] or '(sem comando de voz)'),
                    values=(ui_action_name(a) or '—', key_name(a['mod'], a['key']) or '—', a['interval']))
    self.ui_action_count.configure(text='%d de %d cadastradas' % (len(used), ACTION_COUNT))
    if self.ui_action_index in used:
        tree.selection_set(str(self.ui_action_index))


def action_show(self, i):
    """Mostra uma acao no editor. A acao so muda de verdade em action_save."""
    self.ui_action_index = i
    a = dict(self.actions[i]) if i is not None else None
    self.ui_action_draft = a
    v = self.ui_action_vars
    v['phrase'].set(a['phrase'] if a else '')
    v['hot'].set(key_name(a['mod'], a['key']) if a else '')
    v['interval'].set(str(a['interval']) if a else '50')
    tree = self.ui_action_list
    if i is None:
        self.action_output_show()
        self.ui_action_title.configure(text='NENHUMA AÇÃO SELECIONADA')
        self.ui_action_note.configure(text='Clique em Nova ação para começar.', fg=MUTED)
        tree.selection_set(())
        return
    exists = tree.exists(str(i))
    self.ui_action_title.configure(text='EDITAR AÇÃO' if exists else 'NOVA AÇÃO')
    self.ui_action_note.configure(text='', fg=MUTED)
    self.action_output_show()
    if exists and tree.selection() != (str(i),):
        tree.selection_set(str(i))
    elif not exists:
        tree.selection_set(())


def action_changed(self):
    if self.ui_action_index is None:
        return False
    now = dict(self.ui_action_draft, phrase=self.ui_action_vars['phrase'].get().strip(),
               interval=clamp_interval(self.ui_action_vars['interval'].get()))
    return now != dict(self.actions[self.ui_action_index], phrase=self.actions[self.ui_action_index]['phrase'].strip())


def action_leave(self):
    """Antes de sair de uma acao com mudancas: salvar, descartar ou ficar. True = pode sair."""
    if not self.action_changed():
        return True
    answer = messagebox.askyesnocancel('Ações personalizadas', 'Esta ação tem alterações não salvas.\n\nSim: salvar.\n'
                                       'Não: descartar.', parent=self.root)
    return self.action_save() if answer else answer is False


def action_select(self, _event=None):
    chosen = self.ui_action_list.selection()
    if not chosen or int(chosen[0]) == self.ui_action_index:
        return
    target = int(chosen[0])
    if self.action_leave():
        self.action_show(target)
    else:
        current = str(self.ui_action_index)
        self.ui_action_list.selection_set(current if self.ui_action_list.exists(current) else ())


def action_new(self):
    if self.active or not self.action_leave():
        return
    free = [i for i in range(ACTION_COUNT) if i not in self.action_used()]
    if not free:
        messagebox.showinfo('Ações personalizadas', 'As %d ações já estão em uso. Exclua uma para criar outra.' % ACTION_COUNT,
                            parent=self.root)
        return
    self.action_show(free[0])
    self.ui_action_vars['interval'].set(str(self.cfg['default_interval']))
    self.ui_action_phrase.focus_set()


def action_warn(self, text):
    self.ui_action_note.configure(text=text, fg=UI_ERR)


def action_hot(self, event):
    if event.keysym == 'Tab':
        return None
    if self.active or self.ui_action_index is None:
        return 'break'
    if event.keysym in ('BackSpace', 'Delete'):
        m = k = 0
    else:
        k = event.keycode
        m = (2 if down(17) else 0) | (1 if down(18) else 0) | (4 if down(16) else 0)
        if not valid_key(m, k):
            return 'break'
        taken = any(s['code'] and (s['mod'], s['key']) == (m, k) for s in self.slots) or any(
            a['output'] and (a['mod'], a['key']) == (m, k) for i, a in enumerate(self.actions) if i != self.ui_action_index)
        if (m, k) == (2, 122):
            return self.action_warn('Ctrl+F11 está reservado para captura.') or 'break'
        if m in (0, 2) and k in (37, 38, 39, 40):
            return self.action_warn('Setas simples e Ctrl+seta são usadas nas sequências.') or 'break'
        if self.ptt.get() and ptt_conflict(k, self.ptt_key):
            return self.action_warn('Tecla reservada para falar.') or 'break'
        if taken:
            return self.action_warn('Atalho já utilizado. Escolha outro.') or 'break'
    self.ui_action_draft.update(mod=m, key=k)
    self.ui_action_vars['hot'].set(key_name(m, k))
    self.ui_action_note.configure(text='', fg=MUTED)
    return 'break'


def action_save(self):
    if self.active or self.ui_action_index is None:
        return False
    a = dict(self.ui_action_draft, phrase=self.ui_action_vars['phrase'].get().strip(),
             interval=clamp_interval(self.ui_action_vars['interval'].get()))
    if not a['output']:
        self.action_warn('Escolha a tecla a enviar.')
        return False
    if not a['phrase'] and not a['key']:
        self.action_warn('Defina um comando de voz ou um atalho.')
        return False
    clash = self.ui_action_clash(a)
    if clash:
        self.action_warn(clash)
        return False
    i = self.ui_action_index
    self.actions[i].update(a)
    self.save()
    self.action_list()
    self.action_show(i)
    self.status.config(text='Ação "%s" salva.' % (a['phrase'] or key_name(a['mod'], a['key'])))
    return True


def action_delete(self):
    i = self.ui_action_index
    if self.active or i is None or i not in self.action_used():
        return
    a = self.actions[i]
    if not messagebox.askyesno('Excluir ação', 'Excluir a ação "%s"?' % (a['phrase'] or key_name(a['mod'], a['key'])),
                               icon='warning', default='no', parent=self.root):
        return
    a.update(phrase='', output=0, output_mod=0, mod=0, key=0, interval=50)
    self.save()
    self.action_list()
    used = self.action_used()
    self.action_show(used[0] if used else None)
    self.status.config(text='Ação excluída.')


def action_test(self):
    """Envia a tecla da acao salva depois de 3 s, com o mesmo executor usado durante o jogo."""
    i = self.ui_action_index
    if self.active or self.capture_busy or i is None:
        return
    if self.action_changed():
        return self.action_warn('Salve a ação antes de testar.')
    if not self.actions[i]['output']:
        return self.action_warn('Escolha a tecla a enviar.')
    if hasattr(self, 'license_session'):
        try:
            self.license_session.check()
        except (ValueError, OSError):
            return
    if self.worker and self.worker.is_alive():
        return self.status.config(text='Aguarde a sequência em andamento.')
    results, action = queue.Queue(), dict(self.actions[i])
    cancel = threading.Event()

    def send():
        if self.active or self.capture_busy:
            return self.status.config(text='Teste cancelado.')
        self.worker = threading.Thread(target=execute_action, args=(action, cancel, results.put, 0), daemon=True)
        self.worker.start()
        self.root.after(100, wait)

    def wait():
        try:
            self.status.config(text='Teste: ' + str(results.get_nowait()))
        except queue.Empty:
            self.root.after(100, wait)

    self.status.config(text='%s será enviada em 3 segundos. Deixe o jogo em foco.' % ui_action_name(action))
    self.root.after(3000, send)


# ---------------------------------------------------------------- persistencia e captura

def save(self):
    """Grava a configuracao. Toda edicao da lista passa por aqui, entao a linha 11 e recalculada aqui."""
    if self.ui_loading:
        return
    sync = getattr(self, 'sync_rearm', None)
    if sync is not None:
        sync()
    UI_SHIFT['on'] = self.shift_send.get()
    refresh = getattr(self, 'ui_cooldown_refresh', None)
    if refresh is not None:
        refresh()
    try:
        self.cfg.update(
            auto=self.auto.get(), voice=self.voice.get(),
            confidence=max(0, min(100, int(self.conf.get()))),
            auto_import=self.auto_import.get(), ptt=self.ptt.get(), ptt_key=self.ptt_key,
            capture_voice_phrase=self.capture_phrase.get(),
            capture_voice_enabled=self.capture_enabled.get(),
            capture_voice_ptt_only=self.capture_ptt_only.get(),
            # Painel temporario (chamado por voz) nao e salvo como ligado.
            overlay_enabled=self.overlay_enabled.get() and self.overlay_timer is None,
            overlay_voice_enabled=self.overlay_voice_enabled.get(),
            overlay_voice_phrase=self.overlay_phrase.get(),
            overlay_x=self.overlay_x.get(), overlay_y=self.overlay_y.get(),
            auto_confirm=self.auto_confirm.get(), capture_sound=self.capture_sound.get(),
            capture_volume=ui_number(self.capture_volume.get(), 5, 100, 80), shift_send=self.shift_send.get(), update_auto=self.update_auto.get(), ui_show_ms=self.show_ms.get(),
            ui_compact=self.compact.get(), ui_keep_window=self.keep_window.get())
        if self.ui_geometry:
            self.cfg['ui_window'] = list(self.ui_geometry) if self.keep_window.get() else None
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        tmp = CONFIG.with_suffix('.tmp')
        # load_config so aceita o arquivo com exatamente 10 slots.
        tmp.write_text(json.dumps(dict(self.cfg, slots=self.slots[:10]), ensure_ascii=False, indent=2), encoding='utf-8')
        tmp.replace(CONFIG)
    except (OSError, ValueError) as e:
        self.status.config(text='Falha ao salvar: ' + str(e))


def apply_equipped(self, names):
    """Aplica os equipamentos confirmados na captura nas linhas 4 a 7."""
    saved = self.cfg['voice_by_strategy']
    for s in self.slots:
        n = s['strategy']
        if n in CATALOG_MAP and CATALOG_MAP[n][0]:
            saved[n] = s['phrase']
    self.bulk_edit = True
    try:
        for i, name in enumerate(names, 3):
            c, p = CATALOG_MAP[name]
            self.slots[i].update(strategy=name, code=c)
            self.rows[i][1].set(name)
            self.rows[i][2].set(self.show_code(c))
            self.rows[i][3].set(saved.get(name, p))
    finally:
        self.bulk_edit = False
    self.cfg['overlay_loadout'] = list(names)
    self.save()
    note = ' Rearmar Águia na linha 11.' if len(self.slots) > 10 else ''
    if self.reset_on_capture.get() and (self.ui_timers or self.ui_eagle_left):
        self.ui_timers_reset()  # a captura so funciona na tela de equipamento: vai comecar outra missao
        note += ' Recargas zeradas.'
    self.status.config(text='Equipamento atualizado nas linhas 4–7.' + note + ' Ative os atalhos e a voz para jogar.')
    if self.capture_resume:
        self.capture_resume = False
        self.root.after_idle(self.resume_after_capture)


def activation_error(self, detail):
    self.ui_error = True
    ui_original_activation_error(self, detail)


