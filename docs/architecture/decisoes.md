# Decisões e pendências

- Streamlit permite verificar uma página local mínima sem Node ou serviço HTTP
  próprio. Não há API nesta fundação; o webhook exige uma spec própria.
- Reutilizar alertas e especialistas da equipe evita assumir controle sobre
  recursos compartilhados. Seus contratos e permissões ainda precisam de acordo.
- O Job serverless de smoke exercita o caminho de deploy e execução do produto,
  sem fontes, tabelas, agenda ou detecção. Requer compute serverless autorizado.
- O webhook SQL Alert é planejado, não validado: payload, estados, autenticação,
  rede, reentregas e persistência anterior à confirmação permanecem pendentes.
- Permissões e invocação dos especialistas, latência, modelo, orçamento e
  limites da triagem, armazenamento, retenção, política de ações e acesso a
  traces precisam de validação. Comparar opções Databricks aprovadas para
  concorrência, idempotência, recuperação e auditoria antes de escolher storage.
- Nenhuma capacidade indisponível será substituída por infraestrutura externa
  presumida. Identidades individuais e de serviço devem ser verificadas
  separadamente, inclusive a identidade atribuída ao App.
