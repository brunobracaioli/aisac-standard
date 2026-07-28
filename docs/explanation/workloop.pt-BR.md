# O workloop — a unidade de trabalho do AISAC

> Diátaxis: explicação. Por que o workloop tem a forma que tem, e como as
> peças (definições, runner, autonomia, times, memória) se encaixam.
> A tese vive em [`manifesto-aisac.md`](../../manifesto-aisac.md); o contrato
> executável vive em [`workloop-schema.md`](../reference/workloop-schema.md);
> este documento é a ponte.
>
> _Tradução do [documento em inglês](workloop.md)._

## O problema com workflows

Um workflow é linear: começa, termina, e um humano empurra cada passo. Essa
forma é certa para trabalho pontual — e errada para tudo que se repete.
Trabalho recorrente rodado como workflow significa um humano re-disparando,
re-checando e re-lembrando para sempre: o humano é o loop.

O workloop inverte isso. Ele se dispara sozinho, planeja, executa, valida
contra gates, registra o que aprendeu, e gira de novo. O trabalho deixa de ser
algo que você *faz* e passa a ser algo que *roda* (manifesto §III).

## Taxonomia

| Conceito | Natureza | Termina? | Vive em |
|---|---|---|---|
| **Tarefa** | ad-hoc, uma sessão | sim | a sessão |
| **Workflow** | orquestração linear (waves, times de agentes) | sim | dentro da fase Execute de um loop |
| **Workloop** | definição declarativa + execução MAPE-K | não — ele gira | `loops/<nome>/` |
| **Meta-loop** | um workloop cujo produto são outros workloops | não | `loops/loop-forge/` |

O workflow não morre — ele é rebaixado. Waves, workflows paralelos e times de
agentes seguem sendo as ferramentas certas para *executar* um lote de trabalho;
o workloop é o que decide que o lote existe, valida seu resultado, e volta
amanhã. O workflow é o músculo; o workloop é o batimento cardíaco.

## Definição estática, execução dinâmica

Esta é a decisão fundadora do kernel (ADR 0002), e ela resolve a tensão
aparente entre "loops precisam ser auditáveis" e "trabalho real não pode ser
roteirizado de antemão":

- **A definição é estática.** Todo workloop existe como um artefato
  declarativo e versionado — `loops/<nome>/loop.md` — nomeando seu dono,
  trigger, objetivo, condição de sucesso, nível de autonomia, orçamento, gates,
  memória e escalação. Princípio 8 do manifesto: se não está no repositório,
  não existe. Um loop efêmero inventado no meio de uma sessão seria exatamente
  a autonomia descontrolada que o princípio 2 proíbe.
- **A execução é dinâmica.** Cada iteração segue o MAPE-K — Monitor → Analyze →
  Plan → Execute → validação → Learn — e *dentro* dessas fases a inteligência é
  livre: a fase Plan pode escrever uma spec e derivar waves (`/spec`,
  `/waves`); a fase Execute pode disparar um time de agentes ou um workflow
  paralelo. A estrutura do turno é fixa; o conteúdo do turno é decidido pelo
  loop, a cada turno.

A definição compila para invocações nativas do runtime (ADR 0003):

```
trigger: manual    →  /run-loop <nome>
trigger: interval  →  /loop <intervalo> /run-loop <nome>
trigger: schedule  →  /schedule <cron>: /run-loop <nome>
```

O trigger declara a **cadência-alvo** do loop; a escada de autonomia controla
quando essa cadência é de fato ligada. Um loop L0 sempre roda como manual,
independentemente do trigger declarado (supervisão exige o dono em sessão); L1
e acima podem ligar a rotina declarada; loops L2/L3 ativos precisam. O PR de
promoção é o momento natural de virar a chave.

Um único runner genérico (`/run-loop`) interpreta toda definição. Isso é
deliberado: a imposição do contrato — gates, orçamento, journaling, memória —
vive em um só lugar, e as definições permanecem dados puros. O meta-loop
escreve dados, nunca prompts executáveis.

## As sete fases

Todo corpo de `loop.md` define sete seções; o runner as executa em ordem, uma
vez por iteração:

1. **Monitor** — observar, com ferramentas. Que sinais este loop vigia
   (arquivos, CI, issues, métricas, uma caixa de intenções)? Evidência, não
   opinião.
2. **Analyze** — decidir se algo justifica ação neste turno. O resultado
   saudável mais barato de um loop é "nada a fazer" — turnos ociosos precisam
   custar quase nada.
3. **Plan** — decidir o que fazer. Trabalho não-trivial vai spec-driven:
   escrever ou atualizar a spec, derivar waves. Trabalho trivial planeja inline.
4. **Execute** — fazer: skills, times de agentes, workflows, worktrees. É aqui
   que os workflows vivem agora.
5. **Validate** — rodar os gates: comandos que saem verdes (nunca prompts — uma
   checagem feita com uma ferramenta é evidência; uma checagem sem ferramenta é
   opinião). Vermelho para o loop; verde pode prosseguir.
6. **Learn** — persistir em `memory/` o que a próxima iteração não pode
   redescobrir: decisões, pegadinhas, opções rejeitadas. O K do MAPE-K não é
   opcional (princípio 3).
