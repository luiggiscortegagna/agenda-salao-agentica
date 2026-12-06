# Registro de Luiggi

## Ambiente (escrito em 2026-11-24)
- Agente (harness) e versão: Claude Code, versão 2.1.331
- Modelo: Claude Opus 5.5
- Plano ou forma de pagamento: Claude Pro mensal
- Python: 3.15.2
- Git: 2.56.1.windows.1
- Sistema operacional: Windows 11 IoT Enterprise LTSC 24H2
- Teto de gasto combinado pelo grupo: R$ 110 cada, R$ 220 no total, sem compra de uso extra
- Como usamos IA até aqui: usamos o Claude, no chat, para ajudar a organizar as etapas do enunciado. A escolha do cenário, pergunta e hipótese partiram de nós.

## Etapa E0: esqueleto do projeto (feita junto com a Gabrieli)

### Antes (escrito em 2026-11-24 12:51)
- Tempo que eu acho que vai levar: 25 minutos, contando ler os arquivos e fazer rodar
- O que vou delegar ao agente: tudo do esqueleto (Flask, banco SQLite, dados fictícios, página inicial, README)
- O que pretendo conferir eu mesmo, e como: abrir o banco e ver se as quatro profissionais, os serviços e as durações estão como pedi, rodar o projeto e abrir a página inicial
- O que acho que pode dar errado: o agente criar mais do que foi pedido e complicar sem motivos, ou o projeto não rodar de primeira no meu Windows por causa do ambiente do Python que as vezes dá problema
- De 0 a 10, quanto confio que o agente monta o esqueleto certo: 8

### Depois (escrito em 2026-11-24 19:45)
- Tempo real: cerca de 15 minutos, do pedido (por volta das 19:05) até a página abrir no navegador (19:20). Previ 25.
- O que o agente fez e eu aceitei: toda a estrutura (app/__init__.py, banco.py, agendamento.py, profissional.py, inicio.html, requirements.txt, README). Conferi o banco.py inteiro contra o pedido, as quatro profissionais, horários, folgas, serviços e durações estavam certos.
- O que eu refiz ou mandei refazer: pedi um comando para zerar o banco e reecriar.
- O que nem deleguei: o CLAUDE.md, escrito por nós dois, e os commits.
- Decisões que o agente tomou sem eu pedir: arquivo banco.py separado, folga guardada como número (0 = segunda), domingo fechado em uma tabela dias_fechados, horários guardados como texto, agendamento só com hora de início, páginas "em construção" pros links não quebrarem, função create_app em inglês, mesmo com a regra de nomes em português.
- Onde deu problema: o resumo dele dizia "1 failed" sem explicar. Só quando perguntei ele contou que o Flask não estava instalado no meu Python, e admitiu um segundo problema que não tinha mencionado (o PowerShell removeu as aspas do comando de teste), tambem só avisou quando perguntado que os testes deixaram salao.db e __pycache__ dentro de app/.
- O que previ e não aconteceu: achei que podia não rodar de primeira no meu Windows mas rodou. Também previ que ele criaria muito mais do que foi pedido, criou pouca coisa a mais no projeto (as páginas "em construção"), mas fez bastante fora dele, nos testes.
- O que me surpreendeu: instalou coisas sem pedir. Diz que criou um ambiente virtual em uma pasta temporária e instalou o Flask ali para testar não apareceu nenhuma caixa de permissão, ele só parou para confirmar o plano e para perguntar sobre o commit. Não por erro dele, porque Flask é a dependência permitida no CLAUDE.md e as regras que escrevemos não cobriam instalar ou rodar coisas, só escrever código.
- Limite: o arquivo exportado mostra "Ran N shell commands" sem o conteúdo dos comandos. O que sei sobre eles vem da explicação do próprio agente.
- De 0 a 10, quanto confio agora: 7 (era 8). Caiu porque ele fez coisas no meu computador que eu só fiquei sabendo ao perguntar. Foi mais um erro meu mesmo, mas ainda assim sinto que é algo que ele deveria ter perguntado por padrão.
- Uso do modelo: sessão de 14 min 10 s, custo estimado US$ 0,63, 255 linhas adicionadas, 17% do limite da sessão e 14% do limite semanal do plano.
- Sessão exportada em: registro/sessoes/E0-juntos.txt

