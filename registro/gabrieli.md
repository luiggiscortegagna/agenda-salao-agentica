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
- Dos casos que o Luiggi escreveu, quantos acho que passam de primeira: 5 de 9
- De 0 a 10, quanto confio que o agente acerta as regras desta etapa: 6