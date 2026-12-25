

# ---------------------------------------------------------------- reconhecimento de voz
# O original mandava o som cru ao Vosk com a lista de comandos e aceitava o resultado pela confianca. Medido com
# 1.300 falas (quatro vozes brasileiras), isso perdia quase tudo com microfone baixo, nunca reconhecia palavras
# fora do vocabulario do modelo e disparava com conversa. Agora:
#   1. cada fala e recortada pelo som e tem o volume ajustado antes de ir ao modelo;
#   2. palavras que o modelo nao conhece viram pedacos ou grafias de mesmo som que ele conhece;
#   3. o comando so vale se ganhar das palavras comuns de conversa e do segundo colocado.

import array
import traceback

VOICE_ALIAS = {
    'laser': ('lei ser', 'leis'), 'tesla': ('tensa',), 'arpão': ('ar pão',), 'rearmar': ('ré armar',),
    'railgun': ('rail game', 'rail quão', 'rail gane', 'rei game'), 'gatling': ('gatinho', 'gata in', 'gate in', 'gato ring'),
    'bombão': ('bombom', 'bom bom', 'bom pão'), 'cremador': ('crema dor', 'cremar dor', 'queimador'),
    'rotatória': ('rota história', 'rota tó ria', 'rota teoria'), 'teleporte': ('tele porte', 'tele pote'),
    'gaseificação': ('gás edificação', 'classificação'), 'metralhamento': ('metralha mento', 'metralha momento', 'metralha medo'),
    'granadeira': ('granada eira', 'grana dera', 'grana madeira'), 'emancipador': ('emancipar dor', 'emancipado'),
    'desescalador': ('dez escalador', 'desde escalador', 'de escalador'), 'desfolhador': ('desfolhar dor',),
    'antimaterial': ('anti material', 'ante material'), 'tectônica': ('tectónica',),
}
VOICE_COMMON = '''que não de a o e é você eu um uma se para com por mas como do da no na em os as dos das me te ele ela isso
esse essa este esta aqui ali lá aí agora já só também bem muito mais menos tudo nada todo toda todos cara mano velho gente
beleza valeu calma espera peraí vamos vai vou vem veio foi era ser está estou tá tô tava estava tem tinha ter fazer faz fez dar
deu dá ver viu olha olhar pegar pega pegou falar fala falou achar acho achei saber sei sabe quer quero queria pode posso podia
precisa preciso ir indo ficar fica ficou sair sai entrar entra matar mata matou morrer morreu morri jogar joga jogo jogou correr
corre atrás frente lado cima baixo dentro fora direita esquerda meio perto longe onde quando quem qual quanto porque então depois
antes hoje ontem amanhã hora horas minuto tempo dia noite casa trabalho coisa vez vezes pouco pouca grande pequeno bom boa ruim
legal certo errado sim claro verdade sério nossa caramba ajuda ajudar cuidado bicho bichos inimigo arma armas bala balas vida mapa
missão objetivo nível dois três quatro cinco seis dez outro outra mesmo ainda sempre nunca até sem sobre entre meu minha seu sua
nosso dele dela pronto obrigado desculpa mal tranquilo entendi pra pro né ué ah oh hum'''.split()
VOICE_FRAME = .02          # segundos por quadro na deteccao de fala
VOICE_LEAD, VOICE_QUIET = 18, 22   # quadros guardados antes da fala; quadros de silencio que a encerram
VOICE_DROP, VOICE_BURST = .4, 4    # abaixo desta fracao da voz ja e silencio; quadros altos tolerados no fim
VOICE_LONGEST = 4.5        # fala mais longa que isto (s) e conversa


