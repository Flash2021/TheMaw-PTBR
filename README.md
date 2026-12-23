# The Maw — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/TheMaw-PTBR/releases/latest)** (`TheMaw_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o executável na pasta do jogo).
3. Abra o jogo pela Steam. Na janela que aparece, deixe o idioma em "Português" e clique em Jogar.

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos). Mais detalhes no [LEIAME](instalador/LEIAME.txt).

## Sobre a tradução

Tradução completa para português do Brasil, feita a partir do inglês, o idioma original do jogo.

- Menus, opções, avisos, tutoriais, nomes das fases e placares
- A tela de conquistas de dentro do jogo e os créditos
- As três fases extras (cenas excluídas)
- A janela que abre antes do jogo (idioma, resolução, tela cheia)
- Letras acentuadas acrescentadas à fonte do jogo, montadas com as letras originais

O português ocupa o lugar do **inglês**. Continuam em inglês as conquistas mostradas pela própria Steam, as licenças de software, os nomes das teclas e o manual em PDF.

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

| Pasta | Conteúdo |
|---|---|
| `traducao/` | `textos.py` (a tradução) e `textos.tsv` (inglês e português lado a lado) |
| `fonte/` | Texturas da fonte: `original_en/` e `pt/` (PNG, para comparar) |
| `docs/` | Glossário, decisões de tradução e amostra da fonte |
| `dados/` | Posição e largura das caixas de texto, usadas para medir se tudo cabe |
| `ferramentas/` | Scripts Python (leitura e gravação dos pacotes `.hha` e dos bancos de dados do jogo, fonte, validação) |
| `instalador/` | Script do Inno Setup, LEIAME e imagens do instalador |

Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como gerar a tradução a partir do código

Requer Python 3.12 (Pillow, numpy, scipy, pefile e capstone) e o jogo instalado. Execute na pasta do repositório.

1. `python ferramentas/hha.py extrai <jogo>/content/loadonly.hha bruto/loadonly` e o mesmo com `textures.hha` para `bruto/textures`.
2. `python ferramentas/aplica.py` — gera os arquivos traduzidos em `saida/novo/`.
3. `python ferramentas/confere.py` — relê o resultado e compara com a tradução.
4. `python ferramentas/monta.py "<pasta do jogo original>"` — gera os pacotes e os dados do instalador.
5. `python ferramentas/imagens_instalador.py` e compile `instalador/TheMaw_PTBR.iss` no Inno Setup 6.

## Aviso

Tradução feita por fã, gratuita e sem vínculo com as empresas detentoras do jogo.
Os direitos do jogo, dos textos originais e das imagens originais pertencem à Twisted Pixel Games.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
