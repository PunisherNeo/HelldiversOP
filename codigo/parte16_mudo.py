

# ---------------------------------------------------------------- tecla para silenciar a voz
# Um toque faz o programa parar de reconhecer; outro volta. Os atalhos seguem valendo. O aviso ao processo do
# microfone e um evento do Windows com o nome do evento dos envios mais '_mudo': enquanto ligado, o som e jogado
# fora sem ser avaliado. Fica como esta ao trocar de equipamento pela captura; ao abrir o programa, a voz ouve.

UI_MUTE_DEFAULT = (2, 120)  # Ctrl+F9
UI_MUTE_SUFFIX = '_mudo'
UI_MUTE_IDENT = 30000       # longe dos atalhos das linhas (100+) e das versoes com Shift (20000+)
UI_MUTE = {'on': False, 'voice': False, 'mod': 2, 'key': 120, 'beep': True, 'event': None}


def ui_mute_beep(muted):
    """Dois tons curtos: descendo ao silenciar, subindo ao voltar. Fora da tela e das teclas, para nao travar."""
    def play():
        try:
            for tone in ((660, 440) if muted else (440, 660)):
                kernel32.Beep(tone, 70)
        except Exception:
            log_activation('Bipe da voz: ' + traceback.format_exc())

    if UI_MUTE['beep'] and kernel32 is not None:
        threading.Thread(target=play, daemon=True).start()


def ui_mute_set(muted):
    """Pode ser chamada pela thread dos atalhos; a tela acompanha em ui_mute_step."""
    UI_MUTE['on'] = bool(muted)
    if UI_MUTE['event']:
        (kernel32.SetEvent if muted else kernel32.ResetEvent)(UI_MUTE['event'])
    ui_mute_beep(UI_MUTE['on'])


def ui_mute_name():
    return key_name(UI_MUTE['mod'], UI_MUTE['key']) if UI_MUTE['key'] else ''


def ui_mute_start(self):
    mod, key = ui_number(self.cfg.get('mute_mod', UI_MUTE_DEFAULT[0]), 0, 7, 0), ui_number(self.cfg.get('mute_key', UI_MUTE_DEFAULT[1]), 0, 255, 0)
    if not valid_key(mod, key):
        mod = key = 0
    UI_MUTE.update(on=False, voice=False, mod=mod, key=key, beep=bool(self.cfg.get('mute_beep', True)))
    UI_MUTE['event'] = kernel32.CreateEventW(None, True, False, self.macro_gate_name + UI_MUTE_SUFFIX) \
        if kernel32 is not None else None
    self.ui_mute_seen = False
    self.ui_mute_drawn = False
    self.mute_key_var = tk.StringVar(self.root, ui_mute_name())
    self.mute_beep = tk.BooleanVar(self.root, UI_MUTE['beep'])


def ui_mute_step(self):
    """A cada 250 ms: leva o estado para os textos e para o overlay."""
    UI_MUTE['voice'] = bool(self.voice.get())
    if UI_MUTE['on'] != self.ui_mute_seen:
        self.ui_mute_seen = UI_MUTE['on']
        key = ui_mute_name()
        if self.ui_mute_seen:
            text = 'Voz silenciada' + (': %s para voltar a ouvir.' % key if key else '.')
            self.volume_text.config(text='0%')
        else:
            text = 'Voz ouvindo de novo.'
        self.voice_status.config(text=text)
        self.status.config(text=text + (' Os atalhos continuam ativos.' if self.ui_mute_seen and self.active else ''))
        self.ui_mute_button.set_mode('Voltar a ouvir' if self.ui_mute_seen else 'Silenciar agora', self.ui_mute_seen)
    shown = self.ui_mute_visible()
    if shown != self.ui_mute_drawn:
        self.ui_mute_drawn = shown
        if self.overlay is not None:
            self.overlay.content = None  # redesenha no proximo ciclo do overlay


def ui_mute_visible(self):
    return bool(UI_MUTE['on'] and self.active and self.voice.get())


def ui_mute_toggle(self):
    ui_mute_set(not UI_MUTE['on'])
    self.ui_mute_step()


def ui_mute_changed(self):
    UI_MUTE['beep'] = self.mute_beep.get()
    self.cfg.update(mute_mod=UI_MUTE['mod'], mute_key=UI_MUTE['key'], mute_beep=UI_MUTE['beep'])
    self.save()


def ui_mute_hot(self, event):
    """Campo da tecla: grava a combinacao pressionada; Apagar deixa sem tecla."""
    if event.keysym == 'Tab':
        return None
    if self.active:
        return 'break'
    warn = lambda text: self.ui_mute_note.configure(text=text, fg=UI_ERR) or 'break'
    if event.keysym in ('BackSpace', 'Delete'):
        m = k = 0
    else:
        k = event.keycode
        m = (2 if down(17) else 0) | (1 if down(18) else 0) | (4 if down(16) else 0)
        if not valid_key(m, k):
            return 'break'
        if (m, k) == (2, 122):
            return warn('Ctrl+F11 está reservado para captura.')
        if m in (0, 2) and k in (37, 38, 39, 40):
            return warn('Setas simples e Ctrl+seta são usadas nas sequências.')
        if self.ptt.get() and ptt_conflict(k, self.ptt_key):
            return warn('Tecla reservada para falar.')
        if any(s['code'] and (s['mod'], s['key']) == (m, k) for s in self.slots) or \
                any(a['output'] and (a['mod'], a['key']) == (m, k) for a in self.actions):
            return warn('Atalho já utilizado. Escolha outro.')
    UI_MUTE.update(mod=m, key=k)
    self.mute_key_var.set(ui_mute_name())
    self.ui_mute_note.configure(text=UI_MUTE_NOTE, fg=MUTED)
    self.ui_mute_changed()
    return 'break'


