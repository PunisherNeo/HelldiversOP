

# ---------------------------------------------------------------- atualizacao automatica pelo GitHub
# Versoes publicadas como releases em github.com/PunisherNeo/HelldiversOP. Cada release tem:
#   - um zip com uma pasta do programa (exe + _internal + textos);
#   - um arquivo <zip>.sha256 com o resumo SHA-256 do zip, para conferir o download.
# Para instalar, o programa novo e aberto da pasta temporaria com --instalar-atualizacao: ele espera
# este fechar, troca os arquivos da pasta do programa, desfaz tudo se algo falhar e abre a versao nova.
# Esse modo e chamado pela versao instalada nova, entao a ordem dos argumentos nao pode mudar.

UPDATE_REPO = 'PunisherNeo/HelldiversOP'
UPDATE_API = 'https://api.github.com/repos/%s/releases/latest' % UPDATE_REPO
UPDATE_PAGE = 'https://github.com/%s/releases/latest' % UPDATE_REPO
UPDATE_EVERY = 3 * 60 * 60 * 1000  # 3 horas, em ms
UPDATE_FIRST = 60 * 1000           # primeira verificacao automatica, 1 minuto depois de abrir
UPDATE_ARG = '--instalar-atualizacao'
UPDATE_TEMP = 'HelldiversOP_atualizacao'
UPDATE_MAX_ZIP = 400 * 1024 * 1024


def ui_update_log(text):
    try:
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        with open(CONFIG.parent / 'atualizacao.log', 'a', encoding='utf-8') as f:
            f.write(time.strftime('%Y-%m-%d %H:%M:%S ') + text + '\n')
    except OSError:
        pass


def ui_version_tuple(text):
    """'v1.10' -> (1, 10). Texto sem numero vira (), que perde de qualquer versao."""
    import re
    found = re.match(r'\s*[vV]?\s*(\d+(?:\.\d+)*)', str(text or ''))
    return tuple(int(x) for x in found.group(1).split('.')) if found else ()


def ui_newer(remote, local=None):
    a, b = list(ui_version_tuple(remote)), list(ui_version_tuple(local or UI_VERSION))
    if not a:
        return False
    size = max(len(a), len(b))
    return a + [0] * (size - len(a)) > b + [0] * (size - len(b))


def ui_https(url, timeout=20):
    """Abre um endereco https com os certificados que vem com o programa."""
    import ssl
    import urllib.request
    try:
        import certifi
        context = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        context = ssl.create_default_context()
    request = urllib.request.Request(url, headers={
        'User-Agent': 'HelldiversOP/' + UI_VERSION, 'Accept': 'application/vnd.github+json'})
    return urllib.request.urlopen(request, timeout=timeout, context=context)


def ui_update_fetch():
    """Le a ultima release. Devolve um dicionario, ou levanta erro com texto pronto para mostrar."""
    import urllib.error
    try:
        with ui_https(UPDATE_API) as answer:
            data = json.loads(answer.read(2 * 1024 * 1024).decode('utf-8'))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise RuntimeError('Ainda não há versão publicada.')
        if e.code in (403, 429):
            raise RuntimeError('O GitHub limitou as consultas por agora. Tente de novo mais tarde.')
        raise RuntimeError('O GitHub respondeu com erro %s.' % e.code)
    except (urllib.error.URLError, OSError) as e:
        raise RuntimeError('Sem conexão com o GitHub (%s).' % getattr(e, 'reason', e))
    except ValueError:
        raise RuntimeError('Resposta inesperada do GitHub.')
    if not isinstance(data, dict):
        raise RuntimeError('Resposta inesperada do GitHub.')
    tag = str(data.get('tag_name') or '')
    assets = {str(a.get('name')): a for a in data.get('assets') or [] if isinstance(a, dict)}
    zips = [a for n, a in assets.items() if n.lower().endswith('.zip') and n + '.sha256' in assets]
    info = dict(version='.'.join(map(str, ui_version_tuple(tag))) or tag, tag=tag,
                notes=str(data.get('body') or '').strip(), page=str(data.get('html_url') or UPDATE_PAGE),
                zip=None, sha=None, size=0, name='')
    if zips:
        z = zips[0]
        info.update(zip=str(z.get('browser_download_url')), sha=str(assets[z['name'] + '.sha256'].get('browser_download_url')),
                    size=int(z.get('size') or 0), name=str(z['name']))
    return info


