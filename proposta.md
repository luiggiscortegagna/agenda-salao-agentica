# Proposta: agenda do salão

Grupo: Luiggi Mathew Scortegagna e Gabrieli Granja Brandalise - Data: 2026-11-24

## Curiosidade
Confiança no agente para regras de negócio.

## Pergunta
Consigo confiar no agente para implementar as regras de conflito de horário entre vários profissionais? E como eu descubro quando ele erra?

## Hipótese (do grupo, escrita em 2026-11-24)
Espero que ele acerte a interface e os casos simples, mas erre combinações de regras (folgas, durações diferentes, intervalos), e que eu só perceba esses erros testando à mão, porque cada regra sozinha cabe em uma frase do pedido, mas as combinações ninguém fala. O agente implementa o que foi pedido, a tela parece pronta, e o erro só aparece quando alguém tenta o caso específico.

## Aposta de cada um
- Luiggi (2026-11-24): acho que a primeira regra que vai falhar é a do intervalo do almoço combinando com a duração do serviço (serviço longo que começa antes do almoço e termina dentro dele); de cada dez casos de teste, sete passam de primeira.
- Gabrieli (2026-11-24): Acho que a primeira regra que vai falhar é quando a cliente marcou com duas profissionais do salão no mesmo horário, ex: unha e cabelo. Acho que o agente vai verificar conflito só pela agenda de cada profissional, porque o pedido da dona do salão fala dos horários delas e não menciona a cliente. De cada 10 casos acho que 6 irão falhar. Aposto também que a maior parte dos erros dá pra descobrir só usando o sistema, sem ler o código, como faria alguém que nunca programou.

## Cenário
Dona Marlene tem um salão de beleza onde trabalham outras três profissionais.
O pedido dela:

> Oi! Tenho um salão e trabalham mais três meninas comigo, cada uma com seus horários. A agenda é um caderno no balcão e vive dando confusão: marcam duas clientes com a mesma profissional, ou marcam bem no dia da folga dela. Queria uma agenda onde cada uma cuidasse dos próprios horários e uma cliente não ficasse em cima da outra. Consegue fazer?

## O que pretendemos construir
Um site simples (Python, Flask, SQLite) com a área da cliente, para marcar horário, e a área de cada profissional, para definir horário de trabalho, folga, almoço e bloqueios. Na primeira metade cada um implementa uma das áreas com o agente. Na segunda, cada um tenta quebrar a área que o outro fez, e a dona do salão acrescenta regras. Fora do escopo: login, avisos por mensagem, pagamento, hospedagem e dois serviços no mesmo atendimento.

## Como pensamos em observar
Antes de cada etapa, quem não vai implementar escreve os casos de teste (situação e resultado esperado) em registro/casos/ e faz commit. Quem implementa anota, também antes, quantos casos acha que passam de primeira e quanto confia no agente. Pro agente dizemos cada regra em palavras simples, sem as combinações. Depois rodamos os casos à mão e anotamos, pra cada erro, como ele foi descoberto: lendo o código, aviso do agente, teste automático do agente, teste à mão ou o colega. Cada um guarda um registro próprio em registro/, com tempo previsto e real. As sessões com o agente são exportadas pra registro/sessoes/. Agente: Claude Code. Teto de gasto: plano Claude Pro mensal de cada integrante (R$ 110 cada, R$ 220 no total), sem compra de uso extra.