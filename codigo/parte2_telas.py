

# ---------------------------------------------------------------- construcao da janela

def app_init(self, root):
    """Substitui App.__init__. O bloco de estado e os servicos sao os do original, na mesma ordem."""
    # --- estado (igual ao original) ---
    self.root = root
    ui_font_load(root)
    self.cfg = load_config()
    self.slots = self.cfg['slots']
    self.actions = action_slots(self.cfg.get('actions'))
    self.cfg['actions'] = self.actions
    self.actions_dialog = None
    for s in self.slots:
        s['interval'] = clamp_interval(s.get('interval', 50))
    self.active = False
    self.worker = self.hot_thread = self.voice_proc = None
    self.generation = 0
    self.events = queue.Queue()
    self.cancel = threading.Event()
    self.voice_ready = False
    self.voice_deadline = 0
    self.fields, self.rows = [], []
    self.meter_proc = None
    self.meter_events = queue.Queue()
    self.meter_deadline = 0
    self.ptt_dialog = None
    self.macro_gate_name = 'Local\\HelldiversOP_Macro_' + str(os.getpid()) + '_' + str(time.monotonic_ns())
    self.macro_gate = kernel32.CreateEventW(None, True, False, self.macro_gate_name) if kernel32 is not None else None
    if kernel32 is not None and not self.macro_gate:
        raise OSError('Falha ao criar sincronização de voz.')
    root.title('Helldivers OP — by Sarti | ' + UI_VERSION)
    self.cfg.pop('icon_regions', None)
    self.cfg.pop('capture_size', None)
    self.cfg.setdefault('voice_by_strategy', {})
    for slot in self.slots:
        if slot['strategy'] in CATALOG_MAP and CATALOG_MAP[slot['strategy']][0]:
            self.cfg['voice_by_strategy'][slot['strategy']] = slot['phrase']
    self.capture_busy = self.bulk_edit = self.capture_resume = False
    self.ui_capture_keep, self.ui_capture_fore = False, None
    self.capture_global, self.capture_previous = False, 'normal'
    root.withdraw = self.ui_withdraw  # a captura original sempre esconde a janela; aqui ela pode ficar
    self.capture_job = None
    self.license_dialog_open = False
    self.capture_stop = threading.Event()
    self.capture_events = queue.Queue()
    get = self.cfg.get
    self.auto_import = tk.BooleanVar(root, False)
    self.overlay_enabled = tk.BooleanVar(root, bool(get('overlay_enabled', True)))
    self.overlay = None
    self.overlay_timer = None
    self.overlay_voice_enabled = tk.BooleanVar(root, bool(get('overlay_voice_enabled', True)))
    self.overlay_phrase = tk.StringVar(root, str(get('overlay_voice_phrase', DEFAULT_OVERLAY_VOICE)))
    self.overlay_x = tk.IntVar(root, overlay_percent(get('overlay_x'), 0))
    self.overlay_y = tk.IntVar(root, overlay_percent(get('overlay_y'), 50))
    self.capture_phrase = tk.StringVar(root, str(get('capture_voice_phrase', DEFAULT_CAPTURE_VOICE)))
    self.capture_enabled = tk.BooleanVar(root, bool(get('capture_voice_enabled', False)))
    self.capture_ptt_only = tk.BooleanVar(root, bool(get('capture_voice_ptt_only', False)))
    self.auto = tk.BooleanVar(root, self.cfg['auto'])
    self.voice = tk.BooleanVar(root, self.cfg['voice'])
    self.test = tk.BooleanVar(root, False)
    self.conf = tk.StringVar(root, str(self.cfg['confidence']))
    self.ptt = tk.BooleanVar(root, bool(get('ptt', False)))
    self.ptt_key = get('ptt_key', 121)
    if not valid_ptt(self.ptt_key):
        self.ptt_key = 121
    self.ptt_var = tk.StringVar(root, ptt_name(self.ptt_key))
    self.device_var = tk.StringVar(root, 'Padrão do Windows')
    self.devices = {'Padrão do Windows': None}
    self.strategy_images = {}

    # --- preferencias novas (chaves que a 1.2 ignora e preserva) ---
    self.auto_confirm = tk.BooleanVar(root, bool(get('auto_confirm', True)))
    self.capture_sound = tk.BooleanVar(root, bool(get('capture_sound', True)))
    self.capture_volume = tk.IntVar(root, ui_number(get('capture_volume', 80), 5, 100, 80))
    self.ready_sound = tk.BooleanVar(root, bool(get('ready_sound', True)))
    self.ready_volume = tk.IntVar(root, ui_number(get('ready_volume', 80), 5, 100, 80))
    self.throw_seconds = tk.IntVar(root, ui_number(get('throw_seconds', 2), 0, 20, 2))
    self.reset_voice_enabled = tk.BooleanVar(root, bool(get('reset_voice_enabled', True)))
    self.reset_phrase = tk.StringVar(root, str(get('reset_voice_phrase', DEFAULT_RESET_VOICE)))
    UI_RESET.update(on=self.reset_voice_enabled.get(), phrase=self.reset_phrase.get())
    self.reset_on_capture = tk.BooleanVar(root, bool(get('reset_on_capture', True)))
    self.read_game = tk.BooleanVar(root, bool(get('read_game', True)))
    self.ready_peek = tk.BooleanVar(root, bool(get('ready_peek', True)))
    self.ui_read_var = tk.StringVar(root, '—')
    self.ui_mute_start()
    self.shift_send = tk.BooleanVar(root, bool(get('shift_send', True)))
    self.update_auto = tk.BooleanVar(root, bool(get('update_auto', True)))
    UI_SHIFT['on'] = self.shift_send.get()
    self.show_ms = tk.BooleanVar(root, bool(get('ui_show_ms', True)))
    self.compact = tk.BooleanVar(root, bool(get('ui_compact', False)))
    self.keep_window = tk.BooleanVar(root, bool(get('ui_keep_window', True)))
    self.default_interval = tk.StringVar(root, str(clamp_interval(get('default_interval', 50))))
    self.cfg['default_interval'] = clamp_interval(self.default_interval.get())
    self.overlay_seconds = tk.StringVar(root, str(ui_number(get('overlay_voice_seconds'), 3, 120, 10)))
    self.ui_loading = False
    self.ui_error = False
    self.ui_geometry = None
    self.ui_pickers = []
    self.ui_total_var = tk.StringVar(root, str(len(CATALOG) - 1))
    self.ui_profiles_start()

    # --- textos atualizados pelos servicos, exibidos em mais de um lugar ---
    self.status = UiText(root, 'Atalhos pausados. Configurações salvas automaticamente.')
    self.voice_status = UiText(root, 'Selecione o dispositivo e clique em Testar microfone.')
    self.last_voice = UiText(root, 'Último comando reconhecido: —')
    self.license_label = UiText(root, '')

    self.ui_styles()
    self.ui_window()

    header = tk.Frame(root, bg=BG, padx=12)
    header.pack(side='top', fill='x', pady=(6, 4))
    self.ui_header(header)

    bottom = tk.Frame(root, bg=PANEL, padx=12)
    bottom.pack(side='bottom', fill='x')
    self.ui_bottom(bottom)

    content = tk.Frame(root, bg=BG, padx=12)
    content.pack(side='top', fill='both', expand=True, pady=(2, 8))
    self.ui_frames = {key: tk.Frame(content, bg=BG) for key, _ in UI_PAGES}
    self.ui_build_ops(self.ui_frames['ops'])
    self.ui_build_voice(self.ui_frames['voz'])
    self.ui_build_overlay(self.ui_frames['overlay'])
    self.ui_build_strategies(self.ui_frames['estrategias'])
    self.ui_build_ship(self.ui_frames['nave'])
    self.ui_build_actions(self.ui_frames['acoes'])
    self.ui_build_config(self.ui_frames['config'])
    self.show_page('ops')
    # Largura minima medida pelo conteudo, com os textos mais longos que ele pode mostrar.
    self.ui_dirty.configure(text='● não salvo')
    self.ui_quick_hot.configure(text='Registrando atalhos')
    root.update_idletasks()
    need = max(header.winfo_reqwidth(), self.ui_top.winfo_reqwidth() + 24)
    root.minsize(max(UI_MIN_SIZE[0], min(need, root.winfo_screenwidth())), UI_MIN_SIZE[1])

    # --- servicos e eventos (igual ao original) ---
    root.report_callback_exception = self.callback_error
    self.voice.trace_add('write', lambda *_: self.update_activation_label())
    self.capture_phrase.trace_add('write', lambda *_: self.save())
    root.bind_all('<MouseWheel>', self.ui_wheel)
    # Sem isto, rolar sobre um seletor trocaria de perfil ou de microfone sem querer.
    root.unbind_class('TCombobox', '<MouseWheel>')
    root.bind('<Configure>', self.ui_track_window, add='+')
    root.protocol('WM_DELETE_WINDOW', self.close)
    root.after(50, self.poll)
    self.save()
    root.after(150, self.refresh_devices)
    self.ui_update_start()
    self.ui_timers_start()
    if sys.platform == 'win32':
        try:
            self.overlay = LoadoutOverlay(self)
            root.after(350, self.overlay.tick)
        except Exception:
            log_activation('Overlay: ' + traceback.format_exc())
    self.capture_thread = threading.Thread(
        target=hotkey_loop, args=([dict(index=20, mod=2, key=122)], self.capture_stop, self.capture_events), daemon=True)
    self.capture_thread.start()
    self.ui_tick()


