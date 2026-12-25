
import math

# ---------------------------------------------------------------- contador de recarga depois do envio
# Quando uma sequencia de estrategia termina de ser enviada (voz ou atalho), comeca a contagem da recarga
# com os modulos marcados na aba Nave. No fim, toca o som de "pronta" (sons/recarga_pronta.mp3, se existir).
# Aguias: cada envio gasta um uso e espera o tempo entre usos; sem usos, mostra "rearmar". O Rearmar Aguia
# conta o tempo de rearme e, no fim, devolve todos os usos. Enviar de novo durante a contagem nao reinicia:
# o jogo recusa a estrategia enquanto ela recarrega. Clicar no tempo da coluna RECARGA zera a contagem.

UI_DONE = queue.Queue()  # (indice, estrategia) das sequencias enviadas por inteiro; vem da thread de envio
UI_READY_ALIAS = 'hdop_pronta'
ui_execute_before_timer = execute


def execute(*args, **kwargs):
    """Envio de sempre; se terminou ('sequencia enviada'), avisa a tela para comecar a contagem."""
    slot = args[0] if args else kwargs.get('slot')
    if len(args) > 3:
        notify, said = args[3], []

        def watch(message, notify=notify):
            said.append(str(message))
            return notify(message)

        args = args[:3] + (watch,) + args[4:]
    else:
        said = None
    UI_READ['sending'] += 1  # a leitura da tela espera, para nao disputar o processador com as teclas
    try:
        result = ui_execute_before_timer(*args, **kwargs)
    finally:
        UI_READ['sending'] -= 1
    try:
        if said is not None and any('sequência enviada' in m for m in said) and isinstance(slot, dict) \
                and slot.get('kind') != 'action':
            UI_DONE.put((slot.get('index'), slot.get('strategy')))
    except Exception:
        pass
    return result


def ui_clock(seconds):
    seconds = max(0, int(math.ceil(seconds - 1e-9)))
    return '%d:%02d' % divmod(seconds, 60) if seconds >= 60 else '%d s' % seconds


def ui_timers_start(self):
    self.ui_timers = {}       # estrategia -> dict(end, total, kind)
    self.ui_eagle_left = {}   # aguia -> usos que sobram ate o proximo rearme
    self.ui_overlay_cool = []
    self.ui_overlay_rows = []   # (linha do overlay, estrategia, cor de fundo) para piscar quando ficar pronta
    self.ui_ready_until = {}    # estrategia -> ate quando mostrar 'pronta'
    self.ui_peek_until = 0.0    # ate quando o overlay desligado aparece para avisar
    self.ui_read_start()
    self.ui_timer_tick()


def ui_timer_started(self, name):
    """Uma sequencia foi enviada por inteiro: decide o que contar."""
    if not name or name == CATALOG[0][0]:
        return
    levels = ui_ship_levels(self.cfg)
    now = time.monotonic()
    if name in self.ui_timers and self.ui_timers[name]['end'] > now:
        return  # ainda recarregando: o jogo nao aceitou de novo
    info = ui_cooldown(name, levels)
    if not info:
        return
    if name == UI_REARM:
        partial = any(0 < left < ui_cooldown(e, levels)['uses_now'] for e, left in self.ui_eagle_left.items())
        total = info['later'] if partial and info.get('later') else info['now']
        self.ui_timers[name] = dict(end=now + total, total=total, kind='rearm')
    elif 'uses' in info:
        left = self.ui_eagle_left.get(name, info['uses_now']) - 1
        self.ui_eagle_left[name] = max(0, left)
        if left > 0:
            self.ui_timers[name] = dict(end=now + info['now'], total=info['now'], kind='gap')
        else:
            self.ui_timers.pop(name, None)
    else:
        self.ui_timers[name] = dict(end=now + info['now'], total=info['now'], kind='cool')
    self.ui_timer_paint()


def ui_timer_text(self, name):
    """Texto da contagem para a coluna e o overlay; '' quando nao ha nada a mostrar."""
    timer = self.ui_timers.get(name)
    if timer:
        return ui_clock(timer['end'] - time.monotonic())
    if name in UI_EAGLE_USES and self.ui_eagle_left.get(name) == 0:
        return 'rearmar'
    return ''


def ui_timer_tick(self):
    try:
        self.ui_mute_step()
        self.ui_read_step()
        self.ui_timer_step()
    except Exception:
        log_activation('Contador de recarga: ' + traceback.format_exc())
    finally:
        self.root.after(250, self.ui_timer_tick)  # nunca para, mesmo se uma volta falhar


