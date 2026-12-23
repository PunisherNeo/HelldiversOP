# Helldivers OP

Programa para Windows que envia as sequências de estratégias do Helldivers 2 por atalho de teclado ou por voz (português), reconhece o equipamento da partida por captura de tela e mostra um painel sobre o jogo.

## Baixar e instalar

1. Baixe o `Helldivers OP vX.Y.zip` da [última versão](https://github.com/PunisherNeo/HelldiversOP/releases/latest).
2. Extraia a pasta num lugar onde você tenha permissão de gravação, como Documentos ou Área de Trabalho. **Não use Arquivos de Programas**, porque a atualização automática precisa gravar na pasta do programa.
3. Abra `Helldivers OP.exe` e ative a licença.

Perfis, estratégias cadastradas e licença ficam em `%LOCALAPPDATA%\SartiHD2Python` e não se perdem quando a versão muda.

## Atualização automática (a partir da 1.9)

O programa consulta as releases deste repositório 1 minuto depois de abrir e depois a cada 3 horas (dá para desligar em Configurações › Atualizações). Também há o botão **Verificar atualizações**.

Quando há versão nova, aparece um aviso no rodapé, sem abrir janelas durante o jogo. Ao escolher **Atualizar agora**, o programa:

1. baixa o zip da release e confere o SHA-256 com o arquivo `.sha256` publicado junto;
2. abre a versão nova em modo instalador e fecha;
3. a versão nova troca os arquivos da pasta do programa, mantendo o nome do executável, e abre de novo;
4. se algo falhar no meio, a versão anterior volta inteira.

O registro fica em `atualizacao.log`, na pasta de configurações.

## Como publicar uma versão nova

O jeito automático: a branch `publicar` guarda um único commit com `VERSAO` (ex.: `1.11`), `NOTAS.md`, `Helldivers OP v1.11.zip` e `Helldivers OP v1.11.zip.sha256`. Depois de atualizá-la, rode a automação **Publicar versão** (aba Actions › Run workflow, na branch `main`): ela confere o pacote e cria a release `v1.11`. Também dá para criar a release à mão no site, seguindo a tabela abaixo.


Cada release precisa ter, nesta ordem de importância:

| Item | Exemplo | Observação |
|---|---|---|
| Tag | `v2.0` | Número maior que o da versão instalada (`v1.10` é maior que `v1.9`). |
| Zip | `Helldivers OP v2.0.zip` | Uma pasta com `Helldivers OP.exe`, `_internal` e os textos. |
| Conferência | `Helldivers OP v2.0.zip.sha256` | Resumo SHA-256 do zip (`sha256sum arquivo.zip > arquivo.zip.sha256`). Sem ele, a versão não é oferecida. |
| Notas | texto da release | Aparecem na janela de atualização. |

Releases marcadas como *pre-release* ou rascunho não são oferecidas, porque o programa lê só a *latest*.

## Código

- `codigo/`: a camada da versão atual, em partes (`parte1` a `parte15`), e os scripts de montagem. `montar.sh` junta as partes e `gerar118.py` injeta a camada no executável 1.0 original; `pacote118.py` monta a pasta de distribuição e coloca os sons em `_internal/sons/` (`identificado.mp3` e `recarga_pronta.mp3`; os MP3 não ficam no repositório, só no zip da release). Precisa do `Helldivers OP.exe` 1.0 original (não incluído) e do pacote `bytecode` 0.19.3 (`pip install bytecode==0.19.3`).
- `testes/`: testes que carregam o executável gerado no Python, com as chamadas do Windows simuladas.

A verificação de licença do programa original não é alterada pela camada.