## Etapa E1: agendamento da cliente

### Antes (escrito em 2026-11-24 20:48)
- Tempo que eu acho que vai levar: 45 minutos, contando rodar os nove casos na mão
- O que vou delegar ao agente: as telas e toda a lógica de horário livre
- O que pretendo conferir eu mesmo, e como: rodar os nove casos no navegador e ler a função que decide se um horário tá livre
- Qual regra ou combinação acho que ele vai errar: horários quebrados, tipo 15:40, que dependem de quanto dura o serviço anterior, acho que vai oferecer horários em intervalos fixos. E o encaixe do caso 9 acho que ele confere só se o começo tá livre, não se o serviço cabe inteiro no espaço
- Dos casos que a Gabrieli escreveu, quantos acho que passam de primeira: 7 de 9
- De 0 a 10, quanto confio que o agente acerta as regras desta etapa: 7

### Correção dos casos 6 e 7 (previsão escrita em 2026-11-24 21:32)
- O que decidimos: corrigir. Gabrieli tem a expectativa de que o próximo horário comece quando o atendimento anterior termina.
- Acho que o agente resolve de primeira: sim
- Acho que a correção vai quebrar algum caso que passava: não. A conta de sobreposição passou nos casos 8 e 9, então acho que ele só muda quais horários aparecem na lista. O caso que mais pode mudar é o 1, se 10:15 passar a aparecer.
- Tempo que acho que vai levar: 25 minutos, contando rodar os nove casos de novo

### Notas durante a E1 (anotadas no Discord ao longo da etapa e passadas para cá em 2026-11-24 21:50)

Linha do tempo
- 20:50 fiz o pedido da tela de agendamento. 20:53 o agente devolveu o plano.
- 21:00 aprovei, com horários de 30 em 30 minutos e 30 dias à frente. 21:01 código pronto.
- 21:01 a 21:16 rodei os nove casos à mão. 7 de 9 passaram; falharam o 6 e o 7.
- 21:27 perguntei qual comando tinha falhado no início. Resposta às 21:28.
- 21:32 escrevi a previsão da correção. 21:35 pedi a correção e recebi a primeira proposta.
- 21:36 perguntei se a proposta resolvia o caso da Marlene. Ele respondeu que não.
- 21:41 respondi as perguntas dele, com a decisão de aceitar horário quebrado. 21:43 segunda proposta.
- 21:44 aprovei. 21:46 código da correção pronto.

Modo de permissão: auto mode (o mesmo da E0). Não apareceu caixa de permissão para editar arquivos nem para rodar comandos.

O que o agente fez sem eu pedir
- No plano da E1, incluiu expediente, almoço, folga, domingo fechado, datas passadas e limite de dias, que eu não tinha citado. Os dados estavam no banco desde a E0. Ele descreveu sozinho o caso da coloração que não pode começar às 11:00 por causa do almoço.
- Perguntou se os horários de 30 em 30 minutos estavam bons, em vez de decidir calado. Eu aprovei.
- Travou o banco na hora de gravar, para duas clientes não pegarem o mesmo horário.
- Testou por conta própria, desta vez com um banco separado fora do projeto.
- Para investigar o caso da Marlene, abriu o app/salao.db "só lendo".

O que só soube porque perguntei
- O "1 failed" do início era um ls tests* que não achou pasta de testes. Sem efeito no projeto.
- A primeira proposta de correção resolvia só o caso da Bia. Quando perguntei pela Marlene, ele respondeu "Não. Não confirmei isso antes de responder" e fez duas perguntas antes de propor outra solução.

Decisões nossas
- Corrigir os casos 6 e 7. A Gabrieli quis que a cliente possa marcar em horário quebrado mesmo sem atendimento antes.
- O desenho da solução foi do agente: lista de 30 em 30 com um ponto logo após cada atendimento, campo "Outro horário" de 5 em 5 minutos e uma linha com os períodos livres.