def ui_timer_step(self):
    try:
        while True:
            index, name = UI_DONE.get_nowait()
            if not name and isinstance(index, int) and index < len(self.slots):
                name = self.slots[index].get('strategy')
            self.ui_timer_started(name)
    except queue.Empty:
        pass
    now = time.monotonic()
    for name, timer in list(self.ui_timers.items()):
        if timer['end'] <= now:
            del self.ui_timers[name]
            if timer['kind'] != 'gap':
                self.ui_ready_mark(name)
            if timer['kind'] == 'rearm':
                self.ui_eagle_left.clear()
            if timer['kind'] != 'gap':
                self.ui_ready_sound()
                self.status.config(text='%s pronta de novo.' % name.split(' | ', 1)[-1])
    self.ui_timer_paint()


def ui_timer_paint(self):
    for w in getattr(self, 'ui_cool_cells', ()):
        text = self.ui_timer_text(w.ui_name) if w.ui_name else ''
        if text:
            w.configure(text=('⏱ ' + text) if text != 'rearmar' else 'rearmar', fg=UI_ERR if text == 'rearmar' else '#ff9b3d')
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
            label.configure(text=base + ('  ·  ⏱\u00a0' + text.replace(' ', '\u00a0') if text and text != 'rearmar'
                                         else '  ·  rearmar' if text else ''))
            alive.append((label, name, base))
        except tk.TclError:
            pass
    self.ui_overlay_cool = alive


def ui_timer_clear(self, name):
    UiTip.close()
    if name in self.ui_timers or self.ui_eagle_left.get(name) == 0:
        self.ui_timers.pop(name, None)
        self.ui_eagle_left.pop(name, None)
        if name == UI_REARM:
            self.ui_eagle_left.clear()
        self.status.config(text='Contagem de %s zerada.' % name.split(' | ', 1)[-1])
        self.ui_timer_paint()


def ui_ready_file():
    return ui_sound_file().with_name('recarga_pronta.mp3')


def ui_ready_sound(self, test=False):
    if not test and not self.ready_sound.get():
        return
    path = ui_ready_file()
    if not path.exists():
        if test:
            messagebox.showinfo('Helldivers OP', 'O som de recarga pronta ainda não foi adicionado.\n'
                                'Ele entra numa próxima versão; por enquanto a contagem termina em silêncio.',
                                parent=self.root)
        return
    try:
        mci = C.WinDLL('winmm').mciSendStringW
        mci('close %s' % UI_READY_ALIAS, None, 0, None)
        if mci('open "%s" type mpegvideo alias %s' % (path, UI_READY_ALIAS), None, 0, None):
            raise OSError('MCI recusou o arquivo')
        mci('setaudio %s volume to %d' % (UI_READY_ALIAS, 10 * ui_number(self.ready_volume.get(), 5, 100, 80)), None, 0, None)
        mci('play %s from 0' % UI_READY_ALIAS, None, 0, None)
    except Exception:
        log_activation('Som de recarga pronta: ' + traceback.format_exc())


def ui_ready_changed(self, *_):
    self.cfg['ready_sound'] = self.ready_sound.get()
    self.cfg['ready_volume'] = ui_number(self.ready_volume.get(), 5, 100, 80)
    self.save()


def ui_build_ready_sound(self, box):
    """Opcoes do som de recarga pronta, na aba Voz, abaixo do som da captura."""
    self.ui_switch(box, 'Tocar som quando a recarga terminar', self.ready_sound, self.ui_ready_changed, lock=False,
                   tip='Depois que uma estratégia é enviada pela voz ou pelo atalho, o programa conta a recarga '
                       '(coluna RECARGA) e toca um aviso quando ela fica pronta.').pack(anchor='w', pady=(6, 0))
    row = self.ui_line(box, (2, 2))
    self.label(row, 'Volume (%)', INK, ('Segoe UI', 9)).pack(side='left')
    UiButton(row, 'Testar', lambda: self.ui_ready_sound(test=True), width=70, height=26).pack(side='right', padx=(8, 0))
    tk.Label(row, textvariable=self.ready_volume, bg=PANEL, fg=GOLD, width=4, anchor='e',
             font=('Segoe UI', 9, 'bold')).pack(side='right')
    tk.Scale(row, from_=5, to=100, orient='horizontal', variable=self.ready_volume, showvalue=False, bg=GOLD,
             activebackground='#ffe15b', troughcolor='#2a2f37', highlightthickness=0, bd=0, sliderrelief='flat',
             sliderlength=14, width=9, length=150, command=lambda v: self.root.after_idle(self.ui_ready_changed)
             ).pack(side='right', pady=4)
