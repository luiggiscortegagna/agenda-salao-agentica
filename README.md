# agenda-salao-agentica

Sistema web pequeno de agenda para um salão de beleza com quatro profissionais.
Feito com Python 3, Flask e SQLite.

## Como rodar

No terminal, dentro da pasta do projeto:

```
python -m venv .venv
```

Ative o ambiente virtual:

- Windows (PowerShell): `.venv\Scripts\Activate.ps1`
- Linux/macOS: `source .venv/bin/activate`

Instale as dependências e suba a aplicação:

```
pip install -r requirements.txt
flask --app app run
```

Abra http://127.0.0.1:5000 no navegador.

Na primeira vez que a aplicação sobe, o banco `app/salao.db` é criado sozinho,
já com os dados fictícios (profissionais, serviços e horários). Se o arquivo já
existir, nada é alterado.

## Zerar o banco

Para voltar o banco ao estado inicial durante os testes:

```
flask --app app iniciar-banco
```

O comando apaga todas as tabelas, cria de novo e cadastra os dados fictícios.
**Atenção: todos os agendamentos são apagados.**

Link para acessar a apresentação do trabalho, está no arquivo link_apresentacao.md dentro da pasta apresentacao.

O artigo está localizado dentro da pasta artigos