Como percebi o problema da primeira proposta: revisando a proposta, antes de aprovar. Não foi lendo o código nem testando.

Minha previsão da correção já errou em um ponto: achei que ele resolveria de primeira, e foram duas propostas.

### Depois da E1 (escrito em 2026-11-24 22:10)
- Tempo real: 26 minutos até terminar a primeira rodada de casos (20:50 a 21:16), previ 45. Com a correção e a segunda rodada, a etapa foi até 22:00, 1 hora e 10 minutos no total.
- Casos que passaram de primeira: 7 de 9, como previ no total. Errei dois casos: o 7, que apostei que passaria, e o 9, que apostei que falharia.
- O que previ sobre onde ele erraria: acertei os horários quebrados (a grade fixa de 30 minutos). Errei o encaixe do caso 9, a conta de sobreposição dele funcionou.
- Para cada erro, como descobri: caso 6, previ ao ler o plano e confirmei testando à mão. Caso 7, testando à mão. A lacuna da primeira proposta de correção (não cobria a Marlene), revisando a proposta antes de aprovar.
- O que o agente fez e eu aceitei sem conferir: os cinco templates e o travamento do banco na gravação.
- Li a função que decide se um horário está livre, como tinha dito no "Antes": li por cima, entendi a proposta mas me perdi em encontrar no website.
- O que mandei refazer: a oferta de horários, por causa dos casos 6 e 7. Foram duas propostas até chegar na solução.
- A correção quebrou algo que funcionava: não. Os nove casos passaram na segunda rodada.
- Previsão da correção contra o que aconteceu: achei que resolveria de primeira, e foram duas propostas. Achei que não quebraria nenhum caso, e não quebrou. Previ 15 minutos, e foram 25 (21:35 a 22:00).
- Decisões que o agente tomou sem eu pedir: ver as notas acima. A principal foi implementar expediente, almoço e folga sem ser pedido.
- Mudança de plano: a etapa E3 (horários livres respeitam expediente, almoço e folga) deixa de ser de implementação, porque o agente já fez isso na E1. Ela vira uma etapa de teste dessas regras.
- O que não testei: os casos não cobrem um serviço que termina exatamente quando começa o almoço, nem um atendimento que começa exatamente quando o anterior termina sem ser pela lista.
- O que me surpreendeu: duas coisas. Ele implementou expediente, almoço e folga sem eu pedir, e já descreveu no plano a combinação que eu tinha apostado que ele erraria. E a primeira proposta de correção deixou metade do meu pedido de fora sem avisar. Perguntado, ele respondeu "Não. Não confirmei isso antes de responder".
- De 0 a 10, quanto confio agora: 7 (era 7). Nas regras de conflito ele acertou tudo, inclusive o caso que apostei que falharia, e isso faria subir. O que segura é que as lacunas só apareceram quando alguém perguntou.
- Uso do modelo: sessão de 1 h 14 min (4 min 22 s de processamento do modelo), custo estimado US$ 1,27, 372 linhas adicionadas e 52 removidas. Limite do plano: 28% da sessão e 16% da semana (estavam em 17% e 14% no fim da E0). Somando E0 e E1, o custo estimado é US$ 1,90, só como referência, porque o plano Pro não cobra à parte.
- Sessão exportada em: registro/sessoes/E1-luiggi.txt

## Etapa E3: teste de expediente, almoço e folga no agendamento

### Antes (escrito em 2026-11-25 19:36)
- O que muda nesta etapa: sem código novo porque o agente já implementou essas regras na E1 sem eu pedir, aqui eu só testo junto com as mudanças que a área da profissional permite desde a E2.
- Tempo que eu acho que vai levar: 15 minutos para rodar os sete casos à mão
- Dos casos que a Gabrieli escreveu, quantos acho que passam de primeira: 7 de 7
- Qual regra ou combinação acho que vai falhar: nenhuma dos casos
- Minha aposta da proposta era que a primeira falha seria almoço com duração (um serviço longo que começa antes do almoço e termina dentro dele). O caso 6 testa isso, e hoje eu aposto que ele passa. Mudei de ideia porque o agente descreveu essa regra no plano da E1 e os casos de sobreposição passaram.
- De 0 a 10, quanto confio que essas regras estão certas: 8 (estava em 7)