def ui_update_folder():
    return Path(tempfile.gettempdir()) / UPDATE_TEMP


def ui_update_download(info, progress, cancel):
    """Baixa, confere e extrai. Devolve o caminho do exe novo. progress(baixado, total)."""
    import hashlib
    import zipfile
    folder = ui_update_folder() / ('v' + info['version'])
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True, exist_ok=True)
    with ui_https(info['sha']) as answer:
        expected = answer.read(4096).decode('utf-8', 'replace').split()
    expected = expected[0].lower() if expected else ''
    if len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
        raise RuntimeError('O arquivo de conferência da versão nova está inválido.')
    pack = folder / 'pacote.zip'
    digest, done = hashlib.sha256(), 0
    with ui_https(info['zip'], timeout=30) as answer, open(pack, 'wb') as out:
        total = int(answer.headers.get('Content-Length') or info['size'] or 0)
        if total > UPDATE_MAX_ZIP:
            raise RuntimeError('O pacote da versão nova é grande demais.')
        while True:
            if cancel.is_set():
                raise InterruptedError
            block = answer.read(256 * 1024)
            if not block:
                break
            done += len(block)
            if done > UPDATE_MAX_ZIP:
                raise RuntimeError('O pacote da versão nova é grande demais.')
            digest.update(block)
            out.write(block)
            progress(done, total)
    if digest.hexdigest() != expected:
        raise RuntimeError('O download veio diferente do publicado (conferência SHA-256 falhou). Tente de novo.')
    root = (folder / 'programa').resolve()
    with zipfile.ZipFile(pack) as z:
        for member in z.infolist():
            path = (root / member.filename).resolve()
            if path != root and root not in path.parents:
                raise RuntimeError('O pacote da versão nova tem caminhos inválidos.')
        z.extractall(root)
    pack.unlink()
    found = [p for p in root.rglob('*.exe') if (p.parent / '_internal').is_dir()]
    if len(found) != 1:
        raise RuntimeError('O pacote da versão nova não tem o programa no formato esperado.')
    return found[0]


