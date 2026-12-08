# Plano de tarefas — implementação do diagrama UML

Referência: [`uml/diagram-fixed.svg`](./uml/diagram-fixed.svg)

As tarefas estão divididas por responsabilidade. As classes devem manter os nomes, atributos, métodos, associações e restrições indicados no diagrama. Como o código ainda está sendo estruturado, cada integrante deve implementar e testar suas classes antes da integração.

## João Pedro Barbosa da Silva

**Responsabilidade: `Participante` e certificados**

- [x] Completar `Participante` em `dominio/participante.py`, mantendo a associação com `Papel` por composição/coleção, sem herdar de `Papel`.
- [x] Implementar `adicionar_papel` e `emitir_certificados`, alinhando as assinaturas com o contrato de `Papel` definido por Nicolas.
- [x] Aplicar a restrição do diagrama: um participante não pode ter dois papéis do mesmo tipo.
- [x] Alinhar os tipos dos atributos de `Participante` com o diagrama, incluindo `cpf: str`.
- [x] Completar `Certificado` e suas subclasses em `dominio/certificado.py`: `CertificadoTrabalho`, `CertificadoParticipacao` e `CertificadoAvaliacao`.
- [x] Garantir que as subclasses inicializem os atributos comuns da classe base e implementem `gerar_texto`.
- [x] Manter a associação indicada no UML: cada certificado pertence a um participante; um participante pode receber vários certificados.
- [x] Criar testes para papéis duplicados, associação de certificados, inicialização dos certificados e texto gerado.

## Guilherme Fernandes Morais

**Responsabilidade: eventos, atividades e inscrições**

- [x] Implementar `Evento`, incluindo `adicionar_atividade`, `receber_submissao` e `listar_atividades_disponiveis`.
- [x] Implementar a classe abstrata `Atividade` e as subclasses `Minicurso`, `Oficina` e `Palestra`.
- [ ] Implementar inscrição em atividades, verificação de elegibilidade e cálculo de vagas disponíveis. *(inscrição e vagas prontas; `verificar_elegibilidade` ainda é esqueleto e depende dos atributos de `Ouvinte`, a cargo de Nicolas)*
- [x] Implementar `Inscricao`, incluindo registro de presença e validação de frequência.
- [x] Aplicar as restrições do diagrama: não exceder `vagas_totais` e não permitir mais de uma inscrição por ouvinte na mesma atividade.
- [ ] Criar testes para disponibilidade, lotação, elegibilidade, inscrição duplicada e frequência. *(falta apenas elegibilidade, junto com a regra acima)*

## Nicolas Fernandes Luiz

**Responsabilidade: papéis, trabalhos acadêmicos e avaliação**

- [x] Completar a classe abstrata `Papel`, com `obter_tipo_participacao` e `emitir_certificados`.
- [x] Implementar `Ouvinte`, `Autor` e `Avaliador` como especializações de `Papel`, incluindo seus atributos e operações do diagrama.
- [x] Implementar `TrabalhoAcademico`, incluindo atribuição de avaliador, registro de avaliação e verificação de aprovação.
- [x] Implementar `AreaTematica` e `StatusTrabalho` com os valores definidos no diagrama.
- [x] Aplicar a restrição: um avaliador não pode avaliar um trabalho do qual seja autor.
- [x] Criar testes para tipos de participação, submissão, avaliação, mudança de status e restrição de autoria.

## Integração do grupo

- [ ] Confirmar entre João e Nicolas as assinaturas e o uso de `Papel` em `Participante.adicionar_papel`.
- [ ] Confirmar entre os três as referências cruzadas entre `Evento`, `Participante`, `Atividade`, `Inscricao`, `TrabalhoAcademico` e `Certificado`.
- [ ] Usar imports compatíveis com o pacote `dominio` e verificar que os módulos podem ser importados sem dependência circular.
- [ ] Executar os testes de cada parte e, ao final, os testes de integração das associações e restrições do diagrama.
- [ ] Revisar o resultado final comparando classes, atributos, métodos, multiplicidades e regras com o UML.

## Critério de conclusão

Uma tarefa está concluída quando a implementação corresponde ao diagrama, os casos relevantes têm testes passando e a integração com as classes relacionadas funciona. Métodos que ainda estiverem intencionalmente como esqueleto devem ser identificados como pendentes, não considerados implementação concluída.