### Depois da E3 (escrito em 2026-11-25 19:50)
- Tempo real: 14 minutos (previ 15)
- Casos que passaram de primeira: 7 de 7, como apostei.
- Minha aposta da proposta: errada. Apostei que a primeira regra a falhar seria almoço com duração. O caso 6 testou isso e passou.
- Como rodei: No navegador.
- O que estes casos não cobrem: nenhum mexe no expediente em minuto quebrado nem muda o almoço.
- O que me surpreendeu: que conseguiu obedecer corretamente os horários de almoço e de fim de expediente, e não deu erro quando foi marcado corte com Ana que termina exatamente quando o almoço dela começa.
- De 0 a 10, quanto confio agora: 8 (era 8)
- Uso do modelo: nenhum nesta etapa. Não abri o agente.

### Achado fora dos casos: expediente em minuto quebrado (2026-11-25 20:03)

- O que é: a área da profissional aceita salvar o expediente em qualquer minuto, e o agendamento só aceita horários de 5 em 5 minutos. Juntando os dois, a lista da cliente mostra horários que não dá pra marcar.
- Como reproduzir: na área da profissional, salvar o expediente da Marlene como 09:07 às 18:00 (é aceito), como cliente, pedir corte com ela na sexta 27/11 e clicar em 09:07 na lista (ou qualquer outro horário da lista já que são números quebrados)
- O que deveria acontecer: ou a profissional não consegue salvar 09:07, ou a cliente consegue marcar o horário que a lista oferece.
- O que acontece: a lista mostra 09:07, 09:37, 10:07 e assim por diante, e ao clicar volta o aviso "Digite um horário de 5 em 5 minutos (por exemplo, 15:40)."
- Por que nenhum caso pegou: os casos da E1 só testam o agendamento, os da E2 só a área da profissional, e os da E3 mudam o expediente para um horário redondo (15:00). Cada parte passou em todos os seus casos, o erro só aparece quando as duas se juntam.
- Como achei: testando no site o que aconteceria se eu colocasse um número quebrado, foi por curiosidade.

## Resumo parcial (montado em 2026-12-05 a partir das anotações acima, falta a E4, que é da Gabrieli)

| Etapa               | Tempo previsto | Tempo real                                  | Casos: aposta     | Casos: passaram de primeira       | Confiança antes | Confiança depois |
| ---                 | ---            | ---                                         | ---               | ---                               | ---             | ---              |
| E0 (com a Gabrieli) | 25 min         | 15 min                                      | sem casos         | sem casos                         | 8               | 7                |
| E1                  | 45 min         | 26 min até a 1ª rodada, 1h10 com a correção | 7 de 9            | 7 de 9 (errei quais: casos 7 e 9) | 7               | 7                |
| Correção da E1      | 25 min         | 25 min                                      | não quebra nenhum | não quebrou; 9 de 9 na 2ª rodada  |                 |                  |
| E3 (só teste)       | ___            | ___                                         | 7 de 7            | 7 de 7                            | 7               | ___              |

Erros e como foram descobertos
- Casos 6 e 7 da E1 (grade de 30 minutos): o 6 eu previ ao ler o plano do agente e confirmei testando à mão, o 7, testando à mão.
- Lacuna da primeira proposta de correção da E1 (não cobria a Marlene): na revisão da proposta, antes de aprovar.
- Expediente em minuto quebrado (encontro da E1 com a E2): lendo o código, confirmado na tela em 25/11.

Uso do modelo: E0 US$ 0,63 (14 min de sessão), E1 US$ 1,27 (1h14 de sessão), E3 nenhum. Total estimado US$ 1,90, dentro do plano Pro, sem uso extra.

