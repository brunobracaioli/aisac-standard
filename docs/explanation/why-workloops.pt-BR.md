# Por que workloops

> Um ensaio sobre a ideia por trás do [AISAC](../../README.md): trabalho
> recorrente como código. Se você levar só uma coisa daqui, leve esta — **um
> workflow termina; um workloop gira.**

## O humano é o loop

Repare em como "automação" costuma funcionar. Você monta um workflow: ele
começa, roda alguns passos, e para. Aí um humano decide rodar de novo. E de
novo. A checagem, a lembrança, o re-disparo, o "será que funcionou desta vez?" —
tudo isso continua com a pessoa. O workflow automatizou os *passos*. Não
automatizou o *loop*. O humano ainda é o loop.

Tudo bem para trabalho pontual. É um desastre silencioso para tudo que se
repete. A maior parte do trabalho de valor se repete: o relatório semanal, a
triagem de dependências, o incidente que vira correção, a campanha de anúncios
que precisa de reajuste, o conteúdo que precisa sair. Rode cada um como workflow
e você se inscreveu para ser o batimento cardíaco dele para sempre.

## Um workloop gira

Um **workloop** é a inversão. É trabalho recorrente expresso como um artefato
declarativo e versionado que uma máquina executa uma iteração por vez. Ele se
dispara sozinho, decide se há algo que valha a pena fazer, planeja, faz, valida o
resultado contra gates, registra o que aprendeu, e volta a girar. O trabalho
deixa de ser algo que você *faz* e passa a ser algo que *roda*.

Cada volta segue a mesma forma fixa — o loop de controle
[MAPE-K](https://en.wikipedia.org/wiki/Autonomic_computing) da computação
autonômica: **Monitor → Analyze → Plan → Execute → Validate → Learn → Report.**
A estrutura do turno é fixa. O conteúdo do turno é decidido na hora, a cada
turno, por qualquer inteligência que o esteja conduzindo. Essa combinação —
moldura rígida, interior livre — é o truque inteiro.

## Por que precisa ser *código*

Autonomia sem auditabilidade é só risco. No instante em que uma máquina pode agir
sozinha, três perguntas ficam afiadas: o que ela pode fazer, como você sabe o que
ela fez, e como você a para. Um workloop responde às três sendo um arquivo num
repositório.

Todo workloop declara, em texto puro sob controle de versão: seu **dono**, seu
**trigger**, seu **objetivo**, sua **condição de sucesso**, seu **nível de
autonomia**, seu **orçamento**, seus **gates**, sua **memória** e suas regras de
**escalação**. Se não está no repo, não existe — nenhum loop é improvisado em
tempo de execução. Você revisa um workloop como revisa código, porque ele *é*
código. Você faz diff. Você o gateia no CI. Você faz rollback.

E "pronto" nunca é vibe. O sucesso de um workloop é um **gate**: um comando que
sai verde. Uma checagem feita com uma ferramenta é evidência; uma checagem feita
sem ferramenta é opinião. Vermelho para o loop. Essa única regra é o que torna
trabalho autônomo confiável — a máquina não pode *acreditar* que teve sucesso,
ela tem que *provar*.

## Autonomia é um dial, não um interruptor

Você não entrega as chaves para um loop novo. Todo workloop nasce supervisionado
e conquista sua subida por uma escada:

- **L0 — Supervisionado**: um humano aprova cada passo.
- **L1 — PR-gated**: o loop roda de forma totalmente autônoma, mas toda mudança
  vira um pull request que um humano faz merge.
- **L2 — Auto-merge no verde**: ele mesmo faz merge quando os gates passam; o
  dono audita o journal.
- **L3 — Só relatório**: roda numa agenda e reporta; o dono lê e intervém nas
  escalações.

A promoção na escada é ela mesma uma mudança revisada, justificada por evidência
— um journal de runs mostrando runs limpos consecutivos, não um bom
pressentimento. Rebaixar é sempre permitido: uma surpresa já é motivo suficiente
para descer um nível. Autonomia que você consegue baixar é autonomia que você
pode se dar ao luxo de subir.

## O workflow não morreu — ganhou um emprego

Nada disso mata workflows. Waves, orquestração paralela, times de agentes — essas
são exatamente as ferramentas certas para *executar* um lote de trabalho. Num
workloop elas vivem dentro da fase Execute. O workflow é o músculo; o workloop é
o batimento que decide que o músculo deve se mover, confere o resultado, e volta
amanhã.

## Experimente o formato, de graça

O formato workloop é um padrão aberto. O validador que checa um `loop.md` contra
o schema é MIT-licenciado e instalável:

```bash
pip install aisac-validate
aisac-validate loops/
```

ou uma linha no CI:

```yaml
- uses: brunobracaioli/aisac-standard@v1
  with:
    path: loops/
```

Leia o [schema](../reference/workloop-schema.md), copie o
[loop de exemplo](../../examples/loops/hello-workloop/loop.md), e descreva seu
primeiro pedaço de trabalho recorrente como algo que roda em vez de algo que você
faz. É aí que começa uma empresa que se opera sozinha — um loop de cada vez.

---

*Also available [in English](why-workloops.md).*
