

# ---------------------------------------------------------------- estrategias cadastradas pelo usuario
#
# Ficam em <pasta de configuracoes>/estrategias: estrategias.json + um PNG por estrategia. Essa pasta
# sobrevive a troca de versao do programa. Na abertura (e tambem no processo que faz a captura) elas
# entram no mesmo CATALOG das originais, entao valem na lista, na voz, no overlay e no reconhecimento.

UI_USER_DIR = CONFIG.parent / 'estrategias'
UI_USER_FILE = UI_USER_DIR / 'estrategias.json'
UI_USER = []  # [{'name', 'code', 'phrase'}], na ordem de cadastro
UI_GROUPS = ('Orbital', 'Águia', 'Suporte', 'Mochila', 'Veículo', 'Sentinela', 'Defesa', 'Geral', 'Missão', 'Evento')
UI_GEAR = UI_GROUPS[:7]  # categorias que a captura de equipamento procura
UI_GROUP_COLORS = dict(Orbital='red', Águia='red', Evento='red', Suporte='blue', Mochila='blue', Veículo='blue',
                       Sentinela='green', Defesa='green', Geral='yellow', Missão='yellow')


def ui_icon_name(name):
    return hashlib.sha256(name.encode('utf-8')).hexdigest()[:20] + '.png'


class UiHome(type(HOME)):
    """HOME / 'referencias' / arquivo.png passa a procurar primeiro nas estrategias do usuario."""

    def with_segments(self, *parts):
        return Path(*parts)

    def __truediv__(self, key):
        path = super().__truediv__(key)
        return UiReferences(path) if key == 'referencias' else path


class UiReferences(type(HOME)):
    def with_segments(self, *parts):
        return Path(*parts)

    def __truediv__(self, key):
        mine = UI_USER_DIR / str(key)
        return mine if str(key).endswith('.png') and mine.is_file() else super().__truediv__(key)


def ui_user_problem(name, code, ignore=None):
    """Devolve o motivo pelo qual a estrategia nao pode ser aceita, ou ''."""
    group, _, title = name.partition(' | ')
    if group not in UI_GROUPS or not title.strip() or '|' in title or len(title) > 60:
        return 'Preencha o nome (até 60 caracteres, sem o sinal |).'
    if not 3 <= len(code) <= 32 or set(code) - set(ARROWS):
        return 'A sequência precisa de pelo menos 3 setas.'
    if name.casefold() in [n.casefold() for n, _, _ in CATALOG if n != ignore]:
        return 'Já existe uma estratégia com esse nome nessa categoria.'
    return ''


def ui_user_register(item):
    CATALOG.append((item['name'], item['code'], item['phrase']))
    CATALOG_MAP[item['name']] = (item['code'], item['phrase'])
    OLD_PHRASES.setdefault(item['name'], item['phrase'])


