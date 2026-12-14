# Changelog — ItemForge

Todas as mudanças notáveis deste projeto são registradas aqui, em pt-BR.
O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

> Registro retrospectivo da versão atual a partir do `README.md`: o README não
> informa a data de lançamento da 1.0.0, por isso nenhuma data é inventada aqui.

## [Não publicado]

### Acessibilidade

- Foco visível ao navegar por teclado (`:focus-visible` com contorno de 3px),
  para deixar claro qual controle está selecionado sem usar o mouse.

## [1.0.0]

### Adicionado

- Editor de itens com nome, descrição, tipo (arma, armadura, consumível,
  material, chave, acessório), raridade (comum a lendário), atributos
  (ataque, defesa, HP, mana, velocidade), preço em ouro, peso, empilhável ou
  único, efeito e ícone.
- Ícones pixel art 16×16 desenhados por código: 8 desenhos em 8 cores, com
  prévia grande do item mostrando raridade e atributos.
- Lista com filtros por tipo e raridade e busca por nome; criar, editar,
  excluir, duplicar e gerar item aleatório (🎲).
- Mochila / Loja em simulação: começar com 500 ouro, comprar, equipar arma e
  armadura somando atributos, usar consumíveis e vender por metade do preço;
  item único não pode ser comprado duas vezes.
- Vários conjuntos de itens salvos com nome, com autosave no navegador, e
  biblioteca de conjuntos.
- Exportar/importar JSON próprio
  (`{app, version, name, items, gold, bag, equipped}`) com validação: JSON
  inválido ou de outro app é rejeitado sem alterar nada.
- Conjunto de exemplo genérico "Tesouros de Elarien", com 6 itens.
- Arquivo único (`index.html`), zero dependências, sem servidor.

### Verificação registrada no README

- Playwright + headless Chromium: 37/37 verificações, zero erros de JS.
