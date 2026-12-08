# Visão do produto

O produto pretende ajudar analistas a triar alertas existentes e acompanhar
investigações e decisões, sem controlar a detecção que os originou. A equipe
mantém ingestões, regras, SQL Alerts e agentes especialistas no workspace;
o produto recebe notificações, preserva a origem e controla apenas recursos
e resultados próprios. Não se presume acesso a tabelas de transações.

**Atores:** equipe proprietária dos alertas e especialistas; analista de
investigação; aprovador individual; identidades de serviço; e, futuramente,
sistemas e agentes externos autorizados.

**Alerta:** notificação de uma condição detectada pela equipe. **Ticket:**
registro persistente do produto para uma investigação, associado a ocorrências
de um alerta. **Investigação:** trabalho rastreável de especialistas sobre
um ticket, produzindo impactos e recomendações, não execução de ações.

Hoje existe somente uma página mínima sem dados de negócio. O fluxo acima é
proposta; dependências de workspace, contratos e permissões não foram validados.
