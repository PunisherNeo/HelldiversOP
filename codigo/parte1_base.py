# -*- coding: utf-8 -*-
"""Helldivers OP 1.22 - camada de interface e alteracoes sobre a versao 1.0.

Este arquivo e executado dentro do modulo original (HelldiversOP.pyw), logo antes de main().
Ele substitui apenas metodos de apresentacao da classe App; voz, atalhos globais, captura,
reconhecimento, execucao das sequencias e licenca continuam sendo os do programa original.
"""

UI_VERSION = '1.22'
UI_DEFAULT_SIZE = (1100, 720)
UI_MIN_SIZE = (940, 560)
UI_OK, UI_OFF, UI_WARN, UI_ERR = '#4cc46a', '#7b828c', '#ffd02b', '#ff5d4d'
UI_PAGES = (
    ('ops', 'Operações'),
    ('voz', 'Voz'),
    ('overlay', 'Overlay'),
    ('estrategias', 'Estratégias'),
    ('nave', 'Nave'),
    ('acoes', 'Ações'),
    ('config', 'Configurações'),
)
UI_REARM = 'Geral | Rearmamento da Águia'
UI_DEFAULT_PROFILE = 'Configuração padrão'
UI_OVERLAY_THEMES = {
    'Padrão': dict(bg='#10151b', row='#1b222b', border='#665727', name='#e0e5e9'),
    'Discreto': dict(bg='#0c0e12', row='#0c0e12', border='#0c0e12', name='#b6bdc6'),
    'Alto contraste': dict(bg='#000000', row='#000000', border='#ffd02b', name='#ffffff'),
}
UI_OVERLAY_LAYOUTS = ('Vertical', 'Horizontal')
UI_OVERLAY_DEFAULT = dict(scale=100, alpha=88, theme='Padrão', title=True, icon=True,
                          name=True, phrase=True, arrows=False, base=False, extras=True, layout='Vertical',
                          cooldown=False, ready=True)


# ---------------------------------------------------------------- componentes

class UiText:
    """Mesma interface de Label usada pelos servicos (config/cget), sem estar presa a uma aba."""

    def __init__(self, root, text=''):
        self.var = tk.StringVar(root, text)

    def config(self, text=None, **_):
        if text is not None:
            self.var.set(text)

    configure = config

    def cget(self, _key):
        return self.var.get()


class UiTip:
    """Dica que aparece ao parar o mouse. 'text' pode ser funcao; texto vazio nao mostra nada.

    So existe uma dica por vez no programa. Num quadro com textos dentro, basta ligar a dica ao quadro:
    passar de um texto para outro dentro dele nao fecha nem reabre a dica.
    """
    current = None

    def __init__(self, widget, text):
        self.widget, self.text, self.win, self.job = widget, text, None, None
        widget.bind('<Enter>', self.wait, add='+')
        widget.bind('<Leave>', self.leave, add='+')
        for event in ('<ButtonPress>', '<Destroy>'):
            widget.bind(event, self.hide, add='+')

    @classmethod
    def close(cls):
        """Fecha a dica aberta, se houver (o texto dela muda depois de um clique)."""
        if cls.current is not None:
            cls.current.hide()

    def leave(self, event):
        under = self.widget.winfo_containing(event.x_root, event.y_root)
        # A janela da dica e filha do quadro, mas passar por cima dela conta como sair.
        if under is None or under.winfo_toplevel() is not self.widget.winfo_toplevel() or \
                not str(under).startswith(str(self.widget) + '.'):
            self.hide()

    def wait(self, _event=None):
        if UiTip.current is self and (self.job is not None or self.win is not None):
            return
        if UiTip.current is not None:
            UiTip.current.hide()
        UiTip.current = self
        self.job = self.widget.after(450, self.show)

    def show(self):
        self.job = None
        text = self.text() if callable(self.text) else self.text
        if not text:
            return
        self.win = win = tk.Toplevel(self.widget)
        win.withdraw()
        win.overrideredirect(True)
        tk.Label(win, text=text, bg='#20242b', fg=INK, font=('Segoe UI', 9), justify='left', wraplength=340,
                 padx=8, pady=5, highlightthickness=1, highlightbackground='#68531c').pack()
        win.update_idletasks()
        x = min(self.widget.winfo_rootx(), win.winfo_screenwidth() - win.winfo_reqwidth() - 8)
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        if y + win.winfo_reqheight() > win.winfo_screenheight() and y > 0:
            y = self.widget.winfo_rooty() - win.winfo_reqheight() - 4
        win.geometry('+%d+%d' % (x, y))
        win.attributes('-topmost', True)
        win.deiconify()

    def hide(self, _event=None):
        if self.job is not None:
            try:
                self.widget.after_cancel(self.job)
            except tk.TclError:
                pass
            self.job = None
        if self.win is not None:
            try:
                self.win.destroy()
            except tk.TclError:
                pass
            self.win = None
        if UiTip.current is self:
            UiTip.current = None


