

# ---------------------------------------------------------------- aba Nave: modulos da Super Destroyer
# Lista de helldivers.wiki.gg/wiki/Ship_Modules (6 secoes x 5 niveis, sem mudancas desde julho de 2024).
# Nomes em portugues como aparecem no jogo (conferidos pelo usuario em dezembro de 2026); o nome em ingles fica na dica.
# O jogo nao informa o que o jogador ja comprou: o nivel de cada secao e marcado a mao e salvo na configuracao.
# 'cats' liga o modulo as categorias de estrategia que ele melhora, para destacar o que serve ao perfil atual.

UI_SHIP_COSTS = ('Comum', 'Rara', 'Super', 'Requisição')
UI_SHIP = (
    ('admin', 'Centro Administrativo Patriótico', (
        ('Licença de Acesso a Doações', 'Donation Access License', (60, 0, 0, 0),
         'Armas de suporte chegam com o máximo de pentes.', ('Suporte',)),
        ('Sistematização Salvatempo', 'Streamlined Request Process', (80, 40, 0, 0),
         'Recarga das armas de suporte −10%.', ('Suporte',)),
        ('Carrinhos de Mão', 'Hand Carts', (80, 60, 5, 0),
         'Recarga das mochilas −10%.', ('Mochila',)),
        ('Metodologia de Acondicionamento Superior', 'Superior Packing Methodology', (150, 150, 15, 20000),
         'A caixa de reabastecimento enche os pentes da arma de suporte.', ('Suporte',)),
        ('Sistema de Gestão de Pagamentos', 'Payroll Management System', (200, 200, 20, 30000),
         'Recarregar a arma de suporte fica 10% mais rápido.', ('Suporte',)),
    )),
    ('orbital', 'Canhões Orbitais', (
        ('Estilhaços Explosivos', 'Exploding Shrapnel', (100, 0, 0, 0),
         'Explosões orbitais perdem menos dano com a distância.', ('Orbital',)),
        ('Mais Armas', 'More Guns', (80, 60, 0, 0),
         'Bombardeios orbitais disparam uma salva a mais.', ('Orbital',)),
        ('Carregamento pela Culatra a Zero G', 'Zero-G Breech Loading', (80, 80, 10, 0),
         'Recarga dos orbitais −10%.', ('Orbital',)),
        ('Monitoramento Atmosférico', 'Atmospheric Monitoring', (200, 150, 15, 25000),
         'Dispersão do bombardeio de alto explosivo −15%.', ('Orbital',)),
        ('Explosivos de Alta Densidade', 'High-Density Explosives', (250, 200, 20, 35000),
         'Raio das explosões orbitais +10%.', ('Orbital',)),
    )),
    ('hangar', 'Hangar', (
        ('Cabine com Ventilação Líquida', 'Liquid-Ventilated Cockpit', (80, 0, 0, 0),
         'Recarga das Águias −50%.', ('Águia',)),
        ('Adicional de Periculosidade para Mecânico', 'Pit Crew Hazard Pay', (80, 40, 0, 0),
         'Tempo do Rearmar Águia −20%.', ('Águia',)),
        ('Compartimento de Armas Expandido', 'Expanded Weapons Bay', (80, 80, 10, 0),
         '+1 uso de cada Águia por rearme.', ('Águia',)),
        ('Compartimento de Armas XGG', 'XXL Weapons Bay', (150, 150, 15, 25000),
         'Águias de várias bombas soltam uma bomba a mais.', ('Águia',)),
        ('Treinamento Avançado da Tripulação', 'Advanced Crew Training', (200, 250, 25, 30000),
         'Rearmar Águia 10% mais rápido se ainda sobrar uso.', ('Águia',)),
    )),
    ('ponte', 'Ponte', (
        ('Atualização do Software de Direcionamento', 'Targeting Software Upgrade', (60, 0, 0, 0),
         'Orbitais chegam 1 segundo mais rápido.', ('Orbital',)),
        ('Radar Nuclear', 'Nuclear Radar', (80, 40, 0, 0),
         'Alcance dos inimigos no minimapa +50%.', ()),
        ('Direção Assistida', 'Power Steering', (80, 80, 10, 0),
         'Hellpod mais fácil de guiar na descida.', ()),
        ('Combustão Intensificada', 'Enhanced Combustion', (200, 150, 15, 25000),
         'Dano de fogo das estratégias +25%.', ()),
        ('Estímulo de Moral', 'Morale Augmentation', (250, 200, 20, 35000),
         'Recarga de todas as estratégias −5%.', ('*',)),
    )),
    ('engenharia', 'Polo de Engenharia', (
        ('Suplementação Sintética', 'Synthetic Supplementation', (60, 10, 0, 0),
         'Recarga de sentinelas, posicionamentos e reabastecimento −10%.', ('Sentinela', 'Defesa')),
        ('Construção Avançada', 'Advanced Construction', (80, 60, 5, 0),
         'Vida das sentinelas +50%.', ('Sentinela',)),
        ('Sistema de Lançamento Rápido', 'Rapid Launch System', (80, 80, 10, 0),
         'Posicionamentos descem na hora.', ('Defesa',)),
        ('Expansão de Circuitos', 'Circuit Expansion', (200, 150, 20, 20000),
         'Raios elétricos pulam para um inimigo a mais.', ()),
        ('Processos de Lançamentos Otimizados', 'Streamlined Launch Process', (250, 200, 25, 30000),
         'Armas de suporte descem na hora.', ('Suporte',)),
    )),
    ('robotica', 'Oficina de Robótica', (
        ('Rastreamento Dinâmico', 'Dynamic Tracking', (60, 20, 0, 0),
         'Sentinelas descem na hora.', ('Sentinela',)),
        ('Gel de Absorção de Choque', 'Shock Absorption Gel', (80, 40, 5, 0),
         'Munição das sentinelas +50%.', ('Sentinela',)),
        ('Lubrificante de Alta Qualidade', 'High-Quality Lubricant', (80, 80, 10, 0),
         'Sentinelas giram mais rápido para novos alvos.', ('Sentinela',)),
        ('Amortecimento de Explosões', 'Blast Absorption', (150, 150, 20, 25000),
         'Sentinelas sofrem 50% menos dano de explosão.', ('Sentinela',)),
        ('Compatibilidade Multiplataforma', 'Cross-Platform Compatibility', (250, 200, 30, 35000),
         'Sentinelas de morteiro priorizam alvos marcados.', ('Sentinela',)),
    )),
)
UI_SHIP_TOTAL = sum(len(mods) for _, _, mods in UI_SHIP)