UI_MUTE_NOTE = 'Clique no campo e aperte a tecla. Apagar deixa sem tecla.'


def ui_build_mute(self, cards):
    """Quadro da aba Voz."""
    box = cards.card('SILENCIAR A VOZ', 'right', tip='Para conversar sem disparar comandos. Um toque na tecla e o programa para de '
                     'reconhecer; outro toque e ele volta. Os atalhos continuam funcionando.\n'
                     'Enquanto estiver silenciada, o overlay mostra VOZ MUDA. Vale com os atalhos e a voz ativos.')
    row = self.ui_line(box, (2, 2))
    self.label(row, 'Tecla', INK, ('Segoe UI', 9)).pack(side='left')
    key = self.entry(row, self.mute_key_var, GOLD, True)
    key.configure(width=22, cursor='hand2')
    key.pack(side='right', ipady=3)
    key.bind('<KeyPress>', self.ui_mute_hot)
    self.fields.append((key, 'readonly'))
    self.ui_mute_entry = key
    self.ui_mute_note = self.label(box, UI_MUTE_NOTE, MUTED, ('Segoe UI', 9))
    self.ui_mute_note.pack(anchor='w')
    self.ui_switch(box, 'Tocar um bipe ao silenciar e ao voltar', self.mute_beep, self.ui_mute_changed, lock=False).pack(anchor='w', pady=(4, 0))
    self.ui_mute_button = UiButton(box, 'Silenciar agora', self.ui_mute_toggle, width=150, height=30)
    self.ui_mute_button.pack(anchor='w', pady=(6, 0))


# ---------------------------------------------------------------- destaque da estrategia que ficou pronta

UI_READY_SECONDS = 5
UI_READY_COLOR = '#2f7d46'


def ui_ready_mark(self, name):
    """A recarga de 'name' acabou. O rearme avisa por todas as Aguias equipadas."""
    until = time.monotonic() + UI_READY_SECONDS
    for item in [name] + (self.ui_eagles_equipped() if name == UI_REARM else []):
        self.ui_ready_until[item] = until
    if self.ready_peek.get():  # com o overlay ligado tambem marca: o aberto por voz pode fechar no meio do aviso
        shown = {item[0] for item in overlay_items(self.cfg, self.slots)}
        if shown & {n for n, t in self.ui_ready_until.items() if t == until}:
            self.ui_peek_until = until + .3
            if self.overlay is not None:
                overlay_cycle(self.overlay)  # aparece ja, sem esperar o proximo ciclo


def ui_peek_visible(self):
    """Overlay desligado, mas aparecendo por uns segundos para avisar que algo ficou pronto."""
    return time.monotonic() < self.ui_peek_until


def overlay_cycle(self):
    """Mostra ou esconde o overlay. Aparece ligado pela chave ou, por instantes, para o aviso de pronta."""
    if self.failed:
        return
    try:
        app = self.app
        wanted = (app.overlay_enabled.get() or app.ui_peek_visible()) and not app.capture_busy and app.root.grab_current() is None
        items = overlay_items(app.cfg, app.slots) if wanted else ()
        bounds = self.game_bounds() if items else None
        if bounds:
            self.show(bounds, items)
        else:
            self.hide()
    except Exception:
        self.failed = True
        try:
            if self.win is not None:
                self.win.destroy()
                self.win = None
        except tk.TclError:
            pass
        log_activation('Overlay: ' + traceback.format_exc())


def overlay_tick(self):
    """Substitui LoadoutOverlay.tick, que so olhava a chave do overlay."""
    overlay_cycle(self)
    if not self.failed:
        self.app.root.after(350, self.tick)


def ui_ready_now(self, name):
    until = self.ui_ready_until.get(name)
    if until is None:
        return False
    if until <= time.monotonic():
        del self.ui_ready_until[name]
        return False
    return True


def ui_ready_paint(self):
    """Pisca a linha no overlay: troca o fundo dela a cada meio segundo, por 5 segundos."""
    alive = []
    wanted = bool(self.ui_ready_until) and overlay_style(self.cfg)['ready']
    phase = int(time.monotonic() * 2) % 2 == 0
    for row, name, color in self.ui_overlay_rows:
        try:
            if not row.winfo_exists():
                continue
            bg = UI_READY_COLOR if wanted and phase and self.ui_ready_now(name) else color
            if str(row.cget('bg')) != bg:
                stack = [row]
                while stack:
                    w = stack.pop()
                    w.configure(bg=bg)
                    stack += w.winfo_children()
            alive.append((row, name, color))
        except tk.TclError:
            pass
    self.ui_overlay_rows = alive
