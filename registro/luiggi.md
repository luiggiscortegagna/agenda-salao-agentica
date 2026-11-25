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