def ui_styles(self):
    from PIL import Image, ImageDraw, ImageTk
    root = self.root
    root.configure(bg=BG)
    try:
        root.iconbitmap(str(HOME / 'op.ico'))
    except tk.TclError:
        pass
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('TCombobox', fieldbackground=FIELD, background=FIELD, foreground=INK, arrowcolor=GOLD,
                    bordercolor='#475359', lightcolor=FIELD, darkcolor=FIELD, padding=3)
    style.configure('TCheckbutton', background=BG, foreground=INK)
    style.map('TCombobox', fieldbackground=[('readonly', FIELD)], foreground=[('disabled', MUTED), ('readonly', INK)])
    style.configure('Horizontal.TProgressbar', background='#b5ff33', troughcolor='#0b0f12', bordercolor=EDGE,
                    lightcolor='#b5ff33', darkcolor='#7db51f')
    style.configure('Ops.Vertical.TScrollbar', background='#3a4048', troughcolor=BG, bordercolor=BG, lightcolor='#3a4048',
                    darkcolor='#3a4048', arrowcolor=MUTED, gripcount=0, width=9, arrowsize=9)
    style.map('Ops.Vertical.TScrollbar', background=[('active', '#68531c')])
    style.configure('OpsList.Treeview', background=FIELD, fieldbackground=FIELD, foreground=INK, rowheight=27,
                    borderwidth=0, font=('Segoe UI', 10), bordercolor=FIELD, lightcolor=FIELD, darkcolor=FIELD)
    style.configure('OpsList.Treeview.Heading', background='#20242b', foreground=GOLD, font=('Segoe UI', 9, 'bold'),
                    bordercolor=EDGE, lightcolor='#20242b', darkcolor='#20242b', relief='flat')
    style.configure('OpsUser.Treeview', background=FIELD, fieldbackground=FIELD, foreground=INK, rowheight=34,
                    borderwidth=0, font=('Segoe UI', 10), bordercolor=FIELD, lightcolor=FIELD, darkcolor=FIELD)
    style.map('OpsUser.Treeview', background=[('selected', '#725c18')], foreground=[('selected', '#ffffff')])
    style.configure('OpsUser.Treeview.Heading', background='#20242b', foreground=GOLD, font=('Segoe UI', 9, 'bold'),
                    bordercolor=EDGE, lightcolor='#20242b', darkcolor='#20242b', relief='flat')
    style.map('OpsUser.Treeview.Heading', background=[('active', '#2b3039')])
    style.map('OpsList.Treeview.Heading', background=[('active', '#2b3039')])
    style.map('OpsList.Treeview', background=[('selected', '#725c18')], foreground=[('selected', '#ffffff')])
    root.option_add('*TCombobox*Listbox.background', FIELD)
    root.option_add('*TCombobox*Listbox.foreground', INK)
    self.switch_images = []
    for selected in (False, True):
        for disabled in (False, True):
            im = Image.new('RGB', (38, 20), PANEL)
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 2, 30, 17), radius=8,
                                fill=('#806c22' if disabled else GOLD) if selected else '#343943')
            x = 16 if selected else 2
            d.ellipse((x, 3, x + 12, 15), fill='#b1b4b8' if disabled else '#ffffff')
            self.switch_images.append(ImageTk.PhotoImage(im, master=root))
    style.element_create('OpsSwitch.indicator', 'image', self.switch_images[0],
                         ('disabled', 'selected', self.switch_images[3]), ('disabled', self.switch_images[1]),
                         ('selected', self.switch_images[2]), border=0, sticky='w')
    style.layout('OpsSwitch.TCheckbutton', [('Checkbutton.padding', {'sticky': 'nswe', 'children': [
        ('OpsSwitch.indicator', {'side': 'left', 'sticky': ''}), ('Checkbutton.label', {'side': 'left', 'sticky': 'w'})]})])
    style.configure('OpsSwitch.TCheckbutton', background=PANEL, foreground=INK, font=('Segoe UI', 9), padding=2)
    style.map('OpsSwitch.TCheckbutton', background=[('active', PANEL)], foreground=[('disabled', MUTED)])