def ui_user_load():
    try:
        data = json.loads(UI_USER_FILE.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return
    except (OSError, ValueError) as e:
        return log_activation('Estratégias cadastradas: ' + str(e))
    for raw in data if isinstance(data, list) else []:
        if not isinstance(raw, dict):
            continue
        item = {k: str(raw.get(k, '')).strip() for k in ('name', 'code', 'phrase')}
        # Se uma versao nova do programa ja trouxer a estrategia, vale a original.
        if not ui_user_problem(item['name'], item['code']):
            UI_USER.append(item)
            ui_user_register(item)


def ui_user_store():
    UI_USER_DIR.mkdir(parents=True, exist_ok=True)
    tmp = UI_USER_FILE.with_suffix('.tmp')
    tmp.write_text(json.dumps(UI_USER, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(UI_USER_FILE)


def ui_catalog_names():
    """Nomes para os seletores: as cadastradas aparecem junto da propria categoria."""
    names = [n for n, _, _ in CATALOG]
    mine = {item['name'] for item in UI_USER}
    out = [n for n in names if n not in mine]
    for item in UI_USER:
        group = item['name'].split(' | ')[0]
        same = [i for i, n in enumerate(out) if n.split(' | ')[0] == group]
        out.insert(same[-1] + 1 if same else len(out), item['name'])
    return out


def ui_snap(im, box):
    """Encaixa um recorte aproximado na moldura colorida do icone. Devolve o proprio box se nao achar."""
    if box[2] >= 12:
        for work in (60, 74, 50):  # outra escala resolve molduras finas que cairam entre dois pontos
            found = ui_snap_at(im, box, work)
            if found:
                return found
    return box


def ui_snap_at(im, box, work):
    """Procura a moldura com a selecao reduzida a 'work' pontos e folga de 25% em volta."""
    from PIL import Image
    x, y, size = box
    k, pad = size / work, work // 4
    area = im.crop((round(x - pad * k), round(y - pad * k), round(x + (work + pad) * k), round(y + (work + pad) * k)))
    n = work + 2 * pad
    area = area.convert('RGB').resize((n, n), Image.Resampling.BILINEAR)
    pix = list(area.getdata())

    def tone(p):
        hi, lo = max(p), min(p)
        if hi < 90 or hi - lo < 35:
            return 0
        r, g, b = p
        return 1 if r == hi and g < r * .72 else 2 if b == hi else 3 if g == hi else 4

    tones = [tone(p) for p in pix]
    best = (0, None)
    for common in (1, 2, 3, 4):  # cada cor em separado: o icone vizinho pode ter outra
        if tones.count(common) < 100:
            continue
        mask = [t == common for t in tones]
        rows = [[0] * (n + 1) for _ in range(n)]
        cols = [[0] * (n + 1) for _ in range(n)]
        for a in range(n):
            for b in range(n):
                rows[a][b + 1] = rows[a][b] + mask[a * n + b]
                cols[a][b + 1] = cols[a][b] + mask[b * n + a]
        for s in range(round(work * .6), min(round(work * 1.4), n) + 1):
            for left in range(n - s + 1):
                right = left + s - 1
                for top in range(n - s + 1):
                    bottom = top + s - 1
                    side = min(rows[top][right + 1] - rows[top][left], rows[bottom][right + 1] - rows[bottom][left])
                    if side < s * .8:
                        continue
                    side = min(side, cols[left][bottom + 1] - cols[left][top], cols[right][bottom + 1] - cols[right][top])
                    if side < s * .8:
                        continue
                    outside = 0
                    if top:
                        outside += rows[top - 1][right + 1] - rows[top - 1][left]
                    if bottom + 1 < n:
                        outside += rows[bottom + 1][right + 1] - rows[bottom + 1][left]
                    if left:
                        outside += cols[left - 1][bottom + 1] - cols[left - 1][top]
                    if right + 1 < n:
                        outside += cols[right + 1][bottom + 1] - cols[right + 1][top]
                    score = side / s - outside / (4 * s)
                    if score > best[0] + 1e-9:
                        best = (score, (left, top, s))
    if best[1] is None or best[0] < .6:
        return None
    left, top, s = best[1]
    return (x + (left - pad) * k, y + (top - pad) * k, s * k)


class UiCrop:
    """Janela de recorte: um quadrado sobre a imagem, com zoom, encaixe na moldura e previa."""

    def __init__(self, app, image):
        from PIL import Image
        self.app, self.image, self.result = app, image.convert('RGB'), None
        w, h = self.image.size
        self.win = win = tk.Toplevel(app.root)
        win.title('Helldivers OP | Recortar ícone')
        win.configure(bg=PANEL)
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        win.geometry('%dx%d+%d+%d' % (round(sw * .86), round(sh * .82), round(sw * .07), round(sh * .05)))
        win.minsize(720, 460)
        side = tk.Frame(win, bg=PANEL, padx=14, pady=12)
        side.pack(side='right', fill='y')
        app.label(side, 'RECORTE DO ÍCONE', GOLD, ('Segoe UI', 11, 'bold')).pack(anchor='w')
        text = app.label(side, 'Arraste um quadrado sobre o ícone, incluindo a moldura colorida. Arraste por dentro para mover. '
                         'A roda do mouse dá zoom e o botão direito move a imagem. As setas do teclado ajustam 1 ponto; '
                         '+ e − mudam o tamanho.', MUTED, ('Segoe UI', 9))
        text.configure(wraplength=215, justify='left')
        text.pack(anchor='w', pady=(4, 10))
        self.snap = tk.BooleanVar(win, True)
        ttk.Checkbutton(side, text='Encaixar na moldura', variable=self.snap, style='OpsSwitch.TCheckbutton').pack(anchor='w')
        app.label(side, 'Seu recorte', INK, ('Segoe UI', 9)).pack(anchor='w', pady=(12, 2))
        self.preview = tk.Label(side, bg=FIELD, width=110, height=110, highlightthickness=1, highlightbackground=EDGE)
        self.empty = app.strategy_icon(CATALOG[0][0], 110)
        self.preview.configure(image=self.empty)
        self.preview.pack(anchor='w')
        app.label(side, 'Deve ficar como este', MUTED, ('Segoe UI', 9)).pack(anchor='w', pady=(10, 2))
        tk.Label(side, image=app.strategy_icon('Orbital | Ataque orbital de precisão', 110), bg=FIELD,
                 highlightthickness=1, highlightbackground=EDGE).pack(anchor='w')
        bar = tk.Frame(side, bg=PANEL)
        bar.pack(side='bottom', fill='x')
        self.ok = UiButton(bar, 'Usar recorte', self.accept, primary=True, width=215, height=34)
        self.ok.pack(fill='x', pady=(0, 6))
        self.ok.configure(state='disabled')
        UiButton(bar, 'Cancelar', self.close, width=215, height=32).pack(fill='x')

        self.canvas = canvas = tk.Canvas(win, bg='#05070a', highlightthickness=0, cursor='crosshair')
        canvas.pack(side='left', fill='both', expand=True)
        self.box, self.grab, self.photo = None, None, None
        self.zoom, self.ox, self.oy, self.fitted = 1.0, 0.0, 0.0, False
        # Imagem pequena e quadrada ja e o proprio icone.
        if max(w, h) <= 400 and abs(w - h) <= max(2, .04 * max(w, h)):
            self.box = (0, 0, min(w, h))
        canvas.bind('<Configure>', self.resized)
        canvas.bind('<ButtonPress-1>', self.press)
        canvas.bind('<B1-Motion>', self.drag)
        canvas.bind('<ButtonRelease-1>', self.release)
        canvas.bind('<ButtonPress-3>', lambda e: setattr(self, 'grab', ('pan', e.x, e.y, self.ox, self.oy)))
        canvas.bind('<B3-Motion>', self.drag)
        win.bind('<MouseWheel>', self.wheel)
        for key, dx, dy in (('Left', -1, 0), ('Right', 1, 0), ('Up', 0, -1), ('Down', 0, 1)):
            win.bind('<%s>' % key, lambda e, dx=dx, dy=dy: self.nudge(dx, dy, 0))
        for key, d in (('plus', 1), ('equal', 1), ('KP_Add', 1), ('minus', -1), ('KP_Subtract', -1)):
            win.bind('<%s>' % key, lambda e, d=d: self.nudge(0, 0, d))
        win.bind('<Return>', lambda e: self.accept())
        win.bind('<Escape>', lambda e: self.close())
        win.protocol('WM_DELETE_WINDOW', self.close)
        win.lift()
        win.focus_force()
        try:
            win.grab_set()
        except tk.TclError:
            pass

    def resized(self, _event=None):
        if not self.fitted:
            cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
            w, h = self.image.size
            self.zoom = min(8, cw / w, ch / h)
            self.ox, self.oy = (w - cw / self.zoom) / 2, (h - ch / self.zoom) / 2
            self.fitted = cw > 50
        self.draw()

    def point(self, event):
        return self.ox + event.x / self.zoom, self.oy + event.y / self.zoom

    def press(self, event):
        x, y = self.point(event)
        if self.box and self.box[0] < x < self.box[0] + self.box[2] and self.box[1] < y < self.box[1] + self.box[2]:
            self.grab = ('move', x - self.box[0], y - self.box[1])
        else:
            self.grab = ('new', x, y)

    def drag(self, event):
        if not self.grab:
            return
        kind, a, b = self.grab[:3]
        if kind == 'pan':
            self.ox = self.grab[3] - (event.x - a) / self.zoom
            self.oy = self.grab[4] - (event.y - b) / self.zoom
        else:
            x, y = self.point(event)
            if kind == 'move':
                self.box = (x - a, y - b, self.box[2])
            else:
                size = max(abs(x - a), abs(y - b))
                self.box = (a if x >= a else a - size, b if y >= b else b - size, size)
            self.limit()
        self.draw()

    def release(self, _event):
        kind, self.grab = self.grab[0] if self.grab else None, None
        if kind == 'new' and self.box and self.box[2] < 8:
            self.box = None
        if kind in ('new', 'move') and self.box and self.snap.get():
            self.box = ui_snap(self.image, self.box)
            self.limit()
        self.draw()

    def wheel(self, event):
        x = event.x_root - self.canvas.winfo_rootx()
        y = event.y_root - self.canvas.winfo_rooty()
        px, py = self.ox + x / self.zoom, self.oy + y / self.zoom
        self.zoom = max(.1, min(16, self.zoom * (1.25 if event.delta > 0 else .8)))
        self.ox, self.oy = px - x / self.zoom, py - y / self.zoom
        self.draw()

    def nudge(self, dx, dy, d):
        if self.box:
            self.box = (self.box[0] + dx, self.box[1] + dy, self.box[2] + d)
            self.limit()
            self.draw()

    def limit(self):
        w, h = self.image.size
        size = max(1, min(self.box[2], w, h))
        self.box = (max(0, min(self.box[0], w - size)), max(0, min(self.box[1], h - size)), size)

    def crop(self):
        from PIL import Image
        x, y, size = self.box
        out = max(50, min(128, round(size)))
        return self.image.resize((out, out), Image.Resampling.LANCZOS, box=(x, y, x + size, y + size))

    def draw(self):
        from PIL import Image, ImageTk
        canvas, cw, ch = self.canvas, self.canvas.winfo_width(), self.canvas.winfo_height()
        if cw < 20 or ch < 20:
            return
        view = self.image.transform((cw, ch), Image.Transform.AFFINE,
                                    (1 / self.zoom, 0, self.ox, 0, 1 / self.zoom, self.oy),
                                    Image.Resampling.NEAREST if self.zoom > 2 else Image.Resampling.BILINEAR)
        self.photo = ImageTk.PhotoImage(view, master=self.win)
        canvas.delete('all')
        canvas.create_image(0, 0, image=self.photo, anchor='nw')
        ready = bool(self.box and self.box[2] >= 8)
        if self.box:
            x, y = (self.box[0] - self.ox) * self.zoom, (self.box[1] - self.oy) * self.zoom
            s = self.box[2] * self.zoom
            canvas.create_rectangle(x - 2, y - 2, x + s + 1, y + s + 1, outline='#000000')
            canvas.create_rectangle(x - 1, y - 1, x + s, y + s, outline=GOLD)
        if ready:
            self.small = ImageTk.PhotoImage(self.crop().resize((110, 110), Image.Resampling.LANCZOS), master=self.win)
            self.preview.configure(image=self.small)
        else:
            self.preview.configure(image=self.empty)
        if self.ok.enabled != ready:
            self.ok.configure(state='normal' if ready else 'disabled')

    def accept(self):
        if self.box and self.box[2] >= 8:
            self.result = self.crop()
            self.close()

    def close(self):
        self.win.grab_release()
        self.win.destroy()


# ---------------------------------------------------------------- aba Estrategias

def ui_build_strategies(self, page):
    top = tk.Frame(page, bg=PANEL, padx=12, pady=7, highlightthickness=1, highlightbackground=EDGE)
    top.pack(fill='x', pady=(0, 6))
    tk.Frame(top, bg=GOLD, width=3).pack(side='left', fill='y', padx=(0, 9))
    titles = tk.Frame(top, bg=PANEL)
    titles.pack(side='left')
    head = tk.Frame(titles, bg=PANEL)
    head.pack(anchor='w')
    self.label(head, 'Minhas estratégias', INK, ('Segoe UI', 12, 'bold')).pack(side='left')
    self.ui_info(head, 'Cadastre aqui estratégias que o jogo lançar. Elas entram no catálogo na hora e valem na lista, na voz, '
                       'no overlay e na captura, sem trocar de programa. Continuam aqui quando você atualizar a versão.').pack(
        side='left', padx=6)
    self.ui_user_count = self.label(titles, '', MUTED, ('Segoe UI', 9))
    self.ui_user_count.pack(anchor='w')
    new = UiButton(top, 'Nova estratégia', self.user_new, primary=True, width=140, height=32)
    new.pack(side='right', padx=(6, 0))
    delete = UiButton(top, 'Excluir', self.user_delete, width=90, height=32)
    delete.pack(side='right', padx=(6, 0))
    UiButton(top, 'Abrir pasta', self.user_folder, width=105, height=32).pack(side='right')
    self.fields.extend([(new, 'normal'), (delete, 'normal')])

    editor = tk.Frame(page, bg=PANEL, padx=12, pady=8, highlightthickness=1, highlightbackground=EDGE)
    editor.pack(side='bottom', fill='x', pady=(6, 0))
    self.ui_user_title = self.label(editor, '', GOLD, ('Segoe UI', 10, 'bold'))
    self.ui_user_title.pack(anchor='w')
    body = tk.Frame(editor, bg=PANEL)
    body.pack(fill='x', pady=(4, 0))
    self.ui_user_icon = tk.Label(body, bg=FIELD, highlightthickness=1, highlightbackground=EDGE)
    self.ui_user_icon.pack(side='left', anchor='n', padx=(0, 8))
    buttons = tk.Frame(body, bg=PANEL)
    buttons.pack(side='left', anchor='n', padx=(0, 14))
    for text, command, tip in (
            ('Recortar da tela (3 s)', self.user_from_screen, 'O programa se esconde, espera 3 segundos e fotografa a tela. Deixe o '
             'ícone da estratégia visível no jogo; depois é só marcar o ícone.'),
            ('Abrir imagem…', self.user_from_file, 'Um print ou uma imagem do ícone já salva no computador.'),
            ('Colar imagem', self.user_from_clipboard, 'Use o que você copiou, por exemplo com Win+Shift+S.')):
        w = UiButton(buttons, text, command, width=172, height=28)
        w.pack(pady=(0, 3))
        UiTip(w, tip)
        self.fields.append((w, 'normal'))

    form = tk.Frame(body, bg=PANEL)
    form.pack(side='left', fill='both', expand=True, anchor='n')
    self.ui_user_vars = {k: tk.StringVar(self.root) for k in ('group', 'title', 'code', 'phrase')}
    self.ui_user_index = self.ui_user_draft = self.ui_user_image = None
    v = self.ui_user_vars
    group = ttk.Combobox(form, textvariable=v['group'], values=UI_GROUPS, state='readonly', width=11)
    title = self.entry(form, v['title'], INK)
    code = self.entry(form, v['code'], GOLD, True)
    phrase = self.entry(form, v['phrase'], INK)
    for text, w, row, column, span, tip in (
            ('Categoria', group, 0, 0, 1, 'A captura de equipamento procura as categorias de Orbital a Defesa.\n'
             'Cadastre como Águia se ela usa o rearmamento: a linha automática depende disso.'),
            ('Nome', title, 0, 1, 1, 'Como no jogo. Exemplo: BOM-30 Stone Burner.'),
            ('Sequência (use as setas do teclado)', code, 2, 0, 2, 'Clique e digite com as setas do teclado. Backspace apaga, '
             'Delete limpa. Confira no jogo: segure Ctrl numa missão para ver as setas.'),
            ('Comando de voz', phrase, 4, 0, 2, 'Prefira palavras comuns do português. Nomes em inglês ou siglas podem não ser '
             'reconhecidos.')):
        self.label(form, text, MUTED, ('Segoe UI', 9)).grid(row=row, column=column, columnspan=span, sticky='w', padx=3)
        w.grid(row=row + 1, column=column, columnspan=span, sticky='nsew', padx=3, pady=(0, 3), ipady=3)
        UiTip(w, tip)
    form.columnconfigure(1, weight=1)
    code.bind('<KeyPress>', self.user_arrows)
    for w in (title, phrase):
        w.bind('<Return>', lambda e: self.user_save())
    self.ui_user_first = title
    self.fields.extend([(group, 'readonly'), (title, 'normal'), (code, 'readonly'), (phrase, 'normal')])

    row = self.ui_line(editor, (4, 0))
    save = UiButton(row, 'Salvar estratégia', self.user_save, primary=True, width=150, height=30)
    save.pack(side='right')
    undo = UiButton(row, 'Descartar', lambda: self.user_show(self.ui_user_index), width=100, height=30)
    undo.pack(side='right', padx=6)
    self.fields.extend([(save, 'normal'), (undo, 'normal')])
    self.ui_user_note = tk.Label(row, bg=PANEL, fg=MUTED, font=('Segoe UI', 9), anchor='w', justify='left', height=2)
    self.ui_user_note.pack(side='left', fill='x', expand=True)
    ui_wrap(self.ui_user_note, margin=6)

    box = tk.Frame(page, bg=FIELD, highlightthickness=1, highlightbackground=EDGE)
    box.pack(fill='both', expand=True)
    self.ui_user_list = tree = ttk.Treeview(box, columns=('code', 'phrase', 'image'), show='tree headings', selectmode='browse',
                                            style='OpsUser.Treeview', height=2)
    for key, text, width, stretch in (('#0', 'ESTRATÉGIA', 360, True), ('code', 'SEQUÊNCIA', 180, False),
                                      ('phrase', 'VOZ', 130, False), ('image', 'NA CAPTURA', 130, False)):
        tree.heading(key, text=text, anchor='w')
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
    tree.bind('<<TreeviewSelect>>', self.user_select)
    self.user_list()
    self.user_show(0 if UI_USER else None)


def user_list(self):
    tree = self.ui_user_list
    tree.delete(*tree.get_children())
    for i, item in enumerate(UI_USER):
        has = (UI_USER_DIR / ui_icon_name(item['name'])).is_file()
        seen = 'Reconhece' if has and item['name'].split(' | ')[0] in UI_GEAR else 'Não se aplica' if has else 'Sem imagem'
        tree.insert('', 'end', iid=str(i), text='  ' + item['name'], image=self.strategy_icon(item['name'], 28),
                    values=(self.show_code(item['code']), item['phrase'] or '—', seen))
    self.ui_user_count.configure(text='%d %s  •  %d no catálogo' % (
        len(UI_USER), 'cadastrada' if len(UI_USER) == 1 else 'cadastradas', len(CATALOG) - 1))
    self.ui_total_var.set(str(len(CATALOG) - 1))
    if self.ui_user_index is not None and tree.exists(str(self.ui_user_index)):
        tree.selection_set(str(self.ui_user_index))


def user_show(self, i):
    """Mostra uma estrategia no editor; i = -1 abre uma nova. So muda de verdade em user_save."""
    self.ui_user_index = i
    item = UI_USER[i] if i is not None and i >= 0 else dict(name='', code='', phrase='')
    group, _, title = item['name'].partition(' | ')
    self.ui_user_draft = dict(group=group or 'Suporte', title=title, code=item['code'], phrase=item['phrase'])
    self.ui_user_image = None
    for key in ('group', 'title', 'phrase'):
        self.ui_user_vars[key].set(self.ui_user_draft[key])
    self.ui_user_code = item['code']
    self.ui_user_vars['code'].set(self.show_code(item['code']))
    self.user_picture()
    tree = self.ui_user_list
    self.ui_user_title.configure(text='NENHUMA ESTRATÉGIA SELECIONADA' if i is None else 'NOVA ESTRATÉGIA' if i < 0 else 'EDITAR ESTRATÉGIA')
    self.user_note('Clique em Nova estratégia para cadastrar.' if i is None else
                   'Traga a imagem do ícone e preencha os campos.' if i < 0 else '')
    if i is None or i < 0:
        tree.selection_set(())
    elif tree.selection() != (str(i),):
        tree.selection_set(str(i))


def user_note(self, text, color=MUTED):
    self.ui_user_note.configure(text=text, fg=color)


def user_picture(self):
    from PIL import Image, ImageTk
    if self.ui_user_image is not None:
        image = ImageTk.PhotoImage(self.ui_user_image.resize((88, 88), Image.Resampling.LANCZOS), master=self.root)
    else:
        i = self.ui_user_index
        image = self.strategy_icon(UI_USER[i]['name'] if i is not None and i >= 0 else CATALOG[0][0], 88)
    self.ui_user_picture = image
    self.ui_user_icon.configure(image=image)


def user_values(self):
    v = self.ui_user_vars
    return dict(group=v['group'].get(), title=' '.join(v['title'].get().split()), code=self.ui_user_code,
                phrase=' '.join(v['phrase'].get().split()))


def user_changed(self):
    return self.ui_user_index is not None and (self.ui_user_image is not None or self.user_values() != self.ui_user_draft)


def user_leave(self):
    if not self.user_changed():
        return True
    answer = messagebox.askyesnocancel('Minhas estratégias', 'Esta estratégia tem alterações não salvas.\n\nSim: salvar.\n'
                                       'Não: descartar.', parent=self.root)
    return self.user_save() if answer else answer is False


def user_select(self, _event=None):
    chosen = self.ui_user_list.selection()
    if not chosen or int(chosen[0]) == self.ui_user_index:
        return
    target = int(chosen[0])
    if self.user_leave():
        self.user_show(target)
    else:
        current = str(self.ui_user_index)
        self.ui_user_list.selection_set(current if self.ui_user_list.exists(current) else ())


def user_new(self):
    if self.active or not self.user_leave():
        return
    self.user_show(-1)
    self.ui_user_first.focus_set()


def user_arrows(self, event):
    if event.keysym in ('Tab', 'Escape'):
        return None
    if self.active or self.ui_user_index is None:
        return 'break'
    code = self.ui_user_code
    if event.keysym == 'BackSpace':
        code = code[:-1]
    elif event.keysym == 'Delete':
        code = ''
    elif event.keysym in ('Up', 'Down', 'Left', 'Right') and len(code) < 32:
        code += event.keysym[0]
    self.ui_user_code = code
    self.ui_user_vars['code'].set(self.show_code(code))
    return 'break'


# --- imagem ---

def user_ready(self):
    """Pode receber uma imagem agora? Sem estrategia aberta, comeca uma nova."""
    if self.active or self.capture_busy or self.root.grab_current() is not None:
        return False
    if self.ui_user_index is None:
        self.user_show(-1)
    return True


def user_crop(self, image):
    window = UiCrop(self, image)
    self.root.wait_window(window.win)
    if window.result is None:
        return
    if icon_signature(window.result) is None:
        return self.user_note('Esse recorte quase não tem contraste. Marque o ícone de novo.', UI_ERR)
    self.ui_user_image = window.result
    self.user_picture()
    self.user_check()


def user_check(self):
    """Avisa o que pode atrapalhar a captura: icone parecido com outro ou cor de outra categoria."""
    image, notes = self.ui_user_image, []
    i = self.ui_user_index
    own = UI_USER[i]['name'] if i is not None and i >= 0 else None
    refs = {n: s for n, s in read_icon_samples().items() if n != own and n.split(' | ')[0] in UI_GEAR}
    _, score, _, _ = match_loadout_icon(image, refs, include_candidate=True)
    if refs and score >= .86:
        best = max(refs, key=lambda n: max(icon_similarity(s, v) for s in refs[n] for v in icon_variants(image)))
        notes.append('Muito parecido com "%s" (%d%%): a captura pode pedir confirmação.' % (best, round(score * 100)))
    color, group = icon_color(image), self.ui_user_vars['group'].get()
    if color and UI_GROUP_COLORS[group] != color:
        fits = [g for g in UI_GROUPS if UI_GROUP_COLORS[g] == color]
        notes.append('A cor do ícone é de %s. Confira a categoria.' % ', '.join(fits))
    self.user_note(' '.join(notes) or 'Imagem pronta. Confira os campos e salve.', UI_WARN if notes else UI_OK)
    return notes


def user_from_file(self):
    if not self.user_ready():
        return
    from PIL import Image
    from tkinter import filedialog
    path = filedialog.askopenfilename(parent=self.root, title='Imagem da estratégia', filetypes=[
        ('Imagens', '*.png *.jpg *.jpeg *.webp *.bmp *.gif'), ('Todos os arquivos', '*.*')])
    if not path:
        return
    try:
        with Image.open(path) as im:
            image = im.convert('RGBA')
    except (OSError, ValueError, Image.DecompressionBombError):
        return self.user_note('Não consegui abrir esse arquivo como imagem.', UI_ERR)
    flat = Image.new('RGB', image.size, '#0b0f12')
    flat.paste(image, mask=image.getchannel('A'))
    self.user_crop(flat)


def user_from_clipboard(self):
    if not self.user_ready():
        return
    from PIL import Image, ImageGrab
    try:
        image = ImageGrab.grabclipboard()
        if isinstance(image, list):  # arquivo copiado no Explorador
            with Image.open(image[0]) as im:
                image = im.convert('RGB')
    except (OSError, ValueError, IndexError, NotImplementedError):
        image = None
    if image is None:
        return self.user_note('Não há imagem copiada. Use Win+Shift+S para recortar a tela e tente de novo.', UI_ERR)
    self.user_crop(image.convert('RGB'))


def user_from_screen(self):
    """Esconde o programa, espera 3 s e fotografa o jogo (ou a tela toda, se o jogo nao estiver na frente)."""
    if not self.user_ready():
        return
    self.capture_busy = True  # bloqueia outra captura e esconde o overlay, como na captura normal
    self.stop_meter()
    if self.overlay is not None:
        self.overlay.hide(flush=True)
    previous = self.root.state()
    self.root.wm_withdraw()

    def shoot():
        image, error = None, ''
        try:
            try:
                image = grab_game_monitor()
            except (RuntimeError, OSError):
                from PIL import ImageGrab
                image = ImageGrab.grab(all_screens=True).convert('RGB')
        except Exception as e:
            log_activation('Recorte de estratégia: ' + traceback.format_exc())
            error = str(e)
        finally:
            self.capture_busy = False
            self.ui_show_root(previous)
            self.root.lift()
        if image is None:
            return self.user_note('Não consegui fotografar a tela: ' + error[:120], UI_ERR)
        self.user_crop(image)

    self.root.after(3000, shoot)


def user_folder(self):
    try:
        UI_USER_DIR.mkdir(parents=True, exist_ok=True)
        os.startfile(str(UI_USER_DIR))
    except (OSError, AttributeError) as e:
        self.user_note('Pasta: %s (%s)' % (UI_USER_DIR, e), UI_ERR)


# --- gravar e excluir ---

def user_save(self):
    i = self.ui_user_index
    if self.active or i is None:
        return False
    data = self.user_values()
    name, old = data['group'] + ' | ' + data['title'], UI_USER[i]['name'] if i >= 0 else None
    problem = ui_user_problem(name, data['code'], old)
    if problem:
        self.user_note(problem, UI_ERR)
        return False
    same = [n for n, c, _ in CATALOG if c == data['code'] and n != old]
    if same and not messagebox.askyesno('Sequência repetida', 'Esta sequência já é de "%s".\n\nSalvar mesmo assim?' % same[0],
                                        icon='warning', default='no', parent=self.root):
        return False
    item = dict(name=name, code=data['code'], phrase=data['phrase'])
    target = UI_USER_DIR / ui_icon_name(name)
    before = UI_USER_DIR / ui_icon_name(old) if old else None
    backup = list(UI_USER)
    try:
        UI_USER_DIR.mkdir(parents=True, exist_ok=True)
        if self.ui_user_image is not None:
            self.ui_user_image.save(target, format='PNG')
        elif before is not None and before != target and before.is_file():
            target.write_bytes(before.read_bytes())
        if i >= 0:
            UI_USER[i] = item
        else:
            UI_USER.append(item)
        ui_user_store()
    except OSError as e:
        UI_USER[:] = backup
        self.user_note('Não foi possível salvar: ' + str(e), UI_ERR)
        return False
    if before is not None and before != target:
        before.unlink(missing_ok=True)
    if old is None:
        ui_user_register(item)
    else:
        self.user_replace(old, item)
    self.user_refresh(old, name)
    self.ui_user_index = UI_USER.index(item)
    self.user_list()
    self.user_show(self.ui_user_index)
    note = '' if target.is_file() else ' Sem imagem, a captura não a reconhece.'
    self.user_note('Salva. Já está no catálogo, na categoria %s.%s' % (data['group'], note), UI_OK if not note else UI_WARN)
    self.status.config(text='Estratégia "%s" salva no catálogo.' % name)
    return True


def user_replace(self, old, item):
    """Troca a estrategia no catalogo e onde ela estiver em uso: lista atual, perfis e overlay."""
    position = [n for n, _, _ in CATALOG].index(old)
    CATALOG[position] = (item['name'], item['code'], item['phrase'])
    del CATALOG_MAP[old]
    CATALOG_MAP[item['name']] = (item['code'], item['phrase'])
    OLD_PHRASES[item['name']] = OLD_PHRASES.pop(old, item['phrase'])
    words = self.cfg['voice_by_strategy']
    if old in words:
        words[item['name']] = words.pop(old)
    for profile in self.cfg['profiles'].values():
        for slot in profile['slots']:
            if isinstance(slot, dict) and slot.get('strategy') == old:
                slot.update(strategy=item['name'], code=item['code'])
        profile['overlay_loadout'] = [item['name'] if n == old else n for n in profile.get('overlay_loadout') or []]
    self.cfg['overlay_loadout'] = [item['name'] if n == old else n for n in self.cfg.get('overlay_loadout') or []]
    for i, slot in enumerate(self.slots[:10]):
        if slot['strategy'] == old:
            slot.update(strategy=item['name'], code=item['code'])
            self.rows[i][1].set(item['name'])
            self.rows[i][2].set(self.show_code(item['code']))


def user_refresh(self, *names):
    """Atualiza seletores, icones em cache e overlay depois de uma mudanca no catalogo."""
    for name in names:
        UI_READ['refs'].pop(name, None)  # a leitura da tela usa a imagem nova
    for key in [k for k in self.strategy_images if k[0] in names]:
        del self.strategy_images[key]
    options = ui_catalog_names()
    for picker in self.ui_pickers:
        picker.options = list(options)
        picker.sync()
    if self.overlay is not None:
        self.overlay.content = None
    self.save()


def user_delete(self):
    i = self.ui_user_index
    if self.active or i is None or i < 0:
        return
    name = UI_USER[i]['name']
    used = any(s['strategy'] == name for s in self.slots[:10]) or any(
        isinstance(s, dict) and s.get('strategy') == name for p in self.cfg['profiles'].values() for s in p['slots'])
    text = 'Excluir "%s" do catálogo?' % name
    if used:
        text += '\n\nEla está em uso na lista ou em um perfil. Essas linhas viram "Personalizada" e mantêm as setas, o atalho e a voz.'
    if not messagebox.askyesno('Excluir estratégia', text, icon='warning', default='no', parent=self.root):
        return
    item = UI_USER.pop(i)
    try:
        ui_user_store()
    except OSError as e:
        UI_USER.insert(i, item)
        return self.user_note('Não foi possível excluir: ' + str(e), UI_ERR)
    try:
        (UI_USER_DIR / ui_icon_name(name)).unlink(missing_ok=True)
    except OSError:
        pass
    CATALOG.pop([n for n, _, _ in CATALOG].index(name))
    del CATALOG_MAP[name]
    OLD_PHRASES.pop(name, None)
    self.cfg['voice_by_strategy'].pop(name, None)
    blank = CATALOG[0][0]
    for profile in self.cfg['profiles'].values():
        for slot in profile['slots']:
            if isinstance(slot, dict) and slot.get('strategy') == name:
                slot['strategy'] = blank
    for j, slot in enumerate(self.slots[:10]):
        if slot['strategy'] == name:
            slot['strategy'] = blank
            self.rows[j][1].set(blank)
    self.user_refresh(name)
    self.ui_user_index = None
    self.user_list()
    self.user_show(0 if UI_USER else None)
    self.status.config(text='Estratégia "%s" excluída do catálogo.' % name)


HOME = UiHome(HOME)
ui_user_load()