class UiButton(OpsButton):
    """OpsButton que tambem aceita configure(state=...), para entrar em self.fields."""

    def configure(self, cnf=None, **kw):
        state = kw.pop('state', None)
        if state is not None:
            self.enabled = state != 'disabled'
            tk.Canvas.configure(self, cursor='hand2' if self.enabled else 'arrow')
            self.draw()
        if cnf or kw:
            return tk.Canvas.configure(self, cnf, **kw)

    config = configure

    def draw(self):
        OpsButton.draw(self)
        if not self.enabled:
            for item in self.find_all():
                kind = self.type(item)
                if kind == 'text':
                    self.itemconfigure(item, fill='#6d747e')
                elif kind == 'polygon' and self.itemcget(item, 'fill') not in ('', '#08090b'):
                    self.itemconfigure(item, fill='#1a1d23', outline=EDGE)


class UiActivation(ActivationButton):
    """Botao global. Reaproveita set_mode(texto, primario) chamado pelo programa."""

    def set_mode(self, text, primary):
        text = text.replace('PAUSAR ATALHOS E VOZ', 'DESATIVAR ATALHOS E VOZ')
        self.primary = primary
        color = BG if primary else '#d6ffe0'
        self.configure(text=text, fg=color, activeforeground=color)
        self.paint()

    def paint(self, event=None):
        from PIL import Image, ImageDraw, ImageTk
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10 or h < 10:
            return
        im = Image.new('RGB', (w, h), self.master.cget('bg'))
        ImageDraw.Draw(im).rounded_rectangle(
            (1, 1, w - 2, h - 2), radius=8,
            fill=GOLD if self.primary else '#1d4a2c', outline='#dfb326' if self.primary else UI_OK)
        self._surface = ImageTk.PhotoImage(im)
        self.configure(image=self._surface, width=w, height=h, padx=0, pady=0)


class UiScroll(tk.Frame):
    """Area com rolagem vertical; a barra so aparece quando falta altura."""

    def __init__(self, parent, bg):
        super().__init__(parent, bg=bg)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, minsize=11)
        self.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0, width=10, height=10)
        self.canvas.grid(row=0, column=0, sticky='nsew')
        self.bar = ttk.Scrollbar(self, orient='vertical', style='Ops.Vertical.TScrollbar', command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.moved)
        # Lugar da barra sempre reservado: se ela mudasse a largura do conteudo, poderia aparecer e sumir sem parar.
        self.columnconfigure(1, minsize=max(11, self.bar.winfo_reqwidth() + 2))
        self.body = tk.Frame(self.canvas, bg=bg)
        self.item = self.canvas.create_window(0, 0, window=self.body, anchor='nw')
        self.canvas.bind('<Configure>', lambda e: self.canvas.itemconfigure(self.item, width=e.width), add='+')
        self.body.bind('<Configure>', lambda e: self.canvas.configure(scrollregion=(0, 0, e.width, e.height)))

    def moved(self, first, last):
        self.bar.set(first, last)
        if float(first) <= 0 and float(last) >= 1:
            self.bar.grid_remove()
        else:
            self.bar.grid(row=0, column=1, sticky='ns', padx=(2, 0))

    def wheel(self, delta):
        if self.bar.winfo_ismapped():
            self.canvas.yview_scroll(-1 if delta > 0 else 1, 'units')