7. **Report** — anexar a entrada do journal (`runs/`): resultado, iterações
   usadas, resultados dos gates, estimativa de custo, aprendizados. Escala para
   o dono quando as condições de `escalation.on` disparam.

## A escada de autonomia (L0–L3)

Autonomia é um gradiente, não um interruptor (princípio 4). Todo loop declara
seu nível na definição, e cada nível mapeia para mecânica concreta do Claude
Code:

| Nível | Nome | Mecânica | Papel do humano |
|---|---|---|---|
| **L0** | Supervisionado | invocação manual, aprovação em plan-mode por passo | aprova cada passo |
| **L1** | PR-gated | iteração autônoma completa; toda mutação vira um draft PR | faz merge (ou rejeita) |
| **L2** | Auto-merge no verde | faz merge automático quando os gates passam; dono notificado por run | lê notificações, audita o journal |
| **L3** | Só relatório | roda como rotina `/schedule`; dono lê relatórios periódicos | lê relatórios; age em escalações |

Regras que tornam a escada segura:

- **Todo loop novo nasce `draft` + L0.** Sem exceção — inclusive loops
  rascunhados pelo meta-loop.
- **Promoção é um PR** mudando o campo `autonomy`, justificado por evidência
  registrada: N runs bem-sucedidos consecutivos no nível atual com zero
  correções humanas, visíveis em `runs/`. Vibes não promovem loops; journals
  promovem.
- **Rebaixamento é sempre legítimo.** Qualquer regressão de gate ou surpresa é
  causa suficiente para descer um nível ou definir `status: paused`.

## Criação por promoção — como um loop nasce

Loops não são improvisados; são conquistados (princípio 1: se aconteceu duas
vezes e vai acontecer de novo, pertence a um loop):

1. **Tarefa ad-hoc** — o trabalho acontece numa sessão normal. Nada especial.
2. **Repetição detectada ou intenção declarada** — ou o dono diz "isto deveria
   ser um loop", ou o meta-loop (`loops/loop-forge/`) percebe o padrão no
   NOTES.md, no histórico do git, ou na sua caixa de intenções.
3. **Rascunho** — `/loop-new` entrevista (ou lê a intenção), rascunha
   `loops/<nome>/loop.md` a partir do template, valida contra o schema, e abre
   um PR. O rascunho é sempre `status: draft`, `autonomy: L0`.
4. **Aprovação humana** — o dono revisa e faz merge. Apenas um humano jamais
   vira `status` para `active`.
5. **A escada** — o loop conquista autonomia pelo seu journal, nível a nível.

Dinâmico na autoria, estático no artefato. O sistema cria sistemas — e cada um
deles é assinado, gated e versionado antes de girar uma única vez.

## Times dentro da fase Execute

Fases Execute complexas são compostas por equipe, não monolíticas: um **agente
gerente** (o modelo mais capaz disponível — decide, arbitra, aloca) mais
**subagentes especialistas** (modelos rápidos/baratos — executam briefs
focados). Nomes de modelos mudam; a divisão de capacidade não.

O padrão é catálogo-primeiro:

1. **Catálogo** — papéis de time reutilizáveis vivem em `.claude/agents/` (o
   kernel entrega `code-reviewer`, `test-runner`, `threat-modeler`,
   `web-researcher`).
2. **Spawn dinâmico** — quando um loop precisa de um papel que o catálogo não
   tem, a fase Execute o dispara ad hoc com um brief focado.
3. **Promoção** — um papel disparado dinamicamente que se prova repetidamente é
   promovido ao catálogo (mesma filosofia de promoção dos loops: recorrência
   conquista permanência).

## Custo, por design

Sistemas autônomos gastam sozinhos (princípio 7), então custo é parte do
contrato, não um detalhe posterior: toda definição declara limites de `budget`
(`max_iterations_per_run`, `stop_after_tries`); todo run registra sua
estimativa de custo; turnos ociosos são projetados para serem baratos (Analyze
sai cedo); `/usage`, `/goal` (sem args) e `/workflows` são os painéis ao vivo.
Um loop que não sabe dizer quanto custa é um passivo, não um ativo.

## O que o kernel deliberadamente ainda não faz

Roadmap, em ordem aproximada — cada item espera o kernel se provar:

- **Instanciação multi-empresa**: `empresa = repo instanciado do kernel` (kernel
  como template; repos-filho carregam seus próprios loops, specs e ADRs;
  atualizações do kernel fluem por merge). A economia do manifesto §VI vive
  aqui.
- **Loops de negócio sobre MCPs**: traffic-optimizer (plataformas de ads),
  pipelines de conteúdo, loops de software incident-to-PR — cada um uma
  definição `loops/<nome>/` no repo da empresa que o possui.
- **Ferramental de catálogo de times**: promoção automática de papéis
  disparados, presets setoriais de time por tipo de wave.
- **Triggers por evento e um livro-razão consolidado de custo**: veja a tabela
  de limites conhecidos no ADR 0003.

## Veja também

- [`manifesto-aisac.md`](../../manifesto-aisac.md) — a tese e os oito princípios
- [`workloop-schema.md`](../reference/workloop-schema.md) — o contrato executável
- [`workloop.md`](workloop.md) — this document, in English
