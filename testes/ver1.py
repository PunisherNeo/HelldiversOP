from base_teste import *
import tempfile
W,H=int(sys.argv[1]),int(sys.argv[2]); m=abrir('saida/t.exe',tempfile.mkdtemp()); print('nomes que substituem globais:',m.colisao)
tk=m.tk; r=tk.Tk(); er=[]; a=m.App(r); r.report_callback_exception=lambda *e:(er.append(e),m.traceback.print_exception(*e))
a.license_session=licenca(m); r.geometry(f'{W}x{H}+0+0'); pausa(r,1.2)
a.apply_equipped(['Águia | Metralhamento da Águia','Suporte | MGX-42 Tempestade de balas' if 'Suporte | MGX-42 Tempestade de balas' in m.CATALOG_MAP else 'Suporte | MG-43 Metralhadora','Sentinela | A/G-16 Gatling sentinela','Sentinela | A/AC-8 Canhão automático sentinela'])
a.actions[1].update(phrase='granada',output=71); a.action_list()
pausa(r,.5)
for k,_ in m.UI_PAGES: a.show_page(k); pausa(r,.5); foto(f'/tmp/v110_{W}_{k}.png')
print('min',r.minsize(),'erros',len(er)); os._exit(0)
