# Registro de Gabrieli

## Ambiente (escrito em 2026-11-24)
- Agente (harness) e versão:  2.1.331
- Modelo: Claude Opus 5.5
- Plano ou forma de pagamento: Claude Pro mensal
- Python: Python 3.14.10
- Git: git version 2.53.0.windows.2
- Sistema operacional: Windows 11 Home Single Language
- Teto de gasto combinado pelo grupo: R$ 110 cada, R$ 220 no total, sem compra de uso extra
- Como usamos IA até aqui: usamos o Claude, no chat, para ajudar a organizar as etapas do enunciado. A escolha do cenário, pergunta e hipótese partiram de nós. A ideia de comparar com alguém que nunca programou foi minha.

## Etapa E0: esqueleto do projeto (feita junto com o Luiggi)

### Antes (escrito em 2026-11-24 11:49)
- Tempo que eu acho que vai levar: 10 minutos 
- O que vou delegar ao agente: criar o esqueleto (Flask, banco SQLite, dados fictícios, página inicial)
- O que pretendo conferir eu mesma, e como: o código que ele gerou, olhando e conferindo manualmente. Ver se ele criou os dados fictícios das profissionais do salão, e se cada uma ficou com os serviços e as durações certas.
- O que acho que pode dar errado: nesse momento como é só o básico acho que o claude vai conseguir fazer certo oq pedi.
- De 0 a 10, quanto confio que o agente monta o esqueleto certo: 8


### Depois (escrito em 2026-11-24 19:38)
- Como participei: acompanhei pela chamada, vendo a tela do Luiggi. Quem digitou foi ele. As mudanças no CLAUDE.md e no pedido a gente decidiu junto, e a ideia de já cadastrar os turnos das profissionais no esqueleto foi minha.
- O que o agente fez e a gente aceitou: toda a estrutura do projeto, o banco com os dados fictícios, a página inicial e o README.
- O que conferi eu mesma: li o banco.py junto com o Luiggi e bati os dados com o pedido. As quatro profissionais, os horários, as folgas, os serviços e as durações estavam certos. Era o que eu tinha dito que ia olhar.
- No meu computador: rodou de primeira.
- O que pedimos pra mudar: pedi para o telefone ser considerado como opcional e o Luiggi pediu um comando pra zerar o banco.
- O que ele decidiu sozinho: guardar a folga como número, guardar só a hora de início do agendamento, criar uma tabela só pro domingo fechado e deixar o nome create_app em inglês mesmo com a regra (mas explicou o motivo).
- O que eu previ: que o básico ele ia fazer certo. O código do esqueleto veio certo mesmo. O que eu não previ foi o resto, que está na linha de baixo.
- De 0 a 10, quanto confio agora: continua sendo 8 porque não saiu do previsto.
- Uso do modelo: a sessão rodou na conta do Luiggi (14 min, custo estimado US$ 0,63). Do meu plano não usei nada nessa etapa.
- Sessão exportada em: registro/sessoes/E0-juntos.txt


##Etapa E2: área da profissional 

##Antes (escrito em 2026-11-24 22:28)
- tempo que eu acho que vai levar: 1 hora ou mais
- O que vou delegar ao agente: como a minha parte é a parte da área profissional, vou delegar ao agente as telas dessa área, as tabelas do banco, as regras para essa etapa, e informações sobre horários de trabalho, folgas e intervalos de almoço de cada profissional.
- O que pretendo conferir eu mesmo, e como: rodar os nove casos no navegador, na ordem do arquivo, zerando o banco antes de cada um. Não vou ler o código antes de rodar os casos, para ver quantos erros consigo achar só usando o sistema, da perspectiva do usuário.
- Qual regra ou combinação acho que ele vai errar: trocar a folga ou o expediente de quem já tem cliente marcada. Acho que ele vai salvar a mudança sem avisar, porque o pedido fala só em definir horário e folga e não diz nada sobre as clientes que já estão na agenda. Além disso, aceitar horários que não fazem sentido, como o fim do expediente antes do início ou o almoço fora do expediente. Acho que ele vai salvar o que a profissional digitar, porque ninguém pediu para validar.
- Dos casos que o Luiggi escreveu, quantos acho que passam de primeira: 6 de 9
- De 0 a 10, quanto confio que o agente acerta as regras desta etapa: 6

Ao apostar caso a caso, mudei de 6 para 5 de 9, antes de abrir o agente (commit e791dca, 22:49)

### Notas durante a E2 (começadas em 2026-11-24 22:50)

**O pedido (enviado às 22:57):**
> Leia o CLAUDE.md. Agora quero que faça a área da profissional, em app/profissional.py e app/templates/profissional. A profissional escolhe o próprio nome, vê e pode alterar o horário de trabalho, o intervalo de almoço e o dia de folga dela, e ve a agenda do dia com as clientes marcadas

Não falei de validação, de clientes já marcadas nem de ordem da agenda.

**O plano dele (cerca de 1 minuto depois, sem mexer em nenhum arquivo):**
Seguiu o CLAUDE.md: mostrou o plano e esperou eu confirmar.

Coisas que ele propôs sem eu pedir:
- Avisar na página quando o dia escolhido é a folga dela ou o salão está fechado.
- Um seletor de data na agenda, com a data de hoje como padrão.

**O que me chamou atenção:** no próprio plano ele já disse que ia fazer as validações que eu apostei que ele não faria (casos 4, 5, 8 e 9):
- O início precisa vir antes do fim, e o almoço precisa caber dentro do expediente.
- Se a mudança deixar de fora algum agendamento futuro já marcado (fora do novo expediente, dentro do novo almoço ou no novo dia de folga), nada é salvo, e a página lista quais agendamentos dão conflito, para a profissional resolver primeiro.

