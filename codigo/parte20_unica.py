

# ---------------------------------------------------------------- um programa aberto por vez
# Quem abre primeiro fica dono de um mutex do Windows. Quem abre depois avisa o primeiro, que traz a propria janela para
# a frente, e fecha. So vale para a abertura normal: os processos de voz, de captura e o instalador da atualizacao usam o
# mesmo exe com argumentos e nao passam por aqui. O dono do mutex e o processo, entao se ele cair o Windows libera.

UI_SINGLE = {'name': 'Local\\SartiHelldiversOP_', 'wait': 15, 'keep': []}


def ui_single_api():
    k32, u32 = C.WinDLL('kernel32', use_last_error=True), C.WinDLL('user32', use_last_error=True)
    for f, res, args in (
            (k32.CreateMutexW, W.HANDLE, [C.c_void_p, W.BOOL, W.LPCWSTR]),
            (k32.CreateEventW, W.HANDLE, [C.c_void_p, W.BOOL, W.BOOL, W.LPCWSTR]),
            (k32.SetEvent, W.BOOL, [W.HANDLE]), (k32.ResetEvent, W.BOOL, [W.HANDLE]),
            (k32.WaitForSingleObject, W.DWORD, [W.HANDLE, W.DWORD]),
            (k32.WaitForMultipleObjects, W.DWORD, [W.DWORD, C.POINTER(W.HANDLE), W.BOOL, W.DWORD]),
            (u32.GetWindow, W.HWND, [W.HWND, W.UINT]), (u32.GetLastActivePopup, W.HWND, [W.HWND]),
            (u32.GetWindowLongW, C.c_long, [W.HWND, C.c_int]), (u32.IsWindowVisible, W.BOOL, [W.HWND]),
            (u32.IsHungAppWindow, W.BOOL, [W.HWND]), (u32.IsIconic, W.BOOL, [W.HWND]),
            (u32.ShowWindowAsync, W.BOOL, [W.HWND, C.c_int]), (u32.SetForegroundWindow, W.BOOL, [W.HWND]),
            (u32.GetWindowThreadProcessId, W.DWORD, [W.HWND, C.POINTER(W.DWORD)]),
            (u32.AllowSetForegroundWindow, W.BOOL, [W.DWORD]),
            (u32.MessageBoxW, C.c_int, [W.HWND, W.LPCWSTR, W.LPCWSTR, W.UINT])):
        f.restype, f.argtypes = res, args
    return k32, u32


def ui_single_window(u32):
    """Janela principal deste processo (com barra de titulo: o overlay e as dicas nao contam), ou None."""
    found = []

    def each(hwnd, _):
        pid = W.DWORD()
        u32.GetWindowThreadProcessId(hwnd, C.byref(pid))
        if pid.value == os.getpid() and u32.IsWindowVisible(hwnd) and \
                u32.GetWindowLongW(hwnd, -16) & 0x00C00000 == 0x00C00000:
            found.append(hwnd)
        return True

    u32.EnumWindows(C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)(each), 0)
    return next((h for h in found if not u32.GetWindow(h, 4)), found[0] if found else None)


def ui_single_show(u32):
    """Traz a janela para a frente. False enquanto nao ha janela (abrindo, capturando ou fechando) ou se travou."""
    hwnd = ui_single_window(u32)
    if not hwnd or u32.IsHungAppWindow(hwnd):
        return False
    if u32.IsIconic(hwnd):
        u32.ShowWindowAsync(hwnd, 9)
    u32.SetForegroundWindow(u32.GetLastActivePopup(hwnd) or hwnd)
    return True


def ui_single_listen(k32, u32, show, done):
    """Linha separada do programa aberto: atende quem tentar abrir de novo."""
    while k32.WaitForSingleObject(show, 0xFFFFFFFF) == 0:
        try:
            if ui_single_show(u32):
                k32.SetEvent(done)
        except Exception:
            log_activation('Programa ja aberto: ' + traceback.format_exc())


def ui_single_start():
    """True: pode abrir. False: ja havia um aberto, que foi mostrado."""
    k32, u32 = ui_single_api()
    name = UI_SINGLE['name']
    mutex = k32.CreateMutexW(None, False, name + 'aberto')
    if mutex and k32.WaitForSingleObject(mutex, 0) in (0, 0x80):
        owner = True
    else:
        owner = False
        show = k32.CreateEventW(None, False, False, name + 'mostrar')
        done = k32.CreateEventW(None, True, False, name + 'mostrado')
        u32.AllowSetForegroundWindow(0xFFFFFFFF)
        if done:
            k32.ResetEvent(done)
        end = time.monotonic() + UI_SINGLE['wait']
        while not owner and time.monotonic() < end:
            if mutex and show and done:
                k32.SetEvent(show)
                got = k32.WaitForMultipleObjects(2, (W.HANDLE * 2)(mutex, done), False, 1000)
                if got == 1:
                    return False
                owner = got in (0, 0x80)  # o outro acabou de fechar: este assume
            else:  # o outro foi aberto como administrador e o Windows nao deixa avisar
                time.sleep(.5)
                mutex = k32.CreateMutexW(None, False, name + 'aberto')
                if mutex:
                    owner = k32.WaitForSingleObject(mutex, 0) in (0, 0x80)
                elif time.monotonic() > end - UI_SINGLE['wait'] + 4:
                    break
        if not owner:
            text = ('O Helldivers OP já está aberto, mas não respondeu.\n\nSe a janela dele não aparecer, feche-o pelo '
                    'Gerenciador de Tarefas.\n\nAbrir outro mesmo assim?')
            return u32.MessageBoxW(None, text, 'Helldivers OP', 0x4 | 0x30 | 0x100 | 0x10000 | 0x40000) == 6
    show = k32.CreateEventW(None, False, False, name + 'mostrar')
    done = k32.CreateEventW(None, True, False, name + 'mostrado')
    UI_SINGLE['keep'] = [mutex, show, done]
    if show and done:
        threading.Thread(target=ui_single_listen, args=(k32, u32, show, done), daemon=True).start()
    return True


if sys.platform == 'win32' and len(sys.argv) == 1:
    try:
        _open = ui_single_start()
    except Exception:  # na duvida, abre: a trava nunca pode impedir o uso do programa
        _open = True
        log_activation('Um programa por vez: ' + traceback.format_exc())
    if not _open:
        os._exit(0)
