def ui_foreground(own=False):
    """Janela em primeiro plano no Windows. own=False ignora as do programa; own=True so aceita as dele."""
    try:
        user32 = C.WinDLL('user32')
        user32.GetForegroundWindow.restype = W.HWND
        hwnd = user32.GetForegroundWindow()
        pid = W.DWORD()
        user32.GetWindowThreadProcessId(W.HWND(hwnd), C.byref(pid))
        return hwnd if hwnd and (pid.value == os.getpid()) == own else None
    except Exception:
        log_activation('Janela em primeiro plano: ' + traceback.format_exc())
        return None


def ui_focus_back(self):
    """Devolve o foco ao jogo, so se quem esta na frente agora e o proprio programa."""
    hwnd = self.ui_capture_fore
    if self.ui_capture_keep and hwnd and ui_foreground(own=True):
        try:
            C.WinDLL('user32').SetForegroundWindow(W.HWND(hwnd))
        except Exception:
            log_activation('Foco no jogo: ' + traceback.format_exc())


def capture_screen(self, global_capture=False, keep=False):
    """Captura original. Pelo atalho ou pela voz, a janela principal fica onde e como estiver."""
    if not self.capture_busy and self.root.grab_current() is None:
        self.ui_capture_keep = bool(global_capture or keep)
        if global_capture:
            self.ui_capture_fore = ui_foreground()
    ui_original_capture_screen(self, global_capture)


def ui_withdraw(self):
    """Usada pela captura original no lugar de root.withdraw."""
    if not self.ui_capture_keep:
        self.root.wm_withdraw()


def ui_show_root(self, previous):
    """Reabre a janela escondida no estado em que estava."""
    self.root.deiconify()
    if previous == 'zoomed':
        self.root.state('zoomed')
    elif previous == 'iconic':
        self.root.iconify()


def restore_after_capture(self):
    self.ui_focus_back()
    if not self.ui_capture_keep:
        self.ui_show_root(self.capture_previous)


