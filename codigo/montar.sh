set -e
cat parte1_base.py parte2_telas.py parte3_funcoes.py parte4_review.py parte6_estrategias.py parte7_shift.py parte8_licenca.py parte9_atualizacao.py parte10_som.py parte11_nave.py parte12_recarga.py parte13_contador.py parte14_chegada.py parte15_voz.py parte16_mudo.py parte17_leitura.py parte18_fonte.py parte19_combo.py parte5_instala.py parte20_unica.py > HelldiversOP_v127.py
PYTHONPATH=lib python3.12 gerar127.py "/home/claude/hd_projeto/Helldivers OP 1.0/Helldivers OP.exe" saida/t.exe HelldiversOP_v127.py
