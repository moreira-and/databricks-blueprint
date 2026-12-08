# Roteiro de specs

O roteiro é ordem de entrega, não obrigação sobre os IDs atribuídos pelo
Spec Kit. Cada incremento tem branch própria, spec, esclarecimentos, plano,
tarefas, análise, implementação, evidência e PR revisado.

## 001 — Fundação
**O quê:** Spec Kit, constituição, projeto uv com `src/core` e `src/frontend`,
página mínima Streamlit, pytest, docs, CI sem workspace e Bundle dev com App e
smoke Job. **Por quê:** estabelecer limites e entrega sem dados, agentes ou
acesso Databricks. **Evidência:** checkout limpo roda App e checks; Bundle inclui
App; deploy, inicialização e verificação remota permanecem pendentes.

## 002 — Fundação visual
**O quê:** navegação, lista e detalhe de alertas e tickets, investigação e
aprovações simuladas em Streamlit com dados fictícios e chat simulado.
**Por quê:** validar jornada antes de integrações reais. **Evidência:**
navegação, troca de mensagens e estados simulados funcionam sem Databricks;
UI identifica simulação e não promete persistência ou ações.

## 003 — Recebimento de alertas
**O quê:** criar `src/api` e App no Bundle para webhook de SQL Alert de teste
da equipe em dev; acordar payload, estados, identidade, autenticação, rede,
permissões, reentregas e logs. Persistir recebimento antes da confirmação,
processar assincronamente, exibir no App, sem criar regras ou alertas da equipe;
validar core nos componentes próprios. **Por quê:** comprovar entrada e deploy
antes da triagem. **Evidência:** API e frontend implantados e saudáveis via
Bundle; notificação autorizada chega sem conta pessoal e é exibida com eventos
correlacionados; identidade sem permissão negada, reentregas não duplicam e
falhas são visíveis; compatibilidade OAuth e rede validadas no workspace.

## 004 — CI/CD e homologação
**O quê:** automatizar validação, deploy e smoke em ambiente aprovado com OIDC;
documentar permissões, promoção e rollback. **Por quê:** reproduzir fluxo
comprovado sem depender da máquina pessoal. **Evidência:** revisão aprovada
chega à homologação, é identificável e recuperação é ensaiada.

## 005 — Triagem e tickets
**O quê:** para cada alerta recebido chamar LLM de baixo custo no Databricks
com identidade de serviço; validar decisão e justificativa, criar ticket
persistente automaticamente quando indicado, vincular disparos ao ticket
aberto, registrar negativas, repetir falhas/inconclusivas e sinalizar se
persistirem. Definir limites de tentativas, custo, tokens, concorrência e
armazenamento. **Por quê:** filtrar alertas sem invocar especialistas em
todos os casos. **Evidência:** abertura cria ticket visível sem conta pessoal;
negativa consultável; reentregas e disparos ligados ao ticket aberto não
duplicam; falhas persistentes são sinalizadas, nunca tratadas como negativa.

## 006 — Investigação por especialistas
**O quê:** iniciar investigação após criar ticket usando agentes existentes
com identidade autorizada; persistir estados, impactos e recomendações.
Conectar chat quando autorizado com histórico persistente; `st.session_state`
apenas temporário. Correlacionar logs e traces disponíveis. **Por quê:**
investigação rastreável sem recriar agentes ou alterar detecção. **Evidência:**
ticket dispara investigação sem conta pessoal; resultados e histórico
autorizado sobrevivem ao reload; falha é visível, não perde ticket e permite
recuperar sem duplicar investigação.

## 007 — Política e aprovação humana
**O quê:** versionar política de ações e requisitos de aprovação; apresentar
solicitações com autenticação individual, autorização, decisão e auditoria.
Antes da política nenhuma ação externa executa. **Por quê:** supervisão
conforme risco e separação entre recomendação e autorização. **Evidência:**
aprovação/rejeição identificam pessoa, são persistentes e auditáveis;
usuário sem permissão não decide; ação que exige aprovação não é autorizada
antes dela.

## 008 — Execução por tools
**O quê:** executar ações permitidas por integração externa com aprovação
quando aplicável, identidade restrita, idempotência e registro de resultado e
erros. **Por quê:** conectar decisão controlada ao sistema externo sem delegar
autorização ao agente. **Evidência:** em sandbox, ação bloqueada ou sem
aprovação exigida não executa; reenvio não duplica e resultado é auditável.

## 009 — Tickets por HTTP
**O quê:** acrescentar à `src/api` endpoint com OpenAPI para criar ticket
persistente, autenticação M2M, autorização por operação e idempotência;
tickets externos também iniciam investigação. **Por quê:** permitir outros
sistemas sem interface Streamlit ou ingestão de transações. **Evidência:**
cliente autorizado cria ticket e inicia investigação; repetição não duplica;
cliente sem permissão é negado.

## 010 — MCP de entrada e de saída
**O quê:** specs independentes para App `src/mcp` no Bundle, expondo consulta
autorizada ao especialista para agentes externos, e consumo por porta no core
de MCP remoto aprovado para consulta sem efeitos. Validar runtime, transporte,
identidade e rede em cada direção. **Por quê:** integrações diferentes reduzem
risco quando entregues separadamente. **Evidência:** App MCP implantado e
saudável; chamada autorizada chega ao especialista e outra consulta agente
externo; acessos indevidos negados e correlação em ambos os fluxos.

As specs devem definir com a equipe contrato e autenticação do webhook,
invocação e permissões dos especialistas, critérios de triagem, falhas,
orçamento e modelo autorizado, armazenamento e retenção, política de ações,
perfis de aprovação e observabilidade disponível. Comparar opções Databricks
aprovadas para escritas concorrentes, idempotência, recuperação e auditoria;
não acrescentar recursos externos ao produto nem presumir que logs substituam
a trilha de decisões. Definir ocorrência, concorrência, novo disparo após
encerramento e limites, intervalos e destino da sinalização de falhas.
