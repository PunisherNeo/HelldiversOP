

# ---------------------------------------------------------------- som da confirmacao automatica

UI_SOUND_ALIAS = 'hdop_identificado'


def ui_sound_file():
    """O MP3 vem dentro de _internal/sons; a atualizacao troca _internal inteira, entao ele acompanha."""
    return Path(getattr(sys, '_MEIPASS', Path(sys.executable).parent / '_internal')) / 'sons' / 'identificado.mp3'


def ui_play_sound(self, test=False):
    """Toca o aviso sem travar a tela (MCI do Windows, que ja le MP3). Falhas so vao para o registro."""
    if not test and not self.capture_sound.get():
        return
    path = ui_sound_file()
    if not path.exists():
        if test:
            messagebox.showwarning('Helldivers OP', 'O arquivo do som não foi encontrado:\n%s' % path, parent=self.root)
        return
    try:
        mci = C.WinDLL('winmm').mciSendStringW
        mci('close %s' % UI_SOUND_ALIAS, None, 0, None)
        error = mci('open "%s" type mpegvideo alias %s' % (path, UI_SOUND_ALIAS), None, 0, None)
        if error:
            raise OSError('MCI %s' % error)
        mci('setaudio %s volume to %d' % (UI_SOUND_ALIAS, 10 * ui_number(self.capture_volume.get(), 5, 100, 80)), None, 0, None)
        mci('play %s from 0' % UI_SOUND_ALIAS, None, 0, None)
    except Exception:
        log_activation('Som da confirmação automática: ' + traceback.format_exc())


def ui_sound_changed(self, *_):
    self.cfg['capture_sound'] = self.capture_sound.get()
    self.cfg['capture_volume'] = ui_number(self.capture_volume.get(), 5, 100, 80)
    self.save()