def ui_header(self, header):
    from PIL import Image, ImageTk
    from tkinter import font as tkfont
    with Image.open(HOME / 'logo.png') as logo:
        logo.thumbnail((52, 44), Image.Resampling.LANCZOS)
        self.logo = ImageTk.PhotoImage(logo, master=self.root)
    available = set(tkfont.families(self.root))
    family = next((x for x in ('Bahnschrift', 'Agency FB', 'Rajdhani') if x in available), 'Segoe UI')
    tk.Label(header, image=self.logo, bg=BG).pack(side='left')
    names = tk.Frame(header, bg=BG)
    names.pack(side='left', padx=(8, 6))
    tk.Label(names, text='HELLDIVERS OP', bg=BG, fg=GOLD, font=(family, 15, 'bold'), pady=0).pack(anchor='w')
    sub = tk.Frame(names, bg=BG)
    sub.pack(anchor='w')
    tk.Label(sub, text='by Sarti', bg=BG, fg=INK, font=('Segoe UI', 9, 'bold'), pady=0).pack(side='left')
    tk.Label(sub, text='v' + UI_VERSION, bg=BG, fg=MUTED, font=('Segoe UI', 9), pady=0).pack(side='left', padx=6)

    self.ui_tabs = {}
    for key, title in UI_PAGES:
        tab = tk.Frame(header, bg=BG, cursor='hand2', takefocus=1, highlightthickness=1, highlightbackground=BG,
                       highlightcolor='#68531c')
        tab.pack(side='left', fill='y')
        inner = tk.Frame(tab, bg=BG, padx=5, pady=8)
        inner.pack(fill='both', expand=True)
        images = {chosen: ui_tab_icon(self.root, key, GOLD if chosen else '#8b929c') for chosen in (False, True)}
        icon = tk.Label(inner, image=images[False], bg=BG)
        icon.pack(side='left', padx=(0, 5))
        text = tk.Label(inner, text=title, bg=BG, font=('Segoe UI', 10, 'bold'))
        text.pack(side='left')
        line = tk.Frame(tab, bg=BG, height=3)
        line.pack(fill='x')
        for w in (tab, inner, icon, text):
            w.bind('<Button-1>', lambda e, k=key: self.show_page(k))
        for event in ('<Return>', '<space>'):
            tab.bind(event, lambda e, k=key: self.show_page(k))
        self.ui_tabs[key] = (tab, icon, text, line, images)


def ui_bottom(self, bottom):
    """Area fixa: mensagem, botao global e barra de status, visiveis em todas as abas."""
    row = tk.Frame(bottom, bg=PANEL)
    row.pack(fill='x', pady=(7, 5))
    box = tk.Frame(row, bg=PANEL, width=330, height=36)
    box.pack(side='right')
    box.pack_propagate(False)
    self.toggle = UiActivation(box, 'ATIVAR ATALHOS E VOZ' if self.voice.get() else 'ATIVAR SOMENTE ATALHOS', self.switch)
    self.toggle.place(x=0, y=0, relwidth=1, relheight=1)
    message = tk.Label(row, textvariable=self.status.var, bg=PANEL, fg=MUTED, font=('Segoe UI', 9), anchor='w',
                       justify='left', height=2)
    message.pack(side='left', fill='x', expand=True, padx=(0, 12))
    ui_wrap(message)
    UiTip(message, lambda: self.status.var.get() if message.winfo_reqheight() > message.winfo_height() or
          len(self.status.var.get()) > 120 else '')

    tk.Frame(bottom, bg=EDGE, height=1).pack(fill='x')
    bar = tk.Frame(bottom, bg=PANEL)
    bar.pack(fill='x', pady=(3, 4))
    self.ui_status = {}

    def item(key, side='left', dot=True):
        cell = tk.Frame(bar, bg=PANEL)
        cell.pack(side=side, padx=(0, 12) if side == 'left' else (12, 0))
        mark = None
        if dot:
            mark = tk.Label(cell, text='●', bg=PANEL, fg=UI_OFF, font=('Segoe UI', 8), pady=0)
            mark.pack(side='left', padx=(0, 3))
        text = tk.Label(cell, bg=PANEL, fg='#c3c9d1', font=('Segoe UI', 8), pady=0)
        text.pack(side='left')
        self.ui_status[key] = (mark, text)
        return cell

    item('license', 'right')
    cell = item('update', 'right')
    for w in (cell,) + self.ui_status['update']:
        w.configure(cursor='hand2')
        w.bind('<Button-1>', lambda e: self.ui_update_offer())
    cell.pack_forget()
    for key in ('hot', 'voice', 'overlay', 'mic'):
        item(key)
    item('interval', dot=False)
    item('last', dot=False)


