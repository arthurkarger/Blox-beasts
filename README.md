# 4 Weeks on a Raft · 0.1.0

Um protótipo de navegação com o visual do Roblox clássico. A jangada tem 16 × 16 studs, tábuas com encaixes aparentes, quatro flutuadores laranja e amarrações de corda. O objetivo desta versão é avaliar a sensação de movimento. Não há HUD, coleta, inventário, ilhas ou combate.

## Abrir no Roblox Studio

Com Python 3.9 ou mais recente, execute na pasta do projeto

```sh
python3 build.py
```

Abra **4WeeksOnARaft_0.1.0.rbxlx** pelo menu de arquivo do Studio e pressione **Play**. Quem já tem o arquivo exportado pode abri-lo direto. Não é necessário instalar plugins ou usar a Command Bar. No editor, o mar é uma prévia. Durante o jogo, o servidor substitui a prévia por água de Terrain.

## O que testar

1. Ao entrar, confira se o avatar aparece no centro, com a câmera e os controles próprios do Roblox. O arquivo solicita R6. Se o Studio carregar outra configuração, confira **Avatar Settings → ⋯ → R6 Only** na experiência.
2. Fique parado e gire a câmera. A espuma avança da proa para a popa, o rastro se abre e desaparece e a jangada balança levemente. A câmera não é animada por script.
3. Ande e pule perto das bordas. Só o piso invisível colide. As tábuas e cordas são visuais.
4. Pule na água. Nade de volta e pule para subir na jangada. Para facilitar testes, o servidor traz o personagem de volta ao se afastar mais de 56 studs ou mergulhar cerca de 15 studs.
5. Para multiplayer, inicie um teste de servidor com dois clientes. Verifique a estabilidade dos personagens e a direção do movimento da espuma em ambos.

## Organização

- `build.py` gera a cena, a iluminação e o arquivo XML editável, usando apenas a biblioteca padrão do Python.
- `src/Ocean.server.luau` prepara um volume de água de 1280 × 24 × 1280 studs com a linha d'água em Y = 0. A neblina cobre o limite visível.
- `src/Motion.luau` calcula a oscilação e as trajetórias. A frente da jangada aponta para −Z.
- `src/Sailing.client.luau` move apenas a parte visual e reaproveita as mesmas peças de espuma. A versão para toque usa 60 peças móveis de água e limita as atualizações a 30 Hz. No computador são 98 peças e até 60 Hz.
- `src/Ambience.client.luau` usa dois efeitos opcionais do Creator Store, [água e brisa](https://create.roblox.com/store/asset/9126010630) e [rangidos](https://create.roblox.com/store/asset/9120835880), da Pro Sound Effects. A disponibilidade dos áudios depende das permissões do Roblox. Para desligar os efeitos, altere `enabled` para `false`.

Edite os fontes antes de gerar novamente. O gerador substitui o arquivo de destino e não importa alterações feitas no Studio. Para preservar uma edição manual, salve-a em outro arquivo.

## Verificação local

```sh
python3 build.py
python3 tests/verify.py
lua tests/motion.lua
```

O último teste usa Lua 5.3 ou superior. Os testes conferem o XML, as referências entre objetos, a igualdade dos scripts incorporados, o piso e as curvas de movimento. Não executam a física, a renderização ou o áudio do Roblox Studio.
