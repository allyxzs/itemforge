# 🎒 ItemForge — Editor de itens e inventário para jogos

![CI](https://github.com/allyxzs/itemforge/actions/workflows/ci.yml/badge.svg) ![HTML](https://img.shields.io/badge/HTML-5-orange) ![CSS](https://img.shields.io/badge/CSS-3-blue) ![JS](https://img.shields.io/badge/JS-puro-yellow) ![zero dependências](https://img.shields.io/badge/dependências-zero-brightgreen) ![pt-BR](https://img.shields.io/badge/idioma-pt--BR-green) ![arquivo único](https://img.shields.io/badge/arquivo_único-index.html-blueviolet) ![versão](https://img.shields.io/badge/versão-1.0.0-blue) ![MIT](https://img.shields.io/badge/licença-MIT-green)

Crie os itens do seu jogo direto no navegador — armas, armaduras, poções e tesouros com atributos, raridade e ícone pixel art — e teste tudo na mochila: compre, equipe, use e venda, como se estivesse jogando. Sem instalar nada, sem servidor.

![Demonstração](assets/demo.gif)

## ✨ O que ele faz

- **Editor de itens** — cada item tem nome, descrição, tipo (arma, armadura, consumível, material, chave, acessório), raridade (comum, incomum, raro, épico, lendário), atributos (ataque, defesa, HP, mana, velocidade), preço em ouro, peso, empilhável ou único, efeito e ícone.
- **Ícones pixel art 16×16** — 8 desenhos feitos por código (espada, escudo, poção, chave, gema, livro, moeda, bota) em 8 cores; a prévia do item mostra o ícone grande com a raridade e os atributos.
- **Lista com filtros** — filtre os itens por tipo e por raridade, busque por nome; crie, edite, exclua, duplique ou gere um item aleatório (🎲).
- **Mochila / Loja (simulação)** — comece com 500 ouro, compre itens na loja, equipe uma arma e uma armadura (os atributos somam nos totais), use consumíveis (o efeito aparece e a unidade some) e venda o que não precisa por metade do preço. Item único não pode ser comprado duas vezes.
- **Vários conjuntos** — salve quantas listas de itens quiser com nome, duplique ou exclua; tudo com autosave no navegador.
- **Biblioteca de conjuntos** — guarde conjuntos com nome e carregue quando quiser.
- **Exportar / importar** — JSON no formato próprio do ItemForge (`{app, version, name, items, gold, bag, equipped}`) com validação: JSON inválido ou de outro app é rejeitado sem alterar nada.
- **Conjunto de exemplo** — "Tesouros de Elarien": 6 itens genéricos (Espada do Amanhecer, Poção de Cura, Escudo de Carvalho, Chave de Cristal, Gema do Sol e Botas do Vento), só para mostrar como tudo funciona. É um exemplo genérico, não faz parte da história canônica do Lia Adventure.

## 🚀 Como usar

1. Abra o site (ou o `index.html` direto no navegador — não precisa de servidor)
2. O conjunto de exemplo já abre pronto — clique num item para editar nome, tipo, raridade, atributos, preço e ícone
3. Clique em **🎒 Mochila / Loja**, compre a Espada do Amanhecer, equipe e veja o ATQ subir
4. Salve o conjunto na biblioteca e exporte em JSON quando quiser guardar

![Editor com o conjunto de exemplo](assets/print-editor.png)
![Mochila e loja com os itens do exemplo](assets/print-mochila.png)

## ⌨️ Atalhos

| Tecla / ação | O que faz |
|---|---|
| Clique num item (editor) | Selecionar o item para editar |
| Clique num ícone / cor | Trocar o ícone ou a cor do item |
| 🎲 Aleatório | Criar um item com nome, tipo, raridade e atributos sorteados |
| Comprar (loja) | Adicionar o item à mochila e descontar o preço do ouro |
| Equipar / Desequipar | Colocar ou tirar a arma ou a armadura do slot |
| Usar (consumível) | Consumir 1 unidade e mostrar o efeito |
| Vender | Remover 1 unidade e receber metade do preço em ouro |

## 🛠️ Como funciona

- **Arquivo único** (`index.html`), HTML + CSS + JS puro, **zero dependências**
- Cada conjunto é uma lista de itens: `nome`, `desc`, `type` (arma/armadura/consumivel/material/chave/acessorio), `rarity` (comum/incomum/raro/epico/lendario), `atk`, `def`, `hp`, `mana`, `spd`, `price`, `weight`, `stack` (empilhável), `effect`, `icon` (espada/escudo/pocao/chave/gema/livro/moeda/bota) e `color`
- A simulação guarda `gold` (começa em 500), `bag` (id → quantidade) e `equipped` (arma e armadura) dentro do próprio conjunto
- Os totais equipados somam os atributos da arma e da armadura; vender devolve metade do preço (arredondado para baixo)
- Os ícones são mapas 16×16 desenhados por código num canvas, com a cor escolhida e um brilho mais claro; a Lia usa o mesmo mapa 16×16 do PaletteForge/PixelForge
- Conjuntos, biblioteca e autosave vivem em `localStorage` (`itemforge_sets_v1`, `itemforge_current_v1` e `itemforge_library_v1`)
- Nada é enviado para servidor nenhum — tudo acontece no seu navegador

## ✅ Verificação

Testado com Playwright + headless Chromium, **37/37 verificações, zero erros de JS**:

- conjunto de exemplo abre com 6 itens (1 lendário, 2 raros) e estatísticas certas (valor total 1.185 ouro, peso 8,5);
- mascote Lia desenhado (166 pixels opacos); os 6 ícones do exemplo desenham e são todos diferentes;
- filtros por tipo e por raridade, busca por nome;
- criar/editar/duplicar/excluir item e gerar item aleatório; trocar o ícone e a cor altera o desenho;
- mochila: comprar poção (500 → 475 ouro) e empilhar ×2, comprar espada única (não deixa comprar 2×), equipar soma ATQ 18, usar poção consome 1 unidade, vender devolve metade do preço (+12 ouro), reiniciar mochila volta aos 500 ouro;
- export JSON válido (download real); JSON de outro app e texto que não é JSON rejeitados sem alterar nada; import de JSON válido cria o conjunto;
- biblioteca salva e sobrevive a reload; autosave sobrevive a reload; novo conjunto criado vazio;
- layout sem overflow horizontal em 390 px de largura, no editor e na mochila.

Prints e GIF acima são capturas reais do app rodando.

## ⚠️ Limites honestos

- O JSON é o **formato próprio do ItemForge** — não é o formato de uma engine específica (Godot, Unity, RPG Maker); para usar numa engine é preciso converter.
- Os dados vivem **só nesse navegador** (localStorage) — trocar de navegador ou limpar os dados apaga tudo. Use o JSON para guardar.
- A loja é uma **simulação com ouro fictício**: não há economia real, preços dinâmicos nem negociação com NPCs.
- Os ícones são **desenhos simples em código**, não sprites originais — servem para visualizar o item, não para usar direto no jogo.
- O conjunto de exemplo é genérico e não faz parte da história canônica do Lia Adventure.

## 💜 Feito com

ItemForge é parte da família Forge — feito para o fluxo de pixel art e música do Lia Adventure, junto com o [BeatForge](https://allyxzs.github.io/beatforge/) (beat maker), o [PixelForge](https://allyxzs.github.io/pixelforge/) (editor de pixel art), o [PaletteForge](https://allyxzs.github.io/paletteforge/) (extrator de paletas), o [TileForge](https://allyxzs.github.io/tileforge/) (mapas em tiles), o [SfxForge](https://allyxzs.github.io/sfxforge/) (efeitos sonoros), o [StoryForge](https://allyxzs.github.io/storyforge/) (diálogos e histórias), o [AnimForge](https://allyxzs.github.io/animforge/) (animações de sprites) e o [QuestForge](https://allyxzs.github.io/questforge/) (quests).

Feito com ♥ e JavaScript puro — seus itens nunca saem do seu navegador.