def ui_build_ops(self, page):
    top = tk.Frame(page, bg=PANEL, padx=12, pady=7, highlightthickness=1, highlightbackground=EDGE)
    top.pack(fill='x', pady=(0, 6))
    self.ui_top = top
    row = tk.Frame(top, bg=PANEL)
    row.pack(fill='x')
    tk.Frame(row, bg=GOLD, width=3).pack(side='left', fill='y', padx=(0, 9))
    titles = tk.Frame(row, bg=PANEL)
    titles.pack(side='left')
    self.label(titles, 'Catálogo de estratégias', INK, ('Segoe UI', 12, 'bold')).pack(anchor='w')
    self.ui_count = self.label(titles, '', MUTED, ('Segoe UI', 9))
    self.ui_count.pack(anchor='w')
    button = UiButton(row, 'Capturar equipamento  (Ctrl+F11)', self.capture_screen, primary=True, width=268, height=34)
    button.pack(side='right')
    UiTip(button, 'Pelo botão: captura em 3 segundos, tempo de voltar ao jogo.\n'
                  'Por Ctrl+F11, em qualquer janela: captura imediata.')

    row = tk.Frame(top, bg=PANEL)
    row.pack(fill='x', pady=(7, 0))
    self.label(row, 'Perfil', MUTED, ('Segoe UI', 9)).pack(side='left', padx=(0, 6))
    self.ui_profile_var = tk.StringVar(self.root, self.cfg['profile'])
    self.ui_profile_box = ttk.Combobox(row, textvariable=self.ui_profile_var, state='readonly', width=22)
    self.ui_profile_box.pack(side='left')
    self.ui_profile_box.bind('<<ComboboxSelected>>', lambda e: self.profile_pick(self.ui_profile_var.get()))
    self.fields.append((self.ui_profile_box, 'readonly'))
    self.ui_profile_save = UiButton(row, 'Salvar', self.profile_save, width=72, height=28)
    self.ui_profile_save.pack(side='left', padx=(6, 4))
    UiTip(self.ui_profile_save, 'Guarda a lista atual neste perfil.\nO ponto amarelo indica alterações ainda não salvas no perfil.')
    more = UiButton(row, 'Perfis ▾', self.profile_menu, width=80, height=28)
    more.pack(side='left')
    self.ui_profile_more = more
    for w in (self.ui_profile_save, more):
        self.fields.append((w, 'normal'))
    self.ui_dirty = self.label(row, '', GOLD, ('Segoe UI', 9))
    self.ui_dirty.pack(side='left', padx=6)

    self.ui_quick_interval = self.label(row, '', MUTED, ('Segoe UI', 9))
    self.ui_quick_interval.pack(side='right')
    UiTip(self.ui_quick_interval, 'Intervalo padrão de execução. Altere em Configurações.')
    self.ui_quick_hot = self.label(row, '', INK, ('Segoe UI', 9))
    self.ui_quick_hot.pack(side='right', padx=(0, 12))
    self.ui_quick_dot = self.label(row, '●', UI_OFF, ('Segoe UI', 9))
    self.ui_quick_dot.pack(side='right', padx=(0, 3))
    self.ui_switch(row, 'Overlay', self.overlay_enabled, self.overlay_changed, lock=False).pack(side='right', padx=(0, 12))
    self.ui_switch(row, 'Voz', self.voice, self.save).pack(side='right', padx=(0, 8))

    self.ui_table = UiScroll(page, PANEL)
    self.ui_table.configure(highlightthickness=1, highlightbackground=EDGE)
    self.ui_table.pack(fill='both', expand=True)
    self.ui_grid = grid = self.ui_table.body
    grid.configure(padx=8, pady=3)
    heads = []
    for j, (title, weight, size) in enumerate((('ATALHO', 0, 104), ('ESTRATÉGIA', 6, 300), ('SEQUÊNCIA', 0, 168),
                                               ('VOZ', 1, 96), ('ms', 0, 62))):
        grid.columnconfigure(j, weight=weight, minsize=size)
        w = self.label(grid, title, MUTED, ('Segoe UI', 8, 'bold'))
        w.grid(row=0, column=j, sticky='w', padx=5, pady=(1, 2))
        heads.append(w)
    self.ui_ms_cells = [heads[4]]

    # Cada linha liga as mesmas variaveis e eventos do original.
    names = ui_catalog_names()
    for i, s in enumerate(self.slots):
        hv = tk.StringVar(self.root, key_name(s['mod'], s['key']))
        sv = tk.StringVar(self.root, self.show_code(s['code']))
        nv = tk.StringVar(self.root, s['strategy'] if s['strategy'] in names else CATALOG[0][0])
        pv = tk.StringVar(self.root, s['phrase'])
        iv = tk.StringVar(self.root, str(clamp_interval(s.get('interval', 50))))
        h = self.entry(grid, hv, INK, True)
        seq = self.entry(grid, sv, GOLD, True)
        p = self.entry(grid, pv, INK)
        p.configure(width=10)  # a coluna cresce com a janela; assim sobra espaco para o nome da estrategia
        combo = StrategyPicker(grid, self, nv, names, lambda i=i: self.choose(i))
        combo.configure(padx=4, pady=0)
        self.ui_pickers.append(combo)
        interval = tk.Spinbox(grid, from_=10, to=500, increment=5, textvariable=iv, width=5, bg=FIELD, fg=INK,
                              disabledbackground=FIELD, buttonbackground=FIELD, insertbackground=INK, relief='flat', bd=0,
                              highlightthickness=1, highlightbackground=EDGE, highlightcolor=GOLD, font=('Segoe UI', 10),
                              command=lambda i=i: self.interval_changed(i))
        for j, w in enumerate((h, combo, seq, p, interval)):
            w.grid(row=i + 1, column=j, sticky='nsew', padx=3, pady=1)
        self.ui_ms_cells.append(interval)
        h.configure(cursor='hand2')
        h.bind('<Button-1>', lambda e, i=i: self.edit_hotkey(i))
        h.bind('<Return>', lambda e, i=i: self.edit_hotkey(i))
        h.bind('<KeyPress>', lambda e, i=i: 'break' if e.keysym == 'Return' else self.capture_hot(e, i))
        seq.bind('<KeyPress>', lambda e, i=i: self.capture_seq(e, i))
        pv.trace_add('write', lambda *_, i=i: self.phrase_changed(i))
        iv.trace_add('write', lambda *_, i=i: self.interval_changed(i))
        UiTip(h, 'Clique para alterar o atalho desta linha.')
        UiTip(combo, lambda w=combo, v=nv: v.get() if w.winfo_reqwidth() > w.winfo_width() else '')
        UiTip(seq, lambda w=seq, v=sv: v.get() if len(v.get()) * 7 > w.winfo_width() else
              'Clique aqui e use as setas do teclado para editar. Backspace apaga.')
        UiTip(p, lambda w=p, v=pv: v.get() if len(v.get()) * 7 > w.winfo_width() else '')
        self.rows.append((hv, nv, sv, pv, iv))
        self.fields.extend([(h, 'readonly'), (combo, 'readonly'), (seq, 'readonly'), (p, 'normal'), (interval, 'normal')])
    self.add_rearm_row(grid)
    self.ui_cooldown_column(grid)
    self.ui_table.canvas.bind('<Configure>', lambda e: self.ui_fit(), add='+')
    self.ui_ms_changed(save=False)