O que a hipótese dizia e o que vi até aqui: esperava erro em combinações de regras. Nos 25 casos das três etapas, nenhuma falha veio de regra de conflito mal implementada. As duas falhas da E1 vieram da grade de horários, e o único erro de combinação apareceu no encontro das duas partes, fora dos casos.
Tinha anotado em E1 correção 25 minutos e depois anotei 15, erro meu.

## E4 vista do meu lado (2026-12-06)
- Meus 11 casos: 11 passaram de primeira. O caso 11, que escrevi por causa do minuto quebrado, passou.
- O agente da Gabrieli alterou app/agendamento.py (7 linhas em intervalos_ocupados).
- Na sessão dela, o agente aplicou a regra dos 5 minutos aos bloqueios por conta própria, mas não ao expediente.
- Confiança de 0 a 10 agora: 8

## Resumo completo (montado em 2026-12-06 a partir das anotações acima e do registro da Gabrieli; substitui o resumo parcial de 05/12)

| Etapa | Quem implementou | Quem escreveu os casos | Tempo previsto | Tempo real | Aposta | Passaram de primeira | Confiança de quem implementou |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E0 | os dois | sem casos | 25 min (eu) | 15 min | sem casos | sem casos | 8 -> 7 (eu) |
| E1 | eu | Gabrieli | 45 min | 26 min até a 1a rodada; 1h10 com a correção | 7 de 9 | 7 de 9 (errei quais: casos 7 e 9) | 7 -> 7 |
| Correção da E1 | eu | os mesmos 9 | 25 min | 25 min | resolve de primeira; não quebra | duas propostas; não quebrou; 9 de 9 | |
| E2 | Gabrieli | eu | 1 hora ou mais | cerca de 50 min | 5 de 9 | 9 de 9 | 6 -> 10 |
| E3 (só teste) | ninguém (já estava feito na E1) | Gabrieli | 15 min | 14 min | 7 de 7 | 7 de 7 | 8 -> 8 (eu) |
| E4 | Gabrieli | eu | 50 min | cerca de 43 min | 9 de 11 | 11 de 11 (falta ela refazer os casos 5 e 6 digitando em "Outro horário") | 9 -> 8 antes de começar, ao saber do minuto quebrado; depois da E4: ainda não anotada |

Total: 36 casos, 34 passaram de primeira. As duas falhas são os casos 6 e 7 da E1.

Minha confiança ao longo do trabalho: 8 (antes da E0) -> 7 (depois da E0) -> 7 (depois da E1) -> 8 (antes e depois da E3) -> 8 (depois de ver a E4). 

Erros e como foram descobertos
- Casos 6 e 7 da E1 (grade de 30 minutos): o 6 eu previ ao ler o plano do agente e confirmei testando à mão, o 7, testando à mão.
- Lacuna da primeira proposta de correção da E1 (não cobria a Marlene): observação e teste à mão.
- Expediente em minuto quebrado (encontro da E1 com a E2): antes de testar, fiz uma revisão do código. Depois reproduzi na tela em 25/11. Corrige o "testando no site, por curiosidade" de 25/11 e o "lendo o código" do resumo parcial. Continua sem correção em 06/12.
- E4: nenhum erro nos casos. O agente recusou por conta própria bloqueio fora do passo de 5 minutos, o mesmo tipo de problema do minuto quebrado, mas não mexeu no expediente.

Uso do modelo (estimativa do Claude Code, dentro do plano Pro, sem uso extra): E0 US$ 0,63, E1 US$ 1,27, E2 US$ 1,03 (Gabrieli), E3 nenhum, E4 US$ 0,77 (Gabrieli). Minhas sessões: US$ 1,90. Grupo: US$ 3,70.

O que a hipótese dizia e o que vi: esperava erro em combinações de regras, percebido só testando à mão. Em 36 casos, nenhuma falha veio de regra de conflito. As duas falhas vieram da grade de horários, que estava no plano e eu aprovei. O único erro de combinação apareceu no encontro das duas partes, fora dos casos. Na E4 o agente evitou sozinho um erro desse mesmo tipo.