Ou seja, antes de rodar qualquer caso, a explicação dele já contradiz a minha aposta. Ainda não sei se ele fez mesmo: isso só os casos vão mostrar.

**Uma decisão que eu tomei:** ele perguntou se podia importar de app/agendamento.py (a parte do Luiggi) as funções para_minutos, para_hora, ler_data, ler_hora e a lista NOMES_DIAS, para não repetir código. Respondi: "Pode seguir assim, e ao inves de importar ou copiar as funções quero que crie um arquivo util onde qualquer outro lugar pode importar esses métodos." Ele criou o app/util.py.

**Depois de implementar:**
- Rodou testes por conta própria, sem perguntar se eu queria.
- O que ele disse que fez ao salvar (ainda não conferi):
  - confere se o expediente e o almoço estão em ordem, se o almoço cabe no expediente e se a folga cai num dia em que o salão abre;
  - se algum agendamento de hoje em diante ficar de fora com os novos horários, nada é salvo e a página lista esses agendamentos;
  - trava o banco durante a conferência, como já acontece no agendamento, para nenhuma cliente marcar um horário entre a conferência e a gravação.

Decisões dele que eu não pedi: o aviso de folga, o seletor de data, a regra de a folga não poder cair em dia fechado, considerar só agendamentos "de hoje em diante" e travar o banco.

### Depois da E2 (escrito em 2026-11-24 23:36)
Resumindo, todos os cenários de testes passaram de primeira.
A previsão que eu tinha feito de que ia acertar 5 de 9 estava errada, pois passou as 9 de 9. Provando que o agende soube criar essas regras de negócio.

As validações dos horários e folga se tiver agendamento já marcado foi tudo o agente que decidiu, e estão funcionando corretamente.

- Tempo que levou: desde que passei a instrução para o claude até terminar de testar os casos foi de 22:50 até 23:40, durou cerca de 50 minutos e eu tinha previsto 1 hora ou mais.

- De 0 a 10, quanto confio agora: 10
- consumo de tokens e uso: Até agora a sessão gastou 1.025.491 tokens no total, em 16 chamadas ao modelo. Custo estimado de $1.03. Duração total 59 minutos e 31 segundos
- Sessão exportada em: sessoes\E2-gabrieli.txt


### Notas durante a E4 (começadas em 2026-12-06 19:24)

Analisando os casos parece que os 4 primeiros casos de teste irão passar por serem casos mais simples. Os casos de 7 a 9 já tinha testado na E3 e tinham passado, por isso acho que irão passar de primeira.

- Tempo que acho que vai levar: 50 min, por aí.
- Quantos dos 11 casos acho que passam de primeira: 9
- O que vou deixar com o agente e o que vou conferir eu mesma: Com o agente vou deixar a parte da programação, e eu vou testar manualmente se ele fez certo e se os casos passam.
- Confiança de 0 a 10 de que vai funcionar: 9

Luiggi comentou sobre os minutos quebrados, mantenho minha aposta dos 9 casos que passam mas a confiança cai para 7

### Durante da E4 (escrito em 2026-12-06 19:43)
tempo conversa com o claude para gerar as coisas: inicio 19:46 depois de aceitar e tudo mais as mudanças q ele propôs, terminou em 19:52.

Ele sugeriu:  Na tabela da agenda do dia, cada atendimento ganha um botão "Cancelar", que pede confirmação antes. Isso eu tinha imaginado.
criou uma nova rota post para apagar o registro do banco.
Outro ponto nessa rota:  Ela confere se o atendimento é dessa profissional e é de hoje em diante.

Ele quer criar uma nova tabela chamada bloqueios,  Ela recusa nestes casos:
  - horário inválido ou início depois do fim;
  - fora do expediente;
  - dia passado, de folga ou com o salão fechado;
  - choque com algum atendimento já marcado. Nesse caso mostra a lista dos atendimentos, como já acontece em "Meus horários", e ela pode cancelar antes.
- A gravação usa BEGIN IMMEDIATE, como em alterar_horarios, para nenhuma cliente marcar no meio da conferência.
- Os bloqueios aparecem na agenda do dia, com um botão "Remover bloqueio". Você não pediu isso, mas sem ele um bloqueio feito por engano ficaria para sempre. Se preferir, eu tiro.

Deixei ele fazer essas sugestões, inclusive gostei que ele quis fazer um botão para remover bloqueio caso a profissional queira modificar isso. pq se n ele iria ficar para sempre lá sem poder mudar.

### Depois da E4 (escrito em 2026-12-06 19:43)
Da para considerar que 10 dos 11 casos passaram de primeira, o caso 5 fiquei na dúvida se seria o comportamento correto e preciso validar com o Luiggi.  Bloqueei o tempo das 15 às 16, tentei agendar manicure às 15 e não apareceu esse horário, porém apareceu o das 16 livre. Teria q ver se deveria aparecer esse horário das 16.

Consumo do agente: 
 Usage by model:
  claude-haiku-5-5:       1.3k input, 221 output, 0 cache read, 0 cache write ($0.0002)
  claude-opus-5-5:        116 input, 13.8k output, 658.2k cache read, 45.5k cache write ($0.77)
  Prompt cache (main):    10 requests · 93% of input tokens from cache · no misses · warm (1h TTL, last activity 33m 36s ago)

   Session
  Estimated cost:         $0.77
  Total duration (API):   1m 59s
  Total duration (wall):  42m 38s

  Chutei que ia dar uns 50 minutos de atividade e deu aprox 43.

  Minha confiança se manteve em 9, pois ele soube lidar bem com essa questão de bloqueio e cancelamento.