class UiCards(tk.Frame):
    """Distribui os cartoes em duas colunas quando ha largura e em uma quando nao ha."""

    def __init__(self, parent, app, split=820):
        super().__init__(parent, bg=BG)
        self.app, self.split, self.cards, self.columns = app, split, [], None
        self.left, self.right = tk.Frame(self, bg=BG), tk.Frame(self, bg=BG)
        self.columnconfigure(0, weight=1, uniform='cards')
        self.left.grid(row=0, column=0, sticky='new')
        self.bind('<Configure>', self.arrange)

    def card(self, title, side='left', tip=None):
        box = tk.Frame(self, bg=PANEL, padx=14, pady=10, highlightthickness=1, highlightbackground=EDGE)
        head = tk.Frame(box, bg=PANEL)
        head.pack(fill='x', pady=(0, 6))
        self.app.label(head, title, GOLD, ('Segoe UI', 10, 'bold')).pack(side='left')
        if tip:
            self.app.ui_info(head, tip).pack(side='left', padx=6)
        self.cards.append((box, side))
        return box

    def arrange(self, event=None):
        columns = 2 if self.winfo_width() >= self.split else 1
        if columns == self.columns:
            return
        self.columns = columns
        if columns == 2:
            self.columnconfigure(1, weight=1, uniform='cards')
            self.right.grid(row=0, column=1, sticky='new', padx=(8, 0))
        else:
            self.right.grid_remove()
            self.columnconfigure(1, weight=0, uniform='')
        for box, _ in self.cards:
            box.pack_forget()
        for box, side in self.cards:
            box.pack(in_=self.right if side == 'right' and columns == 2 else self.left, fill='x', pady=(0, 8))


def ui_tab_icon(root, name, color):
    """Icones das abas, desenhados em 4x e reduzidos."""
    from PIL import Image, ImageDraw, ImageTk
    im = Image.new('RGBA', (72, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if name == 'ops':
        d.ellipse((12, 12, 60, 60), outline=color, width=6)
        for box in ((33, 2, 39, 22), (33, 50, 39, 70), (2, 33, 22, 39), (50, 33, 70, 39)):
            d.rectangle(box, fill=color)
        d.ellipse((31, 31, 41, 41), fill=color)
    elif name == 'voz':
        d.rounded_rectangle((26, 4, 46, 42), radius=10, fill=color)
        d.arc((14, 18, 58, 56), 0, 180, fill=color, width=6)
        d.rectangle((33, 54, 39, 66), fill=color)
        d.rectangle((22, 63, 50, 69), fill=color)
    elif name == 'overlay':
        d.rounded_rectangle((4, 10, 68, 56), radius=6, outline=color, width=6)
        d.rectangle((14, 20, 34, 46), fill=color)
        d.rectangle((24, 62, 48, 68), fill=color)
    elif name == 'estrategias':
        d.rounded_rectangle((6, 6, 66, 66), radius=8, outline=color, width=6)
        d.rectangle((33, 20, 39, 52), fill=color)
        d.rectangle((20, 33, 52, 39), fill=color)
    elif name == 'nave':
        d.polygon([(36, 2), (50, 40), (66, 58), (66, 66), (44, 58), (28, 58), (6, 66), (6, 58), (22, 40)], fill=color)
        d.rectangle((30, 58, 42, 70), fill=color)
    elif name == 'acoes':
        d.polygon([(42, 2), (14, 40), (32, 40), (26, 70), (58, 28), (38, 28)], fill=color)
    else:
        for k in range(8):
            a = math.pi * k / 4
            x, y = 36 + 27 * math.cos(a), 36 + 27 * math.sin(a)
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=color)
        d.ellipse((12, 12, 60, 60), fill=color)
        d.ellipse((26, 26, 46, 46), fill=(0, 0, 0, 0))
    return ImageTk.PhotoImage(im.resize((18, 18), Image.Resampling.LANCZOS), master=root)


# ---------------------------------------------------------------- metodos de apoio da App

def ui_info(self, parent, text):
    """Pequeno icone de informacao com dica, no lugar de textos longos."""
    w = tk.Label(parent, text='ⓘ', bg=parent.cget('bg'), fg=MUTED, font=('Segoe UI', 10), cursor='question_arrow')
    UiTip(w, text)
    return w


def ui_switch(self, parent, text, var, command, lock=True, tip=None):
    """Chave liga/desliga. lock=True: fica bloqueada com os atalhos ativos, como no original."""
    w = ttk.Checkbutton(parent, text=text, variable=var, style='OpsSwitch.TCheckbutton', command=command)
    if lock:
        self.fields.append((w, 'normal'))
    if tip:
        UiTip(w, tip)
    return w


def ui_spin(self, parent, var, low, high, step, command, width=5, lock=True):
    w = tk.Spinbox(parent, from_=low, to=high, increment=step, textvariable=var, width=width, bg=FIELD, fg=INK,
                   disabledbackground=FIELD, buttonbackground=FIELD, insertbackground=INK, relief='flat', bd=0,
                   highlightthickness=1, highlightbackground=EDGE, highlightcolor=GOLD, font=('Segoe UI', 10),
                   command=command)
    w.bind('<FocusOut>', lambda e: command())
    w.bind('<Return>', lambda e: command())
    if lock:
        self.fields.append((w, 'normal'))
    return w


def ui_line(self, parent, pady=3):
    row = tk.Frame(parent, bg=parent.cget('bg'))
    row.pack(fill='x', pady=pady)
    return row


def ui_wrap(label, low=100, margin=4):
    """Quebra o texto na largura que o rotulo recebeu.

    width=1: o rotulo pede sempre a mesma largura, seja qual for o texto. Sem isso, a quebra mudava a largura
    pedida, que mudava a da coluna, que mudava a quebra, e a tela podia ficar se redesenhando sem parar.
    """
    label.configure(width=1)

    def fit(event):
        value = max(low, event.width - margin)
        if label.ui_wrapped != value:
            label.ui_wrapped = value
            label.configure(wraplength=value)

    label.ui_wrapped = None
    label.bind('<Configure>', fit, add='+')


def ui_fact(self, parent, name, value):
    """Linha 'nome: valor' dos cartoes; value pode ser texto fixo ou StringVar."""
    row = self.ui_line(parent, 2)
    self.label(row, name, MUTED, ('Segoe UI', 9)).pack(side='left', anchor='n')
    kw = {'textvariable': value} if isinstance(value, tk.Variable) else {'text': value}
    w = tk.Label(row, bg=row.cget('bg'), fg=INK, font=('Segoe UI', 9), anchor='e', justify='right', **kw)
    w.pack(side='right', fill='x', expand=True, padx=(10, 0))
    ui_wrap(w, 80)
    return w


def ui_ask_name(self, title, value=''):
    """Pergunta um nome numa janela no padrao visual do programa. Devolve None se cancelar."""
    win = tk.Toplevel(self.root)
    win.title('Helldivers OP | ' + title)
    win.configure(bg=PANEL, padx=18, pady=14)
    win.transient(self.root)
    win.resizable(False, False)
    answer, var = [], tk.StringVar(win, value)
    self.label(win, title.upper(), GOLD, ('Segoe UI', 11, 'bold')).pack(anchor='w')
    entry = self.entry(win, var, INK)
    entry.configure(width=38)
    entry.pack(fill='x', pady=(8, 2), ipady=5)
    note = self.label(win, '', UI_ERR, ('Segoe UI', 9))
    note.pack(anchor='w')

    def accept(_event=None):
        name = ' '.join(var.get().split())
        if not name or len(name) > 40:
            note.config(text='Use de 1 a 40 caracteres.')
        elif name != value and name.casefold() in [n.casefold() for n in self.cfg['profiles'] if n != value]:
            note.config(text='Já existe um perfil com esse nome.')
        else:
            answer.append(name)
            win.destroy()

    bar = tk.Frame(win, bg=PANEL)
    bar.pack(fill='x', pady=(8, 0))
    UiButton(bar, 'Confirmar', accept, primary=True, width=120, height=32).pack(side='right')
    UiButton(bar, 'Cancelar', win.destroy, width=105, height=32).pack(side='right', padx=6)
    win.bind('<Return>', accept)
    win.bind('<Escape>', lambda e: win.destroy())
    entry.focus_set()
    entry.select_range(0, 'end')
    win.grab_set()
    self.root.wait_window(win)
    return answer[0] if answer else None


def show_page(self, name):
    """Troca de aba: so mostra e esconde quadros; nenhum servico e tocado."""
    for key, frame in self.ui_frames.items():
        if key != name:
            frame.pack_forget()
    self.ui_frames[name].pack(fill='both', expand=True)
    self.ui_page = name
    for key, (tab, icon, text, line, images) in self.ui_tabs.items():
        chosen = key == name
        icon.configure(image=images[chosen])
        text.configure(fg=GOLD if chosen else '#c3c9d1')
        line.configure(bg=GOLD if chosen else BG)
    if name == 'overlay':
        self.ui_overlay_preview()
    elif name == 'nave':
        self.ui_ship_refresh()


def ui_wheel(self, event):
    try:
        w = self.root.winfo_containing(event.x_root, event.y_root)
    except (KeyError, tk.TclError):  # lista aberta de um seletor
        return
    while w is not None and not isinstance(w, tk.Toplevel):
        if isinstance(w, UiScroll):
            return w.wheel(event.delta)
        w = w.master
