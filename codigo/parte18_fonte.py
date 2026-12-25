

# ---------------------------------------------------------------- fonte do contador
# Oxanium Bold (SIL Open Font License, texto em _internal/fontes/OFL.txt) com os sinais de seta e de visto desenhados
# no mesmo traco. Todos os numeros tem a mesma largura, entao o tempo nao se mexe a cada segundo. E carregada so para
# este programa: nada e instalado no Windows. Se faltar, usa uma fonte do proprio Windows.

UI_TIMER_FAMILY = 'HDOP Contador'
UI_TIMER_FONT = {'family': ('Segoe UI', 'bold')}


def ui_font_load(root):
    path = Path(getattr(sys, '_MEIPASS', Path(sys.executable).parent / '_internal')) / 'fontes' / 'contador.ttf'
    try:
        if sys.platform == 'win32' and path.is_file():
            add = C.WinDLL('gdi32').AddFontResourceExW
            add.restype, add.argtypes = C.c_int, [W.LPCWSTR, W.DWORD, C.c_void_p]
            add(str(path), 0x10, None)  # FR_PRIVATE
        known = set(root.tk.splitlist(root.tk.call('font', 'families')))
        for family, *more in ((UI_TIMER_FAMILY,), ('Bahnschrift', 'bold'), ('Segoe UI', 'bold')):
            if family in known:
                UI_TIMER_FONT['family'] = (family, *more)
                break
    except Exception:
        log_activation('Fonte do contador: ' + traceback.format_exc())


def ui_timer_font(size):
    family, *more = UI_TIMER_FONT['family']
    return (family, size, *more)


def ui_timer_look(self, name):
    """(texto, cor, e_palavra) do contador da estrategia, igual na tabela e no overlay. Texto vazio: nada a mostrar."""
    text = self.ui_timer_text(name)
    if text in ('rearmar', 'pronta'):
        return text.upper(), UI_ERR if text == 'rearmar' else UI_OK, True
    if text.startswith('chega '):
        return '↓\u00a0' + text[6:], '#6cb8ff', False
    if text:
        checked, fixed = self.ui_timer_checked(name)
        return text + (UI_CHECK if checked else ''), UI_FIXED_COLOR if fixed else '#ff9b3d', False
    return '', '', False


def ui_timer_paint(self):
    for w in getattr(self, 'ui_cool_cells', ()):
        text, color, word = self.ui_timer_look(w.ui_name) if w.ui_name else ('', '', False)
        if text:
            w.configure(text=text, fg=color, font=ui_timer_font(8 if word else 11))
            w.ui_timing = True
        elif getattr(w, 'ui_timing', False):
            w.ui_timing = False
            self.ui_cooldown_refresh()
    alive = []
    for label, name, place in self.ui_overlay_cool:
        try:
            if not label.winfo_exists():
                continue
            text, color, word = self.ui_timer_look(name)
            if text:
                label.configure(text=text, fg=color, font=ui_timer_font(label.ui_sizes[word]))
                if not label.winfo_manager():
                    label.pack(**place)
            elif label.winfo_manager():
                label.configure(text='')
                label.pack_forget()
            alive.append((label, name, place))
        except tk.TclError:
            pass
    self.ui_overlay_cool = alive
    self.ui_ready_paint()
