

# ---------------------------------------------------------------- acoes com tecla combinada (Alt+F10, Ctrl+Shift+M...)
# A combinacao fica no campo novo 'output_mod' da acao, nos mesmos bits dos atalhos (1 Alt, 2 Ctrl, 4 Shift).
# Uma versao antiga do programa ignora o campo e envia so a tecla.

UI_COMBO = ((2, 17, 'Ctrl'), (1, 18, 'Alt'), (4, 16, 'Shift'))
UI_COMBO_SAME = {17: 2, 162: 2, 163: 2, 18: 1, 164: 1, 165: 1, 16: 4, 160: 4, 161: 4}
UI_COMBO_STEP = .03  # folga entre os modificadores e a tecla, para o jogo ou outro programa ver a combinacao inteira
ui_original_action_slots = action_slots
ui_original_execute_action = execute_action


def ui_combo_mod(mod, k):
    """Modificadores validos para acompanhar a tecla k (Ctrl nao acompanha o proprio Ctrl)."""
    try:
        return int(mod or 0) & 7 & ~UI_COMBO_SAME.get(k, 0) if k else 0
    except (TypeError, ValueError):
        return 0


def action_slots(data=None):
    items = ui_original_action_slots(data)
    for i, item in enumerate(items):
        raw = data[i] if isinstance(data, list) and i < len(data) and isinstance(data[i], dict) else {}
        item['output_mod'] = ui_combo_mod(raw.get('output_mod'), item['output'])
    return items


def ui_action_name(a):
    return key_name(a.get('output_mod', 0), a['output']) if a and a['output'] else ''


def execute_action(slot, cancel, notify, trigger_key=0):
    """Tecla sozinha: envio original. Combinada: aperta Ctrl/Alt/Shift, depois a tecla, e solta tudo na ordem inversa."""
    mods = ui_combo_mod(slot.get('output_mod'), slot['output'])
    if not mods:
        return ui_original_execute_action(slot, cancel, notify, trigger_key)
    result, held = 'Ação cancelada.', []
    try:
        deadline = time.monotonic() + 4
        ms = clamp_interval(slot.get('interval', 50))
        hold = ms / 1000
        keys = [17, 18, 16, 91, 92] + ([trigger_key] if trigger_key else [])
        while any(down(k) for k in keys):
            if cancel.wait(.01):
                return
            if time.monotonic() > deadline:
                result = 'Solte as teclas modificadoras para executar a ação.'
                return
        if cancel.wait(max(.02, hold)):
            return
        for k in [vk for bit, vk, _ in UI_COMBO if mods & bit]:
            held.append(k)
            send_virtual(k)
        if cancel.wait(UI_COMBO_STEP):
            return
        held.append(slot['output'])
        send_virtual(slot['output'])
        if cancel.wait(hold):
            return
        send_virtual(held.pop(), True)
        if cancel.wait(UI_COMBO_STEP):
            return
        result = 'Ação enviada: %s (%s ms)' % (ui_action_name(slot), ms)
    except Exception as e:
        result = str(e)
    finally:
        for k in reversed(held):  # nenhuma tecla pode ficar presa, mesmo com erro ou cancelamento no meio
            try:
                send_virtual(k, True)
            except Exception as e:
                result = str(e)
        notify(result)


def ui_action_clash(self, a):
    """Combinacao que e atalho do proprio programa: enviar dispararia o atalho de novo. Devolve o motivo ou ''."""
    out = (a.get('output_mod', 0), a['output'])
    if out == (2, 122):
        return 'Ctrl+F11 é o atalho da captura. Escolha outra tecla a enviar.'
    if UI_MUTE['key'] and (out == (UI_MUTE['mod'], UI_MUTE['key'])):
        return '%s é a tecla de silenciar a voz. Escolha outra tecla a enviar.' % key_name(*out)
    if a['key'] and out == (a['mod'], a['key']):
        return 'A tecla a enviar é igual ao atalho desta ação. Mude uma das duas.'
    for s in self.slots:
        if s['code'] and s['key'] and (out == (s['mod'], s['key']) or
                                       (UI_SHIFT['on'] and out == (s['mod'] | 4, s['key']))):
            return '%s é atalho da linha %d. Escolha outra tecla a enviar.' % (key_name(*out), self.slots.index(s) + 1)
    for i, other in enumerate(self.actions):
        if i != self.ui_action_index and other['output'] and other['key'] and out == (other['mod'], other['key']):
            return '%s é atalho de outra ação. Escolha outra tecla a enviar.' % key_name(*out)
        if i != self.ui_action_index and other['output'] and a['key'] and \
                (a['mod'], a['key']) == (other.get('output_mod', 0), other['output']):
            return 'O atalho %s é o que outra ação envia. Escolha outro atalho.' % key_name(a['mod'], a['key'])
    return ''


def action_output(self, event):
    """Tecla ou combinacao apertada no campo. Sem evento (botao direito), limpa."""
    if self.active or self.ui_action_index is None:
        return 'break'
    if event is not None and event.keysym == 'Tab':
        return None
    k = event.keycode if event is not None else 0
    if k and not valid_output(k):
        return 'break'
    mods = sum(bit for bit, vk, _ in UI_COMBO if k and down(vk))
    self.ui_action_draft.update(output=k, output_mod=ui_combo_mod(mods, k))
    self.action_output_show()
    return 'break'


def action_output_mods(self):
    """Ctrl, Alt e Shift marcados com o mouse."""
    a = self.ui_action_draft
    if a is not None and not self.active:
        a['output_mod'] = ui_combo_mod(sum(bit for bit, var in self.ui_action_mods.items() if var.get()), a['output'])
    self.action_output_show()


def action_output_show(self):
    a = self.ui_action_draft
    mods = a.get('output_mod', 0) if a else 0
    self.ui_action_vars['output'].set(ui_action_name(a))
    for bit, var in self.ui_action_mods.items():
        var.set(bool(mods & bit))
    if not a or not a['output']:
        note = ''
    elif (mods, a['output']) == (1, 115):
        note = 'Cuidado: Alt+F4 fecha a janela que estiver em foco, inclusive o jogo.'
    elif mods & 2:
        note = 'Se o menu de estratégias estiver no Ctrl, o jogo também vai abri-lo ao receber a combinação.'
    else:
        note = ''
    self.ui_action_note.configure(text=note, fg=GOLD if note else MUTED)
