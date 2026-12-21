

# ---------------------------------------------------------------- copia de seguranca da ativacao
# A verificacao da licenca nao muda. So o arquivo onde a ativacao fica guardada ganha uma copia,
# porque uma queda de energia pode deixar esse arquivo vazio ou quebrado.

ui_original_license_init = LicenseSession.__init__
ui_original_license_persist = LicenseSession.persist


def ui_license_backup_path():
    return LICENSE_FILE.with_name(LICENSE_FILE.stem + '_copia' + LICENSE_FILE.suffix)


def ui_license_good(path):
    """Arquivo legivel com uma ativacao dentro? Nao confere a chave: isso continua com o programa."""
    try:
        data = json.loads(Path(path).read_text('utf-8'))
        return isinstance(data, dict) and bool(str(data.get('token', '')).strip())
    except (OSError, ValueError, TypeError, AttributeError):
        return False


def ui_disk_sync(path):
    """Garante que o arquivo saiu da memoria do Windows e foi para o disco."""
    with open(path, 'rb+') as f:
        os.fsync(f.fileno())


def ui_license_copy(source, target):
    """Copia com gravacao imediata no disco e troca atomica: nunca deixa o destino pela metade."""
    temp = Path(str(target) + '.tmp')
    with open(temp, 'wb') as f:
        f.write(Path(source).read_bytes())
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, target)


def ui_license_restore():
    """Na abertura: se a ativacao sumiu ou quebrou e a copia esta boa, volta a copia. Se so falta a copia, cria."""
    try:
        backup = ui_license_backup_path()
        if ui_license_good(LICENSE_FILE):
            if not ui_license_good(backup):  # primeira abertura desta versao, ou copia estragada
                ui_license_copy(LICENSE_FILE, backup)
            return
        if not ui_license_good(backup):
            return
        LICENSE_FILE.parent.mkdir(parents=True, exist_ok=True)
        ui_license_copy(backup, LICENSE_FILE)
        log_activation('Ativação recuperada da cópia de segurança (o arquivo estava vazio, quebrado ou ausente).')
    except Exception:
        log_activation('Cópia de segurança da ativação: ' + traceback.format_exc())


def ui_license_init(self, *args, **kwargs):
    ui_license_restore()
    ui_original_license_init(self, *args, **kwargs)


def ui_license_persist(self, *args, **kwargs):
    result = ui_original_license_persist(self, *args, **kwargs)
    try:
        if ui_license_good(LICENSE_FILE):
            ui_disk_sync(LICENSE_FILE)
            ui_license_copy(LICENSE_FILE, ui_license_backup_path())
    except Exception:
        log_activation('Cópia de segurança da ativação: ' + traceback.format_exc())
    return result


LicenseSession.__init__ = ui_license_init
LicenseSession.persist = ui_license_persist