def review_icons(self, img, regions, refs=None, error=None, matches=None, window=None):
    """Metodo da classe App: resultado da captura. So o bloco 'confirmacao automatica' e novo."""
    from PIL import ImageTk, Image
    crops = crop_icons(img, regions) if len(regions) == 4 else [None] * 4
    refs = read_icon_samples() if refs is None else refs
    refs = {n: s for n, s in refs.items() if n.split(' | ')[0] not in ('Geral', 'Missão', 'Evento')}
    if matches is None:
        matches = [match_icon(c, refs, include_candidate=True) if c is not None else ('', 0.0, 0.0, '') for c in crops]
    options = [n for n, c, p in CATALOG if c and n.split(' | ')[0] not in ('Geral', 'Missão', 'Evento')]
    matches = review_visual_matches(matches, crops, options)
    count = sum(bool(m[0]) for m in matches)
    uncertain = sum(bool(m[3]) and not m[0] for m in matches)
    missing = 4 - count - uncertain

    # >>> confirmacao automatica: botao ligado, as quatro em amarelo (seguras) e nenhuma falha na busca
    if self.cfg.get('auto_confirm', True) and count == 4 and not error:
        if window is not None:
            # Some agora e e destruida depois: ainda ha um after() de 900 ms preso a ela.
            self.ui_focus_back()  # antes de sumir, enquanto o programa ainda pode ceder o foco
            window.grab_release()
            window.withdraw()
            self.root.after(1500, window.destroy)
        self.restore_after_capture()
        self.apply_equipped([m[0] for m in matches])
        self.ui_play_sound()
        return
    # <<< confirmacao automatica

    win = window if window is not None else tk.Toplevel(self.root)
    for child in win.winfo_children():
        child.destroy()
    win.title('Estratégias reconhecidas')
    win.configure(bg=BG)
    win.geometry('880x560')
    win.minsize(650, 450)
    self.label(win, f'ESTRATÉGIAS RECONHECIDAS — {count}/4', GOLD, ('Segoe UI', 15, 'bold')).pack(padx=12, pady=(12, 4))
    detail = f'{count} seguras • {uncertain} para conferir • {missing} sem candidato. Confirme os quatro equipamentos.'
    if not regions:
        detail = 'Não foi possível localizar os quatro espaços automaticamente. Volte ao jogo e tente outra captura.'
    if error:
        detail = ('Busca incompleta: ' + str(error)[:130] + ' Confira as sugestões.') if regions else ('Falha na captura ou comparação: ' + str(error)[:130] + ' Tente novamente.')
    self.label(win, detail, MUTED).pack(padx=12, pady=(0, 6))
    self.status.config(text=f'Captura concluída: {count}/4 identificadas. Confira os resultados.')
    choices = []
    photos = []
    for i, (crop, (name, score, margin, candidate)) in enumerate(zip(crops, matches)):
        row = tk.Frame(win, bg=BG)
        row.pack(fill='x', padx=12, pady=5)
        if crop is not None:
            thumb = crop.copy()
            thumb.thumbnail((74, 74), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(thumb)
            photos.append(photo)
            tk.Label(row, image=photo, bg=FIELD, width=80, height=80).pack(side='left')
        else:
            placeholder = ImageTk.PhotoImage(Image.new('RGB', (74, 74), FIELD))
            photos.append(placeholder)
            tk.Label(row, image=placeholder, text='?', compound='center', fg=MUTED, bg=FIELD, width=80, height=80, font=('Segoe UI', 18, 'bold')).pack(side='left')
        ref_label = tk.Label(row, bg=FIELD, width=80, height=80, compound='center')
        ref_label.pack(side='left', padx=4)
        panel = tk.Frame(row, bg=BG)
        panel.pack(side='left', fill='x', expand=True, padx=10)
        if name:
            label = f'Reconhecido ({score:.0%} de similaridade)'
            color = GOLD
        elif candidate:
            label = f'Sugestão: confira • {score:.0%} similaridade • margem {margin * 100:.1f} p.p.'
            color = '#f5a34b'
        else:
            label = 'Sem candidato válido — selecione manualmente' if crop is not None else 'Ícone não localizado — selecione manualmente'
            color = MUTED
        status_label = self.label(panel, f'Equipamento {i + 1} — ' + label, color)
        status_label.pack(anchor='w')
        var = tk.StringVar(value=candidate)
        choices.append(var)
        StrategyPicker(panel, self, var, options).pack(fill='x')

        def show_reference(*_, v=var, ref=ref_label, status=status_label, original=candidate, original_text=label, original_color=color, slot=i + 1):
            selected = v.get()
            ref.configure(image=self.strategy_icon(selected, 64))
            if selected == original:
                status.configure(text=f'Equipamento {slot} — ' + original_text, fg=original_color)
            elif selected:
                status.configure(text=f'Equipamento {slot} — Seleção manual — confirme', fg='#f5a34b')
            else:
                status.configure(text=f'Equipamento {slot} — Selecione manualmente', fg=MUTED)

        var.trace_add('write', show_reference)
        show_reference()
    win.photos = photos
    win.update_idletasks()
    win.deiconify()
    win.lift()
    try:
        win.grab_set()
        win.focus_force()
    except tk.TclError as exc:
        log_activation('Resultados: ' + str(exc))

    def apply():
        names = [v.get() for v in choices]
        if any(n not in options for n in names) or len(set(names)) != 4:
            return messagebox.showwarning('Captura', 'Escolha quatro estratégias distintas.', parent=win)
        self.ui_focus_back()
        win.destroy()
        self.restore_after_capture()
        self.apply_equipped(names)

    bar = tk.Frame(win, bg=BG)
    bar.pack(pady=10)
    tk.Button(bar, text='Confirmar e atualizar', command=apply, bg=GOLD, fg=BG, padx=10, pady=5).pack(side='left', padx=6)

    def cancel():
        resume = self.capture_resume
        self.capture_resume = False
        self.ui_focus_back()
        win.destroy()
        self.restore_after_capture()
        if resume:
            self.root.after(150, self.resume_after_capture)

    def retry():
        resume = self.capture_resume
        was_global = self.capture_global
        previous = self.capture_previous
        self.ui_focus_back()
        win.destroy()
        self.capture_screen(keep=self.ui_capture_keep)
        if self.capture_busy:
            self.capture_resume = resume
            self.capture_global = was_global
            self.capture_previous = previous
        elif resume:
            self.root.after(150, self.resume_after_capture)

    win.protocol('WM_DELETE_WINDOW', cancel)
    tk.Button(bar, text='Capturar novamente (3s)', command=retry).pack(side='left', padx=6)
    tk.Button(bar, text='Cancelar', command=cancel).pack(side='left', padx=6)