def ui_fit(self):
    """Altura das linhas: usa o espaco livre dentro de limites, para a tabela ficar compacta."""
    low, high = (24, 28) if self.compact.get() else (28, 38)
    count = len(self.slots)
    size = max(low, min(high, (self.ui_table.canvas.winfo_height() - 28) // max(1, count)))
    for i in range(1, 12):
        self.ui_grid.rowconfigure(i, minsize=size if i <= count else 0)


def ui_ms_changed(self, save=True):
    """Mostra ou esconde a coluna ms. Os valores continuam nos slots e valem na execucao."""
    show = self.show_ms.get()
    for w in self.ui_ms_cells:
        if not show:
            w.grid_remove()
        elif w is not self.ui_ms_cells[-1] or len(self.slots) > 10:
            w.grid()
    self.ui_grid.columnconfigure(4, minsize=62 if show else 0)
    if save:
        self.save()


def add_rearm_row(self, grid):
    """Linha 11, so de leitura, enquanto houver qualquer Aguia nas 10 linhas.

    Ela vive apenas na memoria: load_config descarta o arquivo se "slots" nao tiver 10 itens.
    """
    rearm = UI_REARM

    # A v1.1 preenchia uma das linhas 8 a 10; devolve essa linha vazia ao usuario.
    old = self.cfg.pop('auto_rearm_slot', None)
    if old in (7, 8, 9) and self.slots[old]['strategy'] == rearm:
        self.slots[old].update(strategy=CATALOG[0][0], code='', phrase='')
        self.bulk_edit = True
        try:
            self.rows[old][1].set(CATALOG[0][0])
            self.rows[old][2].set('')
            self.rows[old][3].set('')
        finally:
            self.bulk_edit = False

    def cell(column, color, **kw):
        w = tk.Label(grid, bg=PANEL, fg=color, anchor='w', padx=1, pady=0, font=('Segoe UI', 10),
                     highlightthickness=1, highlightbackground=EDGE, **kw)
        w.grid(row=11, column=column, sticky='nsew', padx=3, pady=1)
        w.grid_remove()
        return w

    cells = [
        cell(0, MUTED, text='Só por voz'),
        cell(1, INK, text='  ' + rearm + '  (automático)', image=self.strategy_icon(rearm, 22), compound='left'),
        cell(2, GOLD, text=self.show_code(CATALOG_MAP[rearm][0])),
        cell(3, INK),
        cell(4, MUTED),
    ]
    UiTip(cells[1], 'Linha automática: existe enquanto houver uma estratégia de Águia na lista. Não é editável.')
    self.ui_ms_cells.append(cells[4])

    def sync():
        rows = self.slots[:10]
        eagle = next((s for s in rows if s['strategy'].startswith('Águia | ') and s['code']), None)
        manual = any(s['strategy'] == rearm and s['code'] for s in rows)
        del self.slots[10:]
        if eagle is None or manual:
            for w in cells:
                w.grid_remove()
        else:
            code, word = CATALOG_MAP[rearm]
            word = str(self.cfg['voice_by_strategy'].get(rearm) or '').strip() or word
            interval = clamp_interval(eagle.get('interval', 50))
            self.slots.append(dict(mod=0, key=0, code=code, phrase=word, strategy=rearm, interval=interval))
            cells[3].configure(text=word)
            cells[4].configure(text=str(interval))
            for w in cells[:4] + (cells[4:] if self.show_ms.get() else []):
                w.grid()
        self.ui_fit()

    self.sync_rearm = sync
    sync()


def ui_build_voice(self, page):
    scroll = UiScroll(page, BG)
    scroll.pack(fill='both', expand=True)
    cards = UiCards(scroll.body, self)
    cards.pack(fill='both', expand=True)

    box = cards.card('RECONHECIMENTO DE VOZ')
    self.ui_switch(box, 'Ativar reconhecimento de voz', self.voice, self.save).pack(anchor='w')
    self.ui_switch(box, 'Testar voz sem enviar teclas', self.test, self.save, lock=False,
                   tip='Reconhece e mostra o comando, mas não envia nenhuma tecla ao jogo.').pack(anchor='w')
    self.ui_switch(box, 'Confirmação automática da captura', self.auto_confirm, self.ui_auto_confirm, lock=False,
                   tip='Quando os quatro equipamentos são reconhecidos com segurança, a captura é aplicada sem '
                       'clique. Com qualquer dúvida, a janela de conferência continua aparecendo.').pack(anchor='w')
    self.ui_switch(box, 'Tocar som na confirmação automática', self.capture_sound, self.ui_sound_changed, lock=False,
                   tip='Toca um aviso quando a captura é aplicada sozinha. Desligue para silenciar.').pack(anchor='w')
    row = self.ui_line(box, (2, 2))
    self.label(row, 'Volume do som (%)', INK, ('Segoe UI', 9)).pack(side='left')
    UiButton(row, 'Testar', lambda: self.ui_play_sound(test=True), width=70, height=26).pack(side='right', padx=(8, 0))
    tk.Label(row, textvariable=self.capture_volume, bg=PANEL, fg=GOLD, width=4, anchor='e',
             font=('Segoe UI', 9, 'bold')).pack(side='right')
    tk.Scale(row, from_=5, to=100, orient='horizontal', variable=self.capture_volume, showvalue=False, bg=GOLD,
             activebackground='#ffe15b', troughcolor='#2a2f37', highlightthickness=0, bd=0, sliderrelief='flat',
             sliderlength=14, width=9, length=150, command=lambda v: self.root.after_idle(self.ui_sound_changed)
             ).pack(side='right', pady=4)
    self.ui_build_ready_sound(box)
    row = self.ui_line(box, (5, 2))
    self.label(row, 'Confiança mínima (%)', INK, ('Segoe UI', 9)).pack(side='left')
    self.ui_info(row, 'Comandos de voz reconhecidos abaixo deste percentual são ignorados.').pack(side='left', padx=5)
    self.ui_spin(row, self.conf, 0, 100, 5, self.save).pack(side='right')
    self.ui_fact(box, 'Idioma', 'Português (Brasil)')
    self.ui_fact(box, 'Mecanismo', 'Vosk, offline (%s)' % MODEL_NAME)

    box = cards.card('PRESSIONAR PARA FALAR (PTT)', tip='O microfone só é ouvido enquanto a tecla está pressionada. '
                     'O comando é executado quando você solta.')
    self.ui_switch(box, 'Usar pressionar para falar', self.ptt, self.save).pack(anchor='w')
    row = self.ui_line(box, (5, 2))
    self.label(row, 'Tecla de voz', INK, ('Segoe UI', 9)).pack(side='left')
    key = self.entry(row, self.ptt_var, GOLD, True)
    key.configure(width=22, cursor='hand2')
    key.pack(side='right', ipady=3)
    key.bind('<Button-1>', self.begin_ptt_capture)
    key.bind('<Return>', self.begin_ptt_capture)
    self.fields.append((key, 'readonly'))
    self.label(box, 'Teclado ou mouse. Clique no campo para definir.', MUTED, ('Segoe UI', 9)).pack(anchor='w')

    box = cards.card('CAPTURA DE EQUIPAMENTO POR VOZ', tip='Dizer a frase faz o mesmo que Ctrl+F11: captura a tela do '
                     'jogo e preenche as linhas 4 a 7. Vale com os atalhos e a voz ativos.')
    self.ui_switch(box, 'Ativar captura por voz', self.capture_enabled, self.save).pack(anchor='w')
    self.ui_switch(box, 'Somente com PTT', self.capture_ptt_only, self.save,
                   tip='Requer o modo pressionar para falar.').pack(anchor='w')
    row = self.ui_line(box, (5, 2))
    self.label(row, 'Palavra ou frase', INK, ('Segoe UI', 9)).pack(side='left')
    phrase = self.entry(row, self.capture_phrase, INK)
    phrase.configure(width=22)
    phrase.pack(side='right', ipady=3)
    phrase.bind('<FocusOut>', lambda e: self.save())
    phrase.bind('<Return>', lambda e: self.save())
    self.fields.append((phrase, 'normal'))

    box = cards.card('DISPOSITIVO DE ENTRADA', 'right')
    self.device_combo = ttk.Combobox(box, textvariable=self.device_var, values=list(self.devices), state='readonly')
    self.device_combo.pack(fill='x')
    self.device_combo.bind('<<ComboboxSelected>>', lambda e: self.select_device())
    self.fields.append((self.device_combo, 'readonly'))
    UiTip(self.device_combo, lambda: self.device_var.get())
    row = self.ui_line(box, (7, 4))
    UiButton(row, 'Atualizar lista', self.refresh_devices, width=125, height=30).pack(side='left')
    self.meter_button = UiButton(row, 'Testar microfone', self.toggle_meter, width=150, height=30)
    self.meter_button.pack(side='left', padx=6)
    row = self.ui_line(box)
    self.label(row, 'Nível', MUTED, ('Segoe UI', 9)).pack(side='left')
    self.volume_text = self.label(row, '0%', GOLD, ('Segoe UI', 10, 'bold'))
    self.volume_text.configure(width=5, anchor='e')
    self.volume_text.pack(side='right')
    self.volume = ttk.Progressbar(row, maximum=100, length=120)
    self.volume.pack(side='left', fill='x', expand=True, padx=8)
    self.ui_mic_var = tk.StringVar(self.root)
    self.ui_fact(box, 'Estado do microfone', self.ui_mic_var)

    self.ui_build_mute(cards)
    box = cards.card('DIAGNÓSTICO DE RECONHECIMENTO', 'right')
    self.ui_last_var, self.ui_score_var = tk.StringVar(self.root, '—'), tk.StringVar(self.root, '—')
    self.ui_fact(box, 'Último comando', self.ui_last_var)
    self.ui_fact(box, 'Confiança', self.ui_score_var)
    self.ui_fact(box, 'Estado', self.voice_status.var)
    self.ui_fact(box, 'Modo', 'Offline: nada é enviado pela internet')


def ui_build_config(self, page):
    scroll = UiScroll(page, BG)
    scroll.pack(fill='both', expand=True)
    cards = UiCards(scroll.body, self)
    cards.pack(fill='both', expand=True)

    box = cards.card('EXECUÇÃO')
    row = self.ui_line(box)
    self.label(row, 'Intervalo padrão entre comandos (ms)', INK, ('Segoe UI', 9)).pack(side='left')
    self.ui_info(row, 'De 10 a 500 ms. Ao mudar, acompanham as linhas que estavam no padrão anterior; '
                      'as que têm valor próprio não mudam.').pack(side='left', padx=5)
    self.ui_spin(row, self.default_interval, 10, 500, 5, self.ui_default_interval).pack(side='right')
    same = UiButton(box, 'Usar o padrão em todas as linhas', self.ui_interval_all, width=245, height=30)
    same.pack(anchor='w', pady=(2, 6))
    self.fields.append((same, 'normal'))
    self.ui_switch(box, 'Segurar Ctrl durante a sequência', self.auto, self.save,
                   tip='Mantém o menu de estratégias do jogo aberto enquanto as setas são enviadas.').pack(anchor='w')
    self.ui_switch(box, 'Enviar estratégia com o Shift apertado', self.shift_send, self.ui_shift_changed, lock=False,
                   tip='Ligado: a estratégia sai na hora mesmo com o Shift apertado, por voz ou atalho.\n'
                       'Desligado: espera você soltar o Shift por até 4 segundos e depois desiste.\n'
                       'Pode ser mudado com os atalhos ativos. Ctrl, Alt e Windows sempre precisam estar soltos.').pack(anchor='w')

    self.ui_build_timer_settings(cards)
    box = cards.card('INTERFACE')
    self.ui_switch(box, 'Exibir a coluna ms na tabela', self.show_ms, self.ui_ms_changed, lock=False,
                   tip='Oculta, os intervalos de cada linha continuam valendo.').pack(anchor='w')
    self.ui_switch(box, 'Modo compacto (linhas mais baixas)', self.compact, self.ui_compact_changed, lock=False).pack(anchor='w')
    self.ui_switch(box, 'Lembrar posição e tamanho da janela', self.keep_window, self.save, lock=False).pack(anchor='w')
    UiButton(box, 'Restaurar dimensões padrão', self.ui_reset_window, width=215, height=30).pack(anchor='w', pady=(6, 0))

    box = cards.card('MANUTENÇÃO')
    text = self.label(box, 'Remove o aplicativo instalado, o modelo de voz e todas as configurações, incluindo perfis, '
                      'ações e estratégias cadastradas. A licença é preservada. Pede confirmação antes.', MUTED, ('Segoe UI', 9))
    text.configure(justify='left')
    text.pack(fill='x')
    ui_wrap(text)
    UiButton(box, 'Limpar instalação', self.clean_install, width=165, height=30).pack(anchor='w', pady=(6, 0))

    box = cards.card('LICENÇA', 'right')
    self.ui_license = {k: tk.StringVar(self.root, '—') for k in ('state', 'kind', 'until')}
    self.ui_fact(box, 'Estado', self.ui_license['state'])
    self.ui_fact(box, 'Tipo', self.ui_license['kind'])
    self.ui_fact(box, 'Validade', self.ui_license['until'])
    self.ui_license_button = UiButton(box, 'Ativar licença', self.open_license, width=150, height=30)

    box = cards.card('SOBRE O APLICATIVO', 'right')
    self.ui_fact(box, 'Aplicativo', 'Helldivers OP')
    self.ui_fact(box, 'Desenvolvedor', 'Sarti')
    self.ui_fact(box, 'Versão', UI_VERSION)
    self.ui_fact(box, 'Estratégias disponíveis', self.ui_total_var)
    self.ui_fact(box, 'Programa', str(Path(sys.executable).parent))
    self.ui_fact(box, 'Configurações', str(CONFIG.parent))

    box = cards.card('ATUALIZAÇÕES', 'right')
    self.ui_update_state = tk.StringVar(self.root, '—')
    self.ui_update_last = tk.StringVar(self.root, 'Nunca')
    self.ui_fact(box, 'Situação', self.ui_update_state)
    self.ui_fact(box, 'Última verificação', self.ui_update_last)
    self.ui_switch(box, 'Verificar automaticamente a cada 3 horas', self.update_auto, self.ui_update_auto_changed,
                   lock=False, tip='Consulta o GitHub do projeto em segundo plano. Se houver versão nova, avisa no '
                                   'rodapé, sem abrir janelas durante o jogo.').pack(anchor='w', pady=(4, 0))
    self.ui_update_button = UiButton(box, 'Verificar atualizações', self.ui_update_button_click, width=200, height=30)
    self.ui_update_button.pack(anchor='w', pady=(6, 0))


# ---------------------------------------------------------------- preferencias

def ui_auto_confirm(self):
    self.cfg['auto_confirm'] = self.auto_confirm.get()
    self.save()


def ui_compact_changed(self):
    self.ui_fit()
    self.save()


def ui_default_interval(self):
    old, new = self.cfg['default_interval'], clamp_interval(self.default_interval.get(), self.cfg['default_interval'])
    if self.default_interval.get() != str(new):
        self.default_interval.set(str(new))
    if new == old or self.active:
        return
    self.cfg['default_interval'] = new
    for i, slot in enumerate(self.slots[:10]):
        if slot['interval'] == old:
            self.rows[i][4].set(str(new))
    self.save()


def ui_interval_all(self):
    self.ui_default_interval()
    for i in range(10):
        self.rows[i][4].set(str(self.cfg['default_interval']))
    self.status.config(text='Todas as linhas agora usam %d ms.' % self.cfg['default_interval'])


def ui_window(self):
    """Abre no tamanho e posicao salvos, se ainda couberem em algum monitor."""
    root = self.root
    root.minsize(*UI_MIN_SIZE)
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    left, top, right, bottom = 0, 0, sw, sh
    if sys.platform == 'win32':
        metric = C.WinDLL('user32').GetSystemMetrics
        left, top = metric(76), metric(77)
        right, bottom = left + metric(78), top + metric(79)
    saved = self.cfg.get('ui_window')
    if self.keep_window.get() and isinstance(saved, list) and len(saved) == 4 and all(isinstance(v, int) for v in saved):
        w, h, x, y = saved
        w, h = max(UI_MIN_SIZE[0], min(w, right - left)), max(UI_MIN_SIZE[1], min(h, bottom - top))
        if left - 20 <= x <= right - 200 and top - 20 <= y <= bottom - 120:
            root.geometry('%dx%d+%d+%d' % (w, h, x, y))
            return
    w, h = min(UI_DEFAULT_SIZE[0], sw), min(UI_DEFAULT_SIZE[1], sh - 70)
    root.geometry('%dx%d+%d+%d' % (w, h, (sw - w) // 2, max(0, (sh - 50 - h) // 2)))


def ui_track_window(self, event):
    if event.widget is self.root and self.root.state() == 'normal':
        self.ui_geometry = [int(v) for v in re.match(r'(\d+)x(\d+)\+(-?\d+)\+(-?\d+)', self.root.geometry()).groups()]


def ui_reset_window(self):
    self.root.state('normal')
    self.cfg['ui_window'] = None
    self.ui_window()
    self.save()


# ---------------------------------------------------------------- estado ao vivo

def ui_states(self):
    """Resumo do estado global usado pela barra de status e pelos controles rapidos."""
    out = {}
    text = self.status.var.get()
    if self.active:
        self.ui_error = False
        out['hot'] = (UI_WARN, 'Registrando atalhos') if text.startswith('Registrando') else (UI_OK, 'Atalhos ativos')
    else:
        out['hot'] = (UI_ERR, 'Falha ao ativar') if self.ui_error else (UI_OFF, 'Atalhos pausados')
    if not self.voice.get():
        out['voice'] = (UI_OFF, 'Voz desligada')
    elif not self.active:
        out['voice'] = (UI_OFF, 'Voz pausada')
    elif self.voice_proc is None:
        failed = self.voice_status.var.get().startswith(('Voz indispon', 'Voz encerrou', 'Tempo limite'))
        out['voice'] = (UI_ERR, 'Falha na voz') if failed else (UI_OFF, 'Voz sem comandos')
    elif UI_MUTE['on']:
        out['voice'] = (UI_ERR, 'Voz silenciada')
    else:
        out['voice'] = (UI_OK, 'Voz ativa') if self.voice_ready else (UI_WARN, 'Voz iniciando')
    if self.overlay is not None and self.overlay.failed:
        out['overlay'] = (UI_ERR, 'Overlay com falha')
    elif self.overlay_enabled.get():
        out['overlay'] = (UI_OK, 'Overlay ON')
    else:
        out['overlay'] = (UI_OFF, 'Overlay OFF')
    if self.meter_proc is not None:
        out['mic'] = (UI_WARN, 'Abrindo microfone') if self.meter_deadline else (UI_OK, 'Microfone em teste')
    elif self.active and self.voice_proc is not None and self.voice_ready:
        out['mic'] = (UI_OK, 'Microfone em uso')
    elif self.voice_status.var.get().startswith(('Falha no teste', 'Teste indispon', 'Microfone não resp', 'Não foi possível listar')):
        out['mic'] = (UI_ERR, 'Falha no microfone')
    elif self.device_var.get().startswith('Microfone anterior'):
        out['mic'] = (UI_WARN, 'Microfone indisponível')
    else:
        out['mic'] = (UI_OFF, 'Microfone parado')
    out['interval'] = (None, '%d ms' % self.cfg['default_interval'])
    last = self.last_voice.var.get().partition(': ')[2] or '—'
    out['last'] = (None, 'Último comando: ' + (last if len(last) <= 34 else last[:33] + '…'))
    session = getattr(self, 'license_session', None)
    if session is None:
        out['license'] = (UI_OFF, 'Licença: verificando')
    else:
        kind = (session.data or {}).get('kind')
        color = UI_ERR if not session.data else UI_OK if kind == 'lifetime' else UI_WARN if kind == 'trial' else UI_OK
        out['license'] = (color, session.short_description())
    return out


def ui_refresh(self):
    states = self.ui_states()
    for key, (color, text) in states.items():
        mark, label = self.ui_status[key]
        if label.cget('text') != text:
            label.configure(text=text)
        if mark is not None and str(mark.cget('fg')) != color:
            mark.configure(fg=color)
    color, text = states['hot']
    self.ui_quick_dot.configure(fg=color)
    self.ui_quick_hot.configure(text=text)
    self.ui_quick_interval.configure(text=states['interval'][1])
    self.ui_mic_var.set(states['mic'][1] + ' • ' + self.device_var.get().split('  [')[0])
    last = self.last_voice.var.get().partition(': ')[2] or '—'
    name, _, score = last.rpartition(' (')
    self.ui_last_var.set(name or last)
    self.ui_score_var.set(score.rstrip(')') if name else '—')
    extra = ' + 1 automático' if len(self.slots) > 10 else ''
    self.ui_count.configure(text='%d estratégias disponíveis  •  10 slots configuráveis%s' % (len(CATALOG) - 1, extra))
    self.ui_dirty.configure(text='● não salvo' if self.profile_dirty() else '')

    session = getattr(self, 'license_session', None)
    if session is not None:
        data = session.data or {}
        kind, full = data.get('kind'), session.description()
        self.ui_license['state'].set('Ativa' if data else 'Ativação necessária')
        self.ui_license['kind'].set({'lifetime': 'Vitalícia', 'trial': 'Avaliação'}.get(kind, '30 dias') if data else '—')
        self.ui_license['until'].set('Sem vencimento' if kind == 'lifetime' else full.partition(' • ')[2] or '—')
        if kind == 'lifetime':
            self.ui_license_button.pack_forget()
        elif not self.ui_license_button.winfo_manager():
            self.ui_license_button.pack(anchor='w', pady=(6, 0))


def ui_tick(self):
    self.ui_refresh()
    self.root.after(250, self.ui_tick)
