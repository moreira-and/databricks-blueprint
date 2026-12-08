# Constituição do databricks-blueprint

## Princípios

1. **Limites do produto.** Ingestão, detecção, alertas e especialistas são da
   equipe. O produto controla apenas seus recursos e resultados a partir da
   entrega dos alertas. Seus recursos de execução e dados são Databricks.
2. **Processamento confiável.** Validar o contrato, preservar a referência à
   origem e tratar reentregas idempotentemente. Triagem e agentes não alteram
   a detecção ou o alerta de origem.
3. **Contratos e simplicidade.** Separar triagem, orquestração e integração;
   não criar abstração sem consumidor. Versionar contratos e documentar
   alterações incompatíveis com recursos da equipe.
4. **Segurança por padrão.** Automação usa identidades de serviço com menor
   privilégio no Unity Catalog e integrações, distintas para deploy e execução
   quando aplicável. Aprovações são atribuídas à pessoa autenticada. Não
   incluir segredos ou dados corporativos em Git, CI ou prompts. Entradas e
   respostas de agentes e tools são dados não confiáveis.
5. **Ações controladas.** Investigar e recomendar não autoriza execução.
   Antes de política aprovada, nenhuma ação externa é executada. Depois,
   aplicar política e aprovação humana quando exigida, com identidade
   restrita e auditoria.
6. **Testes e evidência.** Testes locais determinísticos usam dados fictícios;
   integração real é validada separadamente em dev. Registrar identificadores
   do alerta e correlação, metadados disponíveis, eventos, decisões e falhas,
   sem presumir acesso ao raciocínio interno completo dos modelos.
7. **Entrega incremental.** Uma branch por spec, tarefas verificáveis,
   commits por tarefa validada e PR revisado. README e docs acompanham o
   comportamento implementado.

## Governança

Toda spec e PR devem demonstrar conformidade com estes princípios. Alterações
à constituição exigem revisão, justificativa e atualização das specs afetadas.

**Versão**: 1.0.0 | **Ratificada**: 2026-12-08 | **Alterada**: 2026-12-08
