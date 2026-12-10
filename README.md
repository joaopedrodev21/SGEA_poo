# Sistema de Gestão de Evento Acadêmico

## Disciplina
**Programação Orientada a Objetos (POO)** — IFRN

## Integrantes do Grupo
- João Pedro Barbosa da Silva
- Guilherme Fernandes Morais
- Nicolas Fernandes Luiz

## Descrição
Sistema para gestão de eventos acadêmicos (conferências, simpósios), incluindo:
- Cadastro de eventos e atividades (palestras, minicursos, oficinas)
- Gestão de participantes (autores, ouvintes, avaliadores)
- Submissão e avaliação de trabalhos acadêmicos
- Controle de inscrições e emissão de certificados
- Áreas temáticas e status de trabalhos

## Diagrama UML
O diagrama de classes está em `docs/uml/diagram-fixed.svg`.

## Estrutura de Pastas
```
dominio/          # Classes do domínio (Python puro)
tests/            # Testes unitários (unittest)
docs/             # Documentação, proposta e planejamento
docs/uml/         # Diagrama de classes
app.py            # Aplicação web (Flask)
```

## Tecnologias
- Python 3.9+
- Domínio (`dominio/`) apenas com a biblioteca padrão
- Flask para a camada web (`requirements.txt`)

## Como Executar
1. Clone o repositório
2. Instale as dependências: `pip install -r requirements.txt`
3. Rode a aplicação: `python app.py`
4. Rode os testes: `python -m unittest`

### Chave secreta
O Flask assina o cookie de sessão com a variável de ambiente `SGEA_SECRET_KEY`. Sem ela, uma chave aleatória é gerada a cada vez que o servidor inicia, e todos precisam entrar de novo depois de um reinício.

```bash
SGEA_SECRET_KEY=uma-chave-longa-e-aleatoria python app.py
```

Para gerar uma chave: `python -c "import secrets; print(secrets.token_hex(32))"`. Nunca coloque a chave no código nem no repositório.

## Próximos Passos
- Implementar as classes definidas no diagrama UML
- Desenvolver o sistema completo com menu interativo
- Gerar certificados e relatórios
