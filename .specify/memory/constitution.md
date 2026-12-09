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
8. **Blueprint reutilizável e agnóstico ao domínio.** Estrutura, contratos de
   pasta, checks e documentação devem poder ser reutilizados por qualquer
   repositório que utilize Databricks Asset Bundles. Dependências específicas
   do produto ficam isoladas de convenções compartilhadas.
9. **Recursos declarativos, explícitos e coesos.** Bundle é a fonte da verdade
   para apps, jobs, pipelines, alertas, dashboards, pages, agentes e demais
   recursos suportados. Resources são separados por tipo e cada arquivo possui
   uma finalidade identificável, dependências, ownership e permissões claras.
   Configuração manual é exceção documentada.
10. **Dados incrementais prontos para produção.** Pipelines incrementais usam
    processamento declarativo e CDC desde o desenvolvimento, com chaves de
    mudança, ordenação, expectativas de qualidade, idempotência,
    reprocessamento e otimizações adequadas ao perfil dos dados. Exceções batch
    ou imperativas exigem justificativa e critério de revisão.
11. **Promoção segura e reproduzível.** Targets de desenvolvimento,
    homologação e produção ficam declarados e isolados. O mesmo artefato
    validado é promovido entre ambientes; testes, validação do Bundle, políticas
    de segurança e verificações de permissões precedem o deploy. Produção exige
    aprovação, evidência de implantação e rollback documentado.

## Governança

Toda spec e PR devem demonstrar conformidade com estes princípios. Alterações
à constituição exigem revisão, justificativa e atualização das specs afetadas.

**Versão**: 1.1.0 | **Ratificada**: 2026-12-08 | **Alterada**: 2026-12-09
