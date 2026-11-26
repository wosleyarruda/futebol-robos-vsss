# Futebol de Robôs VSSS: campo e robôs

Projeto completo para montar uma equipe da categoria **IEEE Very Small Size Soccer (VSSS)**:
o campo oficial e 4 robôs (3 em campo + 1 reserva), com as peças impressas em 3D,
a eletrônica, as ligações e a ordem de construção.

**Página do projeto:** abra [`docs/index.html`](docs/index.html) no navegador
(ou a versão publicada no GitHub Pages, se estiver ativada).

## O que tem aqui

| Pasta / arquivo | Conteúdo |
|---|---|
| [`docs/index.html`](docs/index.html) | O projeto inteiro numa página: desenho cotado do campo, medidas oficiais, plano de corte no MDF, câmera e iluminação, especificação do robô, peças, ligações elétricas, software e lista de compras |
| [`docs/Projeto_Futebol_de_Robos_VSSS.pdf`](docs/Projeto_Futebol_de_Robos_VSSS.pdf) | O mesmo projeto em PDF, para imprimir |
| [`docs/Campo_VSSS_para_Marcenaria.pdf`](docs/Campo_VSSS_para_Marcenaria.pdf) | Só a parte do campo, para mandar à marcenaria |
| [`stl/`](stl) | As peças do robô para impressão 3D (revisão 2) |
| [`stl/LEIAME_IMPRESSAO.txt`](stl/LEIAME_IMPRESSAO.txt) | Quantidades, posição na mesa e configuração de impressão |
| [`modelo/robo_vsss.py`](modelo/robo_vsss.py) | Modelo paramétrico no Blender: muda uma medida e gera os STL de novo |

## Peças impressas (4 robôs)

| Arquivo | Medida (mm) | Por robô | Total |
|---|---|---|---|
| `chassi.stl` | 72 × 72 × 58 | 1 | 4 |
| `tampa.stl` | 72 × 72 × 5 | 1 | 4 |
| `placa_eletronica.stl` | 50 × 68 × 5 | 1 | 4 |
| `presilha_motor.stl` | 18 × 22 × 2,5 | 2 | 8 |
| `roda.stl` | Ø 34 × 7 | 2 | 8 |

PETG (ou PLA), bico 0,4 mm, camada 0,2 mm (rodas 0,12 mm), 3 perímetros, 30% de preenchimento
(rodas 100%). **Imprima 1 roda e 1 chassi primeiro** e teste com o motor e a bateria de verdade.

Com a tampa, o robô fica com 72 × 72 × 60 mm e cabe no cubo de 7,5 cm exigido pelas regras.

## Eletrônica de cada robô

- ESP32-C3 SuperMini (rádio ESP-NOW; um 5º fica no computador como base)
- 2 micromotores N20 6 V **sem encoder**, iguais entre si (500 ou 1000 rpm)
- Driver TB6612FNG
- Regulador step-down MP1482DS ajustado para **5,0 V** antes de ligar no ESP32
- Bateria LiPo 2S 7,4 V de até 60 × 24 × 20 mm, presa com velcro em cima da placa
- Chave KCD11-101, anel de borracha 30 × 2 mm como pneu, parafusos M2 × 8

Lista completa, com quantidades, na seção 15 da página do projeto.

## Gerar os STL de novo

As medidas ficam no começo de `modelo/robo_vsss.py`. Com o Blender instalado:

```
blender --background --factory-startup --python modelo/robo_vsss.py -- stl
```

## Regras

Medidas do campo e dos robôs tiradas das regras oficiais IEEE VSSS Série A de 2023.
As regras mudam de um ano para outro: confira a versão vigente no site da CBR ou da LARC.