def ui_clean_env():
    """Ambiente sem as variaveis do PyInstaller deste processo, para abrir outro programa empacotado."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(('_MEI', '_PYI'))}
    env['PYINSTALLER_RESET_ENVIRONMENT'] = '1'
    return env


def ui_start_detached(args, cwd):
    flags = 0x00000008 | 0x00000200 if sys.platform == 'win32' else 0  # DETACHED_PROCESS | NEW_PROCESS_GROUP
    return subprocess.Popen([str(a) for a in args], cwd=str(cwd), env=ui_clean_env(), creationflags=flags,
                            close_fds=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)


def ui_writable(folder):
    try:
        test = Path(folder) / ('.teste_gravacao_%d' % os.getpid())
        test.write_bytes(b'')
        test.unlink()
        return True
    except OSError:
        return False


def ui_update_leftovers():
    """Ao abrir: apaga sobras de uma atualizacao anterior (pasta temporaria e copias antigas)."""
    try:
        if not getattr(sys, 'frozen', False):
            return
        here = Path(sys.executable).parent
        for old in list(here.glob('_internal_antigo*')) + list(here.glob('*.exe.antigo')):
            shutil.rmtree(old, ignore_errors=True) if old.is_dir() else old.unlink()
        shutil.rmtree(ui_update_folder(), ignore_errors=True)
    except OSError:
        pass


# ---------------------------------------------------------------- modo instalador (roda o exe novo)

def ui_wait_process(pid, seconds):
    if sys.platform != 'win32':
        end = time.time() + seconds
        while time.time() < end:
            try:
                os.kill(pid, 0)
            except OSError:
                return
            time.sleep(.2)
        return
    k32 = C.WinDLL('kernel32')
    k32.OpenProcess.restype = W.HANDLE
    handle = k32.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
    if handle:
        k32.WaitForSingleObject(W.HANDLE(handle), int(seconds * 1000))
        k32.CloseHandle(W.HANDLE(handle))


def ui_retry(action, seconds=30):
    """Repete enquanto o Windows ainda segura os arquivos do programa que esta fechando."""
    end = time.time() + seconds
    while True:
        try:
            return action()
        except OSError:
            if time.time() > end:
                raise
            time.sleep(.5)


def ui_update_apply(target, pid, window=None):
    """Troca os arquivos da pasta do programa pelos desta versao. Devolve o exe para abrir e o erro, se houve."""
    source = Path(sys.executable).resolve().parent
    target = Path(target).resolve()
    folder = target.parent
    internal, old_internal = folder / '_internal', folder / ('_internal_antigo_%d' % int(time.time()))
    old_exe = target.with_name(target.name + '.antigo')
    ui_update_log('Instalando %s em %s' % (UI_VERSION, folder))
    if not (source / '_internal').is_dir():
        return target, 'A versão nova está incompleta.'
    if not internal.is_dir() or target.suffix.lower() != '.exe' or source == folder:
        return target, 'A pasta do programa não tem o formato esperado; nada foi alterado.'
    ui_wait_process(pid, 60)
    moved = []
    try:
        ui_retry(lambda: os.replace(internal, old_internal))
        moved.append('internal')
        if target.exists():
            ui_retry(lambda: os.replace(target, old_exe))
            moved.append('exe')
        shutil.copytree(source / '_internal', internal)
        shutil.copy2(sys.executable, target)
        for doc in source.glob('*.txt'):
            shutil.copy2(doc, folder / doc.name)
    except Exception as e:
        ui_update_log('Falhou, desfazendo: ' + traceback.format_exc())
        try:
            if 'internal' in moved:
                shutil.rmtree(internal, ignore_errors=True)
                os.replace(old_internal, internal)
            if 'exe' in moved:
                if target.exists():
                    target.unlink()
                os.replace(old_exe, target)
        except OSError:
            ui_update_log('Não foi possível desfazer: ' + traceback.format_exc())
        return target, 'Não foi possível instalar a versão nova (%s). A versão anterior foi mantida.' % e
    shutil.rmtree(old_internal, ignore_errors=True)
    try:
        old_exe.unlink()
    except OSError:
        pass
    ui_update_log('Instalada com sucesso.')
    return target, None


def ui_update_installer():
    """Entrada do modo instalador: helldivers.exe --instalar-atualizacao <exe de destino> <pid>."""
    try:
        target, pid = sys.argv[2], int(sys.argv[3])
    except (IndexError, ValueError):
        os._exit(2)
    root = None
    try:
        root = tk.Tk()
        root.title('Helldivers OP')
        root.configure(bg=PANEL, padx=26, pady=20)
        root.resizable(False, False)
        tk.Label(root, text='Atualizando o Helldivers OP para a versão %s...' % UI_VERSION, bg=PANEL, fg=INK,
                 font=('Segoe UI', 10, 'bold')).pack()
        tk.Label(root, text='O programa abre sozinho em seguida.', bg=PANEL, fg=MUTED, font=('Segoe UI', 9)).pack(pady=(4, 0))
        root.update()
    except Exception:
        root = None
    try:
        exe, error = ui_update_apply(target, pid)
    except Exception as e:
        exe, error = Path(target), 'Erro inesperado na instalação: %s' % e
        ui_update_log(traceback.format_exc())
    if error:
        ui_update_log(error)
        try:
            messagebox.showerror('Helldivers OP', error, parent=root)
        except Exception:
            pass
    try:
        if Path(exe).exists():
            ui_start_detached([exe], Path(exe).parent)
    except OSError:
        ui_update_log('Não abriu o programa: ' + traceback.format_exc())
    os._exit(0 if not error else 1)


# ---------------------------------------------------------------- tela

def ui_update_start(self):
    self.ui_update_info = None
    self.ui_update_busy = False
    self.ui_update_queue = queue.Queue()
    self.ui_update_timer = None
    self.ui_update_refresh()
    ui_update_leftovers()
    self.ui_update_schedule(UPDATE_FIRST)


def ui_update_schedule(self, delay=UPDATE_EVERY):
    if self.ui_update_timer is not None:
        self.root.after_cancel(self.ui_update_timer)
        self.ui_update_timer = None
    if self.update_auto.get():
        self.ui_update_timer = self.root.after(delay, lambda: self.ui_update_check(manual=False))


def ui_update_auto_changed(self):
    self.save()
    self.ui_update_schedule(UPDATE_FIRST if self.update_auto.get() else UPDATE_EVERY)
    self.status.config(text='Verificação automática de atualizações ligada (a cada 3 horas).' if self.update_auto.get()
                       else 'Verificação automática de atualizações desligada. Use Verificar atualizações.')


def ui_update_check(self, manual=True):
    """Consulta o GitHub numa thread; manual mostra o resultado, automatica so avisa se houver novidade."""
    if not manual:
        self.ui_update_timer = None
        self.ui_update_schedule()
    if self.ui_update_busy:
        return
    self.ui_update_busy = True
    self.ui_update_state.set('Verificando...')
    self.ui_update_button.configure(state='disabled')

    def work():
        try:
            self.ui_update_queue.put(('ok', ui_update_fetch()))
        except Exception as e:
            self.ui_update_queue.put(('erro', str(e) if isinstance(e, RuntimeError) else 'Erro: %s' % e))

    threading.Thread(target=work, daemon=True).start()
    self.ui_update_wait(lambda result: self.ui_update_checked(result, manual))


def ui_update_wait(self, done):
    try:
        result = self.ui_update_queue.get_nowait()
    except queue.Empty:
        self.root.after(150, lambda: self.ui_update_wait(done))
        return
    done(result)


def ui_update_checked(self, result, manual):
    self.ui_update_busy = False
    self.ui_update_button.configure(state='normal')
    kind, info = result
    if kind == 'erro':
        self.ui_update_refresh(info)
        if manual:
            messagebox.showwarning('Helldivers OP', 'Não foi possível verificar atualizações.\n\n' + info, parent=self.root)
        return
    self.cfg['update_last'] = int(time.time())
    self.save()
    if ui_newer(info['version']) and info['zip']:
        self.ui_update_info = info
        self.ui_update_refresh()
        self.status.config(text='Versão %s disponível. Clique em Atualização disponível, no rodapé, para instalar.' % info['version'])
        if manual:
            self.ui_update_offer()
    else:
        self.ui_update_info = None
        self.ui_update_refresh()
        if manual:
            messagebox.showinfo('Helldivers OP', 'Você já está na versão mais recente (%s).' % UI_VERSION, parent=self.root)


def ui_update_refresh(self, error=None):
    info = getattr(self, 'ui_update_info', None)
    last = self.cfg.get('update_last')
    self.ui_update_last.set(time.strftime('%d/%m/%Y %H:%M', time.localtime(last)) if isinstance(last, (int, float)) and last > 0 else 'Nunca')
    mark, text = self.ui_status['update']
    if info:
        self.ui_update_state.set('Versão %s disponível' % info['version'])
        self.ui_update_button.set_mode('Instalar versão ' + info['version'], True)
        mark.configure(fg=GOLD)
        text.configure(text='Atualização disponível: ' + info['version'], fg=GOLD)
    else:
        self.ui_update_state.set(error or ('Em dia' if last else '—'))
        self.ui_update_button.set_mode('Verificar atualizações', False)
        mark.configure(fg=UI_OFF)
        text.configure(text='', fg='#c3c9d1')
    cell = mark.master
    if info and not cell.winfo_ismapped():
        cell.pack(side='right', padx=(12, 0), before=self.ui_status['license'][0].master)
    elif not info:
        cell.pack_forget()


def ui_update_button_click(self):
    if self.ui_update_info:
        self.ui_update_offer()
    else:
        self.ui_update_check(manual=True)


def ui_update_offer(self):
    """Janela com as novidades e os botoes Atualizar agora e Depois."""
    info = self.ui_update_info
    if not info or self.ui_update_busy:
        return
    win = tk.Toplevel(self.root)
    win.title('Helldivers OP | Atualização')
    win.configure(bg=PANEL, padx=18, pady=14)
    win.transient(self.root)
    win.resizable(False, False)
    self.label(win, 'VERSÃO %s DISPONÍVEL' % info['version'], GOLD, ('Segoe UI', 11, 'bold')).pack(anchor='w')
    self.label(win, 'Você está na %s. Perfis, estratégias cadastradas e licença são mantidos.' % UI_VERSION,
               MUTED, ('Segoe UI', 9)).pack(anchor='w', pady=(2, 8))
    notes = tk.Text(win, width=62, height=12, bg=BG, fg=INK, relief='flat', wrap='word', font=('Segoe UI', 9),
                    padx=8, pady=6, highlightthickness=1, highlightbackground=EDGE)
    notes.insert('1.0', info['notes'] or 'Sem notas para esta versão.')
    notes.configure(state='disabled')
    notes.pack(fill='both')
    note = self.label(win, 'Ao atualizar, o programa fecha, instala a versão nova e abre de novo sozinho.', MUTED, ('Segoe UI', 9))
    note.pack(anchor='w', pady=(8, 0))
    bar = tk.Frame(win, bg=PANEL)
    bar.pack(fill='x', pady=(10, 0))

    def now():
        win.destroy()
        self.ui_update_install()

    def page():
        import webbrowser
        webbrowser.open(info['page'])

    UiButton(bar, 'Atualizar agora', now, primary=True, width=150, height=32).pack(side='right')
    UiButton(bar, 'Depois', win.destroy, width=100, height=32).pack(side='right', padx=6)
    UiButton(bar, 'Ver no GitHub', page, width=130, height=32).pack(side='left')
    win.bind('<Escape>', lambda e: win.destroy())
    win.grab_set()


def ui_update_install(self):
    info = self.ui_update_info
    exe = Path(sys.executable).resolve()
    if not getattr(sys, 'frozen', False):
        messagebox.showinfo('Helldivers OP', 'A atualização automática só funciona no programa empacotado (.exe).', parent=self.root)
        return
    if not ui_writable(exe.parent):
        if messagebox.askyesno('Helldivers OP', 'O Windows não deixa o programa gravar na própria pasta:\n%s\n\n'
                               'Isso acontece, por exemplo, em Arquivos de Programas. Mova a pasta do programa para '
                               'outro lugar (como Documentos) ou baixe a versão nova à mão.\n\n'
                               'Abrir a página de download?' % exe.parent, parent=self.root):
            import webbrowser
            webbrowser.open(info['page'])
        return
    self.ui_update_busy = True
    self.ui_update_button.configure(state='disabled')
    win = tk.Toplevel(self.root)
    win.title('Helldivers OP | Baixando versão ' + info['version'])
    win.configure(bg=PANEL, padx=18, pady=14)
    win.transient(self.root)
    win.resizable(False, False)
    self.label(win, 'BAIXANDO A VERSÃO %s' % info['version'], GOLD, ('Segoe UI', 11, 'bold')).pack(anchor='w')
    bar = ttk.Progressbar(win, length=380, mode='determinate', maximum=1000)
    bar.pack(pady=(10, 4))
    text = self.label(win, 'Conectando...', MUTED, ('Segoe UI', 9))
    text.pack(anchor='w')
    cancel, shared = threading.Event(), {'done': 0, 'total': 0}
    UiButton(win, 'Cancelar', cancel.set, width=105, height=30).pack(anchor='e', pady=(8, 0))
    win.protocol('WM_DELETE_WINDOW', cancel.set)
    win.grab_set()

    def progress(done, total):
        shared.update(done=done, total=total)

    def work():
        try:
            self.ui_update_queue.put(('ok', ui_update_download(info, progress, cancel)))
        except InterruptedError:
            self.ui_update_queue.put(('cancelado', None))
        except Exception as e:
            ui_update_log('Download: ' + traceback.format_exc())
            self.ui_update_queue.put(('erro', str(e) if isinstance(e, RuntimeError) else 'Erro no download: %s' % e))

    def tick():
        if not win.winfo_exists():
            return
        done, total = shared['done'], shared['total']
        if total:
            bar['value'] = 1000 * done / total
            text.configure(text='%.1f de %.1f MB' % (done / 1048576, total / 1048576))
        elif done:
            text.configure(text='%.1f MB' % (done / 1048576))
        win.after(200, tick)

    def finished(result):
        self.ui_update_busy = False
        self.ui_update_button.configure(state='normal')
        kind, value = result
        if win.winfo_exists():
            win.destroy()
        if kind == 'cancelado':
            self.status.config(text='Atualização cancelada.')
        elif kind == 'erro':
            messagebox.showerror('Helldivers OP', 'A atualização não foi instalada.\n\n' + value, parent=self.root)
        else:
            self.ui_update_launch(value)

    threading.Thread(target=work, daemon=True).start()
    tick()
    self.ui_update_wait(finished)


def ui_update_launch(self, new_exe):
    """Abre o exe novo em modo instalador e fecha este. Se nao abrir, nada muda."""
    target = Path(sys.executable).resolve()
    try:
        ui_start_detached([new_exe, UPDATE_ARG, target, os.getpid()], Path(new_exe).parent)
    except OSError as e:
        messagebox.showerror('Helldivers OP', 'Não foi possível iniciar a instalação: %s' % e, parent=self.root)
        return
    ui_update_log('Instalador iniciado: %s -> %s' % (new_exe, target))
    self.close()


if len(sys.argv) >= 2 and sys.argv[1] == UPDATE_ARG:
    ui_update_installer()