def ui_money(n):
    return '{:,}'.format(int(n)).replace(',', '.')


def ui_cost_icons(root):
    """Icones das moedas: quatro cheios e quatro apagados.

    Usa as imagens de _internal/icones (enviadas pelo dono do projeto); a que faltar cai no desenho proprio abaixo.
    """
    from PIL import Image, ImageDraw, ImageTk
    size = max(15, round(root.winfo_fpixels('1i') / 96 * 15))

    def sample():
        im = Image.new('RGBA', (120, 120), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    out = []
    im, d = sample()  # comum: tubo de ensaio
    d.rounded_rectangle((38, 14, 82, 112), 22, fill='#3f8f4c')
    d.rectangle((38, 14, 82, 50), fill='#24452b')
    d.rounded_rectangle((30, 4, 90, 24), 6, fill='#8fe39a')
    d.ellipse((50, 60, 64, 74), fill='#c9f7cf')
    d.ellipse((60, 82, 72, 94), fill='#c9f7cf')
    out.append(im)
    im, d = sample()  # rara: cristais
    d.polygon([(60, 2), (82, 34), (76, 112), (44, 112), (38, 34)], fill='#ff9b3d')
    d.polygon([(60, 2), (60, 112), (44, 112), (38, 34)], fill='#ffc78a')
    d.polygon([(22, 46), (36, 62), (38, 112), (12, 112), (8, 64)], fill='#d97716')
    d.polygon([(98, 46), (112, 64), (108, 112), (82, 112), (84, 62)], fill='#d97716')
    out.append(im)
    im, d = sample()  # super: gema lapidada
    d.polygon([(30, 14), (90, 14), (116, 46), (60, 112), (4, 46)], fill='#c65bff')
    d.polygon([(30, 14), (60, 46), (4, 46)], fill='#e6b3ff')
    d.polygon([(90, 14), (116, 46), (60, 46)], fill='#a03be0')
    d.polygon([(4, 46), (60, 46), (60, 112)], fill='#d88aff')
    out.append(im)
    im, d = sample()  # requisicao: cedula
    d.rounded_rectangle((2, 24, 118, 96), 10, fill='#f4cb35')
    d.rounded_rectangle((12, 34, 108, 86), 5, fill='#7a6312')
    d.ellipse((42, 42, 78, 78), fill='#f4cb35')
    d.rectangle((18, 54, 32, 66), fill='#f4cb35')
    d.rectangle((88, 54, 102, 66), fill='#f4cb35')
    out.append(im)
    folder = Path(getattr(sys, '_MEIPASS', Path(sys.executable).parent / '_internal')) / 'icones'
    for i, name in enumerate(('comum', 'raro', 'super', 'creditos')):
        try:
            with Image.open(folder / (name + '.png')) as im:
                out[i] = im.convert('RGBA')
        except (OSError, ValueError):
            pass
    small = [im.resize((size, size), Image.Resampling.LANCZOS) for im in out]
    dim = []
    for im in small:
        im = im.copy()
        im.putalpha(im.getchannel('A').point(lambda v: v * 45 // 100))
        dim.append(im)
    return [[ImageTk.PhotoImage(im, master=root) for im in group] for group in (small, dim)]


def ui_cost_cells(self, parent, bg=PANEL):
    """Um rotulo com icone para cada moeda; ui_cost_show mostra so as que tem valor."""
    return [tk.Label(parent, text='', bg=bg, image=icon, compound='left', padx=0, pady=0, bd=0, font=('Segoe UI', 8))
            for icon in self.ui_cost_images[0]]


def ui_cost_show(cells, cost, **options):
    for cell in cells:
        cell.pack_forget()
    for cell, value in zip(cells, cost):
        if value:
            cell.configure(text=' ' + ui_money(value), **options)
            cell.pack(side='left', padx=(0, 9))


def ui_ship_levels(cfg):
    raw = cfg.get('ship_levels')
    raw = raw if isinstance(raw, dict) else {}
    return {key: ui_number(raw.get(key, 0), 0, len(mods), 0) for key, _, mods in UI_SHIP}


def ui_ship_have(cfg):
    raw = cfg.get('ship_have')
    raw = raw if isinstance(raw, list) and len(raw) == 4 else [0, 0, 0, 0]
    return [ui_number(v, 0, 9999999, 0) for v in raw]


def ui_ship_missing(levels):
    """Quanto falta de cada moeda para comprar tudo o que ainda nao foi marcado."""
    total = [0, 0, 0, 0]
    for key, _, mods in UI_SHIP:
        for name, english, cost, effect, cats in mods[levels[key]:]:
            total = [a + b for a, b in zip(total, cost)]
    return total


def ui_profile_groups(self):
    """Categorias das estrategias nas linhas 4 a 10 (o que muda de partida para partida)."""
    return {s['strategy'].split(' | ', 1)[0] for s in self.slots[3:10] if s.get('code') and ' | ' in s.get('strategy', '')}


def ui_build_ship(self, page):
    self.ui_cost_images = ui_cost_icons(self.root)
    top = tk.Frame(page, bg=PANEL, padx=12, pady=7, highlightthickness=1, highlightbackground=EDGE)
    top.pack(fill='x', pady=(0, 6))
    tk.Frame(top, bg=GOLD, width=3).pack(side='left', fill='y', padx=(0, 9))
    titles = tk.Frame(top, bg=PANEL)
    titles.pack(side='left', anchor='n')
    head = tk.Frame(titles, bg=PANEL)
    head.pack(anchor='w')
    self.label(head, 'Módulos da nave', INK, ('Segoe UI', 12, 'bold')).pack(side='left')
    self.ui_info(head, 'Marque os módulos que você já comprou na Super Destroyer. Clique num nível para marcar até ele; '
                       'clique de novo para desmarcar. O jogo não informa isso ao programa, então a marcação é manual.\n'
                       'Estrela: o módulo melhora estratégias que estão nas linhas 4 a 10 do perfil atual.').pack(side='left', padx=6)
    self.ui_ship_count = self.label(titles, '', MUTED, ('Segoe UI', 9))
    self.ui_ship_count.pack(anchor='w')
    self.ui_ship_bar = ttk.Progressbar(titles, length=210, mode='determinate', maximum=UI_SHIP_TOTAL)
    self.ui_ship_bar.pack(anchor='w', pady=(3, 0))

    have = tk.Frame(top, bg=PANEL)
    have.pack(side='right', anchor='n')
    row = tk.Frame(have, bg=PANEL)
    row.pack(anchor='e')
    self.label(row, 'Tenho agora', MUTED, ('Segoe UI', 9, 'bold')).pack(side='left', padx=(0, 4))
    self.ui_info(row, 'Opcional. Preencha o que você tem para ver em verde os próximos módulos que já dá para comprar.').pack(side='left')
    grid = tk.Frame(have, bg=PANEL)
    grid.pack(anchor='e', pady=(2, 0))
    saved = ui_ship_have(self.cfg)
    self.ui_ship_have = []
    for i, name in enumerate(UI_SHIP_COSTS):
        var = tk.IntVar(self.root, saved[i])
        self.ui_ship_have.append(var)
        head = self.label(grid, ' ' + name, MUTED, ('Segoe UI', 8))
        head.configure(image=self.ui_cost_images[0][i], compound='left')
        head.grid(row=0, column=i, sticky='w', padx=3)
        self.ui_spin(grid, var, 0, 9999999, 10 if i < 3 else 1000, self.ui_ship_have_changed,
                     width=7 if i == 3 else 5, lock=False).grid(row=1, column=i, padx=3)
    row = tk.Frame(have, bg=PANEL)
    row.pack(anchor='e', pady=(4, 0))
    self.ui_ship_missing = self.label(row, '', MUTED, ('Segoe UI', 8))
    self.ui_ship_missing.pack(side='left', padx=(0, 8))
    self.ui_ship_missing_cells = ui_cost_cells(self, row)

    scroll = UiScroll(page, BG)
    scroll.pack(fill='both', expand=True)
    self.ui_ship_scroll = scroll
    cards = UiCards(scroll.body, self, split=760)
    cards.pack(fill='both', expand=True)
    self.ui_ship_rows = {}
    self.ui_ship_heads = {}
    for n, (key, title, mods) in enumerate(UI_SHIP):
        box = cards.card(title.upper(), 'left' if n % 2 == 0 else 'right')
        state = self.label(box.winfo_children()[0], '', MUTED, ('Segoe UI', 9))
        state.pack(side='right')
        self.ui_ship_heads[key] = state
        rows = []
        for level, (name, english, cost, effect, cats) in enumerate(mods, 1):
            line = tk.Frame(box, bg=PANEL, cursor='hand2', padx=4, pady=3)
            line.pack(fill='x', pady=1)
            mark = tk.Label(line, text='', bg=PANEL, font=('Segoe UI', 11, 'bold'), width=2, cursor='hand2')
            mark.pack(side='left', anchor='n')
            text = tk.Frame(line, bg=PANEL, cursor='hand2')
            text.pack(side='left', fill='x', expand=True)
            first = tk.Frame(text, bg=PANEL, cursor='hand2')
            first.pack(fill='x')
            title_w = tk.Label(first, text='%d. %s' % (level, name), bg=PANEL, font=('Segoe UI', 9, 'bold'),
                               anchor='w', cursor='hand2')
            title_w.pack(side='left')
            star = tk.Label(first, text='', bg=PANEL, fg=GOLD, font=('Segoe UI', 9, 'bold'), cursor='hand2')
            star.pack(side='left', padx=(4, 0))
            effect_w = tk.Label(text, text=effect, bg=PANEL, fg=MUTED, font=('Segoe UI', 8), anchor='w', justify='left',
                                wraplength=330, cursor='hand2')
            effect_w.pack(fill='x')
            price = tk.Frame(text, bg=PANEL, cursor='hand2')
            price.pack(fill='x', pady=(1, 0))
            cells = ui_cost_cells(self, price)
            cost_w = tk.Label(price, text='', bg=PANEL, font=('Segoe UI', 8), anchor='w', cursor='hand2')
            widgets = (line, mark, text, first, title_w, star, effect_w, cost_w)
            for w in widgets + (price, *cells):
                w.bind('<Button-1>', lambda e, k=key, lv=level: self.ui_ship_click(k, lv))
            tip = lambda k=key, lv=level, en=english: 'No jogo, em inglês: %s\n\n%s' % (en, self.ui_module_effect(k, lv))
            UiTip(line, tip)
            rows.append(dict(widgets=widgets, mark=mark, title=title_w, star=star, cost=cost_w, price=price, cells=cells,
                             data=(cost, cats)))
        self.ui_ship_rows[key] = rows
    self.ui_ship_refresh()


def ui_ship_click(self, key, level):
    UiTip.close()
    levels = ui_ship_levels(self.cfg)
    levels[key] = level - 1 if levels[key] >= level else level  # em ordem, como no jogo
    self.cfg['ship_levels'] = levels
    self.save()
    self.ui_ship_refresh()


def ui_ship_have_changed(self):
    values = []
    for var in self.ui_ship_have:
        try:
            values.append(ui_number(var.get(), 0, 9999999, 0))
        except tk.TclError:
            values.append(0)
    self.cfg['ship_have'] = values
    self.save()
    self.ui_ship_refresh()


def ui_ship_refresh(self):
    if not getattr(self, 'ui_ship_rows', None):
        return
    levels = ui_ship_levels(self.cfg)
    have = ui_ship_have(self.cfg)
    planning = any(have)
    groups = self.ui_profile_groups()
    done = sum(levels.values())
    self.ui_ship_count.configure(text='%d de %d módulos comprados' % (done, UI_SHIP_TOTAL))
    self.ui_ship_bar['value'] = done
    missing = ui_ship_missing(levels)
    self.ui_ship_missing.configure(text='Falta para completar:' if any(missing)
                                   else 'Nave completa: todos os módulos comprados.')
    ui_cost_show(self.ui_ship_missing_cells, missing, fg=INK)
    for key, title, mods in UI_SHIP:
        level = levels[key]
        useful = False
        for n, row in enumerate(self.ui_ship_rows[key], 1):
            cost, cats = row['data']
            owned, following = n <= level, n == level + 1
            fits = '*' in cats or bool(groups & set(cats))
            useful = useful or (fits and not owned)
            affordable = following and planning and all(h >= c for h, c in zip(have, cost))
            bg = '#1c2a1f' if affordable else ('#2a2516' if following else PANEL)
            for w in (*row['widgets'], row['price'], *row['cells']):
                w.configure(bg=bg)
            row['mark'].configure(text='✔' if owned else ('➜' if following else '·'),
                                  fg=UI_OK if owned else (GOLD if following else UI_OFF))
            row['title'].configure(fg=INK if owned or following else '#a7adb5')
            row['star'].configure(text='★ perfil' if fits else '')
            row['cost'].pack_forget()
            ui_cost_show(row['cells'], (0, 0, 0, 0) if owned else cost,
                         fg=UI_OK if affordable else (INK if following else '#7f868f'))
            for i, cell in enumerate(row['cells']):  # so o proximo nivel fica com os icones acesos
                cell.configure(image=self.ui_cost_images[0 if following else 1][i])
            row['cost'].configure(text='Comprado' if owned else ('✓ dá para comprar' if affordable else ''), fg=UI_OK)
            if owned or affordable:
                row['cost'].pack(side='left')
        self.ui_ship_heads[key].configure(text=('%d/5' % level) + ('  ★' if useful else ''),
                                          fg=UI_OK if level == len(mods) else (GOLD if useful else MUTED))
