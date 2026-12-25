

# ---------------------------------------------------------------- envio com o Shift apertado

UI_SHIFT = {'on': True}  # espelha a opcao da tela; lido pela sequencia e pelo laco de atalhos
UI_SHIFT_IDS = 20000     # identificadores dos atalhos extras, longe dos originais (100 + indice)
ui_sending = threading.local()
ui_original_down = down
ui_original_execute = execute


def down(k):
    """Tecla apertada? Durante o envio de uma estrategia, com a opcao ligada, o Shift nao conta."""
    if k == 16 and getattr(ui_sending, 'free', False):
        return False
    return ui_original_down(k)


def execute(*args, **kwargs):
    """Sequencia original; so muda se ela espera ou nao voce soltar o Shift. Ctrl, Alt e Windows seguem iguais."""
    ui_sending.free = UI_SHIFT['on']
    try:
        return ui_original_execute(*args, **kwargs)
    finally:
        ui_sending.free = False


def hotkey_loop(slots, stop, events):
    """Laco original de atalhos mais, com a opcao ligada, a versao com Shift do atalho de cada estrategia.

    Para o Windows, Ctrl+4 e Ctrl+Shift+4 sao atalhos diferentes. Se a versao com Shift ja tiver dono
    (outra linha, uma acao ou outro programa), ela e ignorada e o atalho normal continua valendo.
    """
    registered, extra = [], []
    muting = None  # None: nao pediu; False: a tecla ja tem dono
    msg = W.MSG()

    def shifted():
        for ident in extra:
            user32.UnregisterHotKey(None, ident)
        extra.clear()
        if not UI_SHIFT['on']:
            return
        for s in slots:
            if s.get('code') and s.get('kind') != 'action' and not s['mod'] & 4:
                ident = UI_SHIFT_IDS + s['index']
                if user32.RegisterHotKey(None, ident, s['mod'] | 4 | 16384, s['key']):
                    extra.append(ident)
        if muting and not UI_MUTE['mod'] & 4 and \
                user32.RegisterHotKey(None, UI_MUTE_IDENT + 1, UI_MUTE['mod'] | 4 | 16384, UI_MUTE['key']):
            extra.append(UI_MUTE_IDENT + 1)

    try:
        user32.PeekMessageW(C.byref(msg), None, 0, 0, 0)
        for s in slots:
            ident = 100 + s['index']
            if not user32.RegisterHotKey(None, ident, s['mod'] | 16384, s['key']):
                events.put(('hot_error', 'Atalho ocupado: ' + key_name(s['mod'], s['key'])))
                return
            registered.append(ident)
        count = len(registered)
        # O laco do Ctrl+F11 usa esta mesma funcao; a tecla de silenciar so entra no das estrategias.
        if UI_MUTE['key'] and UI_MUTE['voice'] and any('code' in s or s.get('kind') == 'action' for s in slots):
            muting = bool(user32.RegisterHotKey(None, UI_MUTE_IDENT, UI_MUTE['mod'] | 16384, UI_MUTE['key']))
            if muting:
                registered.append(UI_MUTE_IDENT)
        state = UI_SHIFT['on']
        shifted()
        events.put(('hot_ready', count))
        if muting is False:
            events.put(('status', 'Atalhos ativos, mas a tecla de silenciar a voz (%s) já está em uso. Escolha outra na aba Voz.'
                        % key_name(UI_MUTE['mod'], UI_MUTE['key'])))
        while not stop.is_set():
            while user32.PeekMessageW(C.byref(msg), None, 786, 786, 1):
                ident = int(msg.wParam)
                if ident >= UI_MUTE_IDENT:
                    ui_mute_set(not UI_MUTE['on'])
                    continue
                events.put(('hot', ident - (UI_SHIFT_IDS if ident >= UI_SHIFT_IDS else 100)))
            if state != UI_SHIFT['on']:
                state = UI_SHIFT['on']
                shifted()
            stop.wait(.015)
    except Exception as e:
        events.put(('hot_error', str(e)))
    finally:
        for ident in registered + extra:
            user32.UnregisterHotKey(None, ident)


def ui_shift_changed(self):
    self.save()
    self.status.config(text='Estratégias são enviadas mesmo com o Shift apertado.' if self.shift_send.get()
                       else 'Com o Shift apertado, a estratégia espera você soltar a tecla.')