def voice_spellings(phrase, known):
    """Formas de dizer o comando com palavras que o modelo conhece. Lista vazia: ele nunca sera reconhecido."""
    options = []
    for word in phrase.split():
        forms = [word] if known(word) else []
        forms += [a for a in VOICE_ALIAS.get(word, ()) if all(known(p) for p in a.split())]
        if not forms:
            cuts = [(word[:i], word[i:]) for i in range(2, len(word) - 1)]
            cuts = [c for c in cuts if known(c[0]) and known(c[1])]
            cuts.sort(key=lambda c: -min(len(c[0]), len(c[1])))
            forms = [' '.join(c) for c in cuts[:3]]
        if not forms:
            return []
        options.append(forms[:5])
    out = ['']
    for forms in options:
        out = [(a + ' ' + b).strip() for a in out for b in forms][:12]
    return out


class VoiceEar:
    """Recebe o som do microfone (int16) e devolve [(comando, nota de 0 a 1)]. 55% e o ponto de equilibrio medido."""

    def __init__(self, vosk, model, rate, phrases, hold=False):
        self.vosk, self.model, self.rate, self.hold = vosk, model, rate, hold
        known = lambda w: model.vosk_model_find_word(w) >= 0
        self.spoken, self.missing = {}, []
        for phrase in phrases:
            forms = voice_spellings(phrase, known)
            if not forms:
                self.missing.append(phrase)
            for form in forms:
                if form == phrase or form not in phrases:
                    self.spoken.setdefault(form, phrase)
        used = {w for form in self.spoken for w in form.split()}
        dump = lambda words: json.dumps(list(words) + ['[unk]'], ensure_ascii=False)
        self.commands = dump(self.spoken)
        self.common = dump(w for w in dict.fromkeys(VOICE_COMMON) if w not in used and known(w))
        self.step = max(1, rate // 16000)
        self.size = int(rate * VOICE_FRAME)
        self.reset()

    def reset(self):
        self.tail, self.frames, self.levels, self.history = array.array('h'), [], [], []
        self.floor, self.start = 6.0, None

    def level(self, frame):
        """Energia do quadro com os graves reduzidos (ventilador, motor e explosao pesam menos)."""
        s = [sum(p) / self.step for p in zip(*(frame[i::self.step] for i in range(self.step)))] if self.step > 1 else frame
        return (sum((b - .9 * a) ** 2 for a, b in zip(s, s[1:])) / max(1, len(s))) ** .5

    def feed(self, data):
        """Trata um bloco de som; devolve os comandos das falas que terminaram nele."""
        found = []
        self.tail.frombytes(data)
        while len(self.tail) >= self.size:
            frame, self.tail = self.tail[:self.size], self.tail[self.size:]
            level = self.level(frame)
            self.frames.append(frame)
            self.levels.append(level)
            if self.hold:
                continue  # segurando a tecla: a fala inteira e avaliada ao soltar
            self.history = (self.history + [level])[-150:]
            self.floor = max(6.0, sorted(self.history)[len(self.history) // 5])
            loud = level > self.floor * 2.2
            if self.start is None:
                if loud and sum(v > self.floor * 2.2 for v in self.levels[-4:]) >= 3:
                    self.start = 0
                    del self.frames[:-VOICE_LEAD - 1], self.levels[:-VOICE_LEAD - 1]
                elif len(self.frames) > VOICE_LEAD * 2:
                    del self.frames[:-VOICE_LEAD - 1], self.levels[:-VOICE_LEAD - 1]
                continue
            # O fim e medido contra a forca da propria voz: som de jogo mais fraco e estouros curtos nao a prolongam.
            voice = sorted(self.levels)[len(self.levels) * 4 // 5]
            limit = max(self.floor * 2.2, voice * VOICE_DROP)
            size = len(self.frames) * VOICE_FRAME
            if len(self.levels) >= VOICE_LEAD + VOICE_QUIET and sum(v > limit for v in self.levels[-VOICE_QUIET:]) <= VOICE_BURST:
                found += self.judge(self.frames) if size <= VOICE_LONGEST else []
                self.start = None
                del self.frames[:-VOICE_LEAD], self.levels[:-VOICE_LEAD]
            elif size > VOICE_LONGEST + 1:
                del self.frames[:50], self.levels[:50]  # conversa longa: nao acumula
        return found

    def finish(self):
        """Fim da tecla de fala: avalia tudo o que foi dito enquanto ela estava pressionada."""
        frames, levels = self.frames, self.levels
        self.reset()
        if len(frames) < 8:
            return []
        limit = max(6.0, sorted(levels)[len(levels) // 5]) * 2.0
        loud = [i for i, v in enumerate(levels) if v > limit] or [0, len(levels) - 1]
        return self.judge(frames[max(0, loud[0] - VOICE_LEAD):loud[-1] + 15])

    def nbest(self, sound, grammar, count):
        rec = self.vosk.KaldiRecognizer(self.model, self.rate, grammar)
        rec.SetMaxAlternatives(count)
        rec.AcceptWaveform(sound)
        return [(a.get('text', ''), a.get('confidence', 0)) for a in json.loads(rec.FinalResult()).get('alternatives', [])]

    def judge(self, frames):
        sound = array.array('h')
        for frame in frames:
            sound.extend(frame)
        peaks = sorted(map(abs, sound[::7]))
        gain = min(40.0, 11000 / max(1, peaks[int(len(peaks) * .98)]))
        sound = array.array('h', [max(-32768, min(32767, int(v * gain))) for v in sound])
        sound.extend([0] * (self.rate // 5))
        sound = sound.tobytes()
        heard = self.nbest(sound, self.commands, 12)
        best, other = {}, -1e9
        for text, points in heard:
            phrase = self.spoken.get(text)
            if phrase:
                best[phrase] = max(points, best.get(phrase, -1e9))
            else:
                other = max(other, points)
        if not best:
            return []
        rank = sorted(best, key=best.get, reverse=True)
        first = best[rank[0]]
        second = best[rank[1]] if len(rank) > 1 else -1e9
        common = max([p for t, p in self.nbest(sound, self.common, 3) if t] or [-1e9])
        if self.hold:  # quem segura a tecla quer dar um comando: aceita com mais folga
            slack = min(6 - (common - first), 8 - (other - first), first - second - 1)
        else:
            slack = min(.5 - (common - first), 3 - (other - first), first - second - 2.5)
        score = min(1.0, .55 + .06 * slack)
        return [(rank[0], score)] if score >= .25 else []  # abaixo disso e conversa: nem mostra na tela


# --- fim do ouvinte
voice_worker_original = voice_worker


def voice_worker(encoded):
    """Processo do microfone. O teste de audio (so o medidor) continua no original."""
    settings = json.loads(base64.b64decode(encoded).decode('utf-8'))
    if settings.get('meter_only'):
        return voice_worker_original(encoded)

    def emit(kind, value):
        print(json.dumps([kind, value], ensure_ascii=True), flush=True)

    gate = mute = None
    try:
        print('Helldivers OP | ' + time.strftime('%Y-%m-%d %H:%M:%S') + ' | ' + str(sys.executable), file=sys.stderr, flush=True)
        if settings.get('macro_gate') and kernel32 is not None:
            gate = kernel32.OpenEventW(0x100000, False, settings['macro_gate'])
            if not gate:
                raise OSError('Não foi possível sincronizar o microfone com os atalhos.')
            mute = kernel32.OpenEventW(0x100000, False, settings['macro_gate'] + UI_MUTE_SUFFIX)  # tecla de silenciar
        signaled = lambda event: bool(event and kernel32.WaitForSingleObject(event, 0) == 0)
        muted = lambda: signaled(mute)
        blocked = lambda: signaled(gate) or muted()
        emit('voice_status', 'Importando Vosk e sounddevice...')
        import sounddevice as sd
        import vosk
        selected = settings.get('device')
        device = int(selected['index']) if selected else None
        info = sd.query_devices(device, kind='input')
        if selected and (info['name'] != selected['name'] or sd.query_hostapis(info['hostapi'])['name'] != selected['host']):
            raise RuntimeError('Microfone mudou. Atualize a lista e selecione novamente.')
        if not MODEL.is_dir():
            raise FileNotFoundError(f'Modelo ausente: {MODEL}')
        emit('voice_status', 'Carregando modelo de português...')
        vosk.SetLogLevel(0)
        model = load_voice_model(vosk, MODEL)
        vosk.SetLogLevel(-1)
        key = settings.get('ptt_key', 0)
        if key and not valid_ptt(key):
            raise ValueError('Tecla de voz inválida.')
        rate = int(info['default_samplerate'])
        ear = VoiceEar(vosk, model, rate, settings.get('phrases', []), hold=bool(key))
        lost = ' — sem som conhecido: ' + ', '.join(ear.missing) if ear.missing else ''
        emit('voice_status', 'Abrindo microfone: ' + info['name'])
        audio = queue.Queue(maxsize=60)

        def callback(data, frames, when, status):
            if status:
                print(str(status), file=sys.stderr, flush=True)
            try:
                audio.put_nowait(bytes(data))
            except queue.Full:
                pass

        def volume(data):
            emit('volume', min(100, int(max(map(abs, memoryview(data).cast('h')), default=0) * 100 / 12000)))

        block = max(1, rate // (25 if key else 10))
        with sd.RawInputStream(device=device, samplerate=rate, blocksize=block, dtype='int16', channels=1, callback=callback):
            if key:
                ready = 'Pressione e segure ' + ptt_name(key) + ' para falar — ' + info['name'] + lost
                emit('voice_ready', ready)
                voice_hold(ear, audio, key, blocked, emit, volume, ready)
            else:
                emit('voice_ready', 'Microfone ativo — ' + info['name'] + lost)
                quiet = False
                while True:
                    try:
                        data = audio.get(timeout=15)
                    except queue.Empty:
                        raise RuntimeError('O microfone parou de enviar som.')
                    if muted():
                        if not quiet:
                            emit('volume', 0)
                        quiet = True
                        ear.reset()
                        continue
                    quiet = False
                    volume(data)
                    for found in ear.feed(data):
                        if not muted():
                            emit('voice_result', list(found))
    except Exception as e:
        emit('voice_error', str(e) or type(e).__name__)
        traceback.print_exc()
        return 1
    finally:
        for event in (gate, mute):
            if event:
                kernel32.CloseHandle(event)
    return 0


def voice_hold(ear, audio, key, blocked, emit, volume, ready):
    """Segurar para falar. O microfone ja esta aberto, entao o comeco da palavra nao se perde; fora da tecla,
    so o ultimo 0,3 s fica guardado e nada e reconhecido."""
    before, after = 8, .25  # blocos de 40 ms antes da tecla; segundos ainda ouvidos depois de soltar
    recent, armed = [], False  # armed: a tecla ja foi vista solta com os atalhos livres
    while True:
        try:
            recent = (recent + [audio.get(timeout=.03)])[-before:]
        except queue.Empty:
            pass
        pressed = down(key)
        if blocked() or not armed:
            armed = not pressed and not blocked()
            continue
        if not pressed:
            continue
        emit('voice_status', 'Ouvindo — solte ' + ptt_name(key) + ' para executar.')
        ear.reset()
        for data in recent:
            ear.feed(data)
        recent, released, stopped = [], None, False
        while released is None or time.monotonic() - released < after:
            if blocked():
                stopped = True
                break
            if released is None and not down(key):
                released = time.monotonic()
            try:
                data = audio.get(timeout=.03)
            except queue.Empty:
                continue
            volume(data)
            ear.feed(data)
        emit('volume', 0)
        emit('voice_status', ready)
        armed = not down(key)
        if stopped:
            ear.reset()
            continue
        for found in ear.finish():
            emit('voice_result', list(found))
