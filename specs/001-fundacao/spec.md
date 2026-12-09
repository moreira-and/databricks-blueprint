# Spec 001 — Fundação

## Clarifications

### Session 2026-12-09

- Q: Esta spec deve transformar o repositório em um blueprint reutilizável para
  outros projetos Databricks, ou continuar descrevendo apenas a fundação deste
  produto específico? → A: Blueprint reutilizável para repositórios com
  Databricks Asset Bundles.
- Q: Como a divisão de resources deve ser definida no blueprint para que cada
  recurso tenha responsabilidade clara? → A: Diretório por tipo de recurso e
  um arquivo por recurso coeso.
- Q: Qual nível de adoção de pipelines declarativos, CDC e otimizações deve ser
  exigido em desenvolvimento? → A: Exigir para workloads incrementais; batch
  pontual precisa justificar a exceção.
- Q: Quais controles mínimos devem permitir o avanço para produção? → A:
  Targets separados, mesmo artefato, validação automática e aprovação explícita.
- Q: Como alertas, agentes, apps, dashboards e pages devem ser tratados? → A:
  Declaração via Bundle quando suportado, com exemplos reutilizáveis mínimos.

## Resultado e limites

Estabelecer uma fundação reproduzível, segura e reutilizável para repositórios
baseados em Databricks Asset Bundles. A fundação inclui Spec Kit e constituição,
projeto Python com uv, core independente, frontend Streamlit mínimo, testes, CI
sem credenciais, documentação e Bundle dev com App e Job smoke.

A entrega usa somente dados fictícios e não implementa deploy remoto, ingestão,
detecção, webhook, tickets, telas de negócio, chat, API, MCP, agentes ou ações.
Recursos operacionais avançados entram como convenções e exemplos mínimos, não
como versões produtivas.

## Cenários de uso e testes

### US1 — Reutilizar a fundação (P1)

Uma equipe pode copiar o blueprint para outro repositório sem carregar regras ou
nomes específicos deste produto.

**Teste independente**: substituir os identificadores do domínio e executar os
checks sem credenciais Databricks.

**Cenários**:

1. Dado um checkout limpo, quando a equipe instala o lock, então a página e os
   checks locais executam sem acesso ao Databricks.
2. Dado um repositório adotante, quando os nomes do produto são parametrizados,
   então nenhuma referência ao domínio original impede reutilização.

### US2 — Acrescentar um recurso sem ambiguidade (P1)

Uma pessoa desenvolvedora encontra a pasta adequada, entende a finalidade do
recurso e adiciona sua definição seguindo o padrão.

**Cenários**:

1. Dado um novo resource suportado, quando ele é adicionado, então fica isolado
   por tipo, com finalidade, dependências, ownership e permissões identificáveis.
2. Dado um resource não suportado declarativamente, quando sua ausência no
   Bundle é reconhecida, então o procedimento manual é documentado como exceção.

### US3 — Promover sem drift (P1)

Uma equipe valida o mesmo artefato e o promove entre desenvolvimento,
homologação e produção com gates e evidência.

**Cenários**:

1. Dado um artefato validado, quando ele é promovido entre targets, então sua
   configuração permanece declarativa e rastreável.
2. Dado um deploy de produção, quando os checks falham ou falta aprovação, então
   a promoção é bloqueada.
3. Dada uma implantação com falha, quando ocorre rollback, então existe um
   procedimento documentado para retornar a uma versão conhecida.

### Casos limite

- Resources órfãos ou duplicados devem ser rejeitados pela validação.
- Secrets, identificadores sensíveis ou permissões excessivas bloqueiam a entrega.
- Exceções batch ou imperativas exigem justificativa e critério de revisão.
- Recursos sem suporte declarativo devem permanecer identificados como exceção.
- Arquivos fora do padrão de inclusão não podem ficar silenciosamente ignorados.

## Requisitos

### Requisitos funcionais

- **FR-001**: A fundação DEVE executar instalação, página e checks locais sem
  credenciais Databricks.
- **FR-002**: O core DEVE permanecer independente das camadas de entrada e do
  SDK Databricks.
- **FR-003**: Resources DEVEM ser incluídos recursivamente e separados por tipo,
  como `apps`, `jobs`, `pipelines`, `alerts` e `dashboards`.
- **FR-004**: Cada arquivo DEVE declarar um resource coeso ou conjunto
  inseparável, com finalidade, dependências, ownership e permissões claros.
- **FR-005**: Naming, tags mínimas e convenções de parâmetros DEVEM ser definidos
  e aplicados de modo agnóstico ao domínio.
- **FR-006**: Apps, jobs, pipelines, alertas, agentes, dashboards e pages DEVEM
  ser gerenciados pelo Bundle quando suportados; exceções DEVEM ser documentadas.
- **FR-007**: Workloads incrementais DEVEM usar pipeline declarativo e CDC desde
  o desenvolvimento, com qualidade, chaves de mudança, ordenação,
  idempotência, reprocessamento e otimizações.
- **FR-008**: Processamentos batch ou imperativos DEVEM justificar a exceção e
  declarar quando ela será revista ou removida.
- **FR-009**: O Bundle DEVE oferecer targets isolados para desenvolvimento,
  homologação e produção, sem nomes corporativos hardcoded.
- **FR-010**: A promoção DEVE reutilizar o mesmo artefato validado entre targets.
- **FR-011**: Produção DEVE exigir validações anteriores, aprovação explícita,
  evidência de implantação e rollback documentado.
- **FR-012**: Deploy e execução DEVEM usar identidades distintas quando
  aplicável, com menor privilégio; tokens e secrets não podem existir no Git.
- **FR-013**: A fundação DEVE definir padrões de tags, ownership, correlação de
  execuções, alertas de falha e métricas mínimas de qualidade, frescor e custo.
- **FR-014**: CI em pull request DEVE validar configuração, testes, secrets,
  permissões, formatação e ausência de resources inválidos ou órfãos.
- **FR-015**: A documentação DEVE incluir quickstart, matriz de targets, guia de
  resources, deploy, rollback, troubleshooting e catálogo de capacidades.
- **FR-016**: Compatibilidade mínima do Databricks CLI, Python e runtime DEVE ser
  declarada, com processo de upgrade e changelog.
- **FR-017**: Dados DEVEM seguir convenções declaradas para catálogos, schemas,
  camadas, retenção, reprocessamento e evolução de schema.

### Entidades principais

- **Resource**: capacidade declarada, seu tipo, finalidade, dependências,
  ownership, tags, permissões e suporte por ambiente.
- **Target**: ambiente isolado e parametrizado para validação ou implantação.
- **Artefato**: versão imutável promovida entre targets após validação.
- **Exceção**: capability, decisão ou recurso fora do padrão, com justificativa,
  owner, validade e critério de revisão.

## Critérios de sucesso

- **SC-001**: 100% dos checks locais executam em checkout limpo sem credenciais.
- **SC-002**: 100% dos arquivos de resource abaixo da pasta `resources/` são
  descobertos pelo Bundle.
- **SC-003**: 100% dos resources entregues possuem finalidade, tipo, owner e
  permissões verificáveis.
- **SC-004**: Todas as configurações declaradas passam validação de schema sem
  credenciais; cada target também passa validação autenticada quando suas
  credenciais correspondentes estão disponíveis.
- **SC-005**: Nenhum secret ou identificador sensível é encontrado pelo CI.
- **SC-006**: Toda mudança de produção informa artefato, aprovação, resultado e
  procedimento de rollback.
- **SC-007**: Seguindo somente o guia e um exemplo mínimo, uma equipe adiciona
  um resource suportado, executa os checks e não precisa alterar convenções
  existentes.
- **SC-008**: Toda exceção à fundação tem justificativa, owner e critério de
  revisão antes de ser aceita.

## Assumptions

- A plataforma evolui e nem todo recurso futuro oferece suporte declarativo.
- O blueprint define padrões e exemplos; cada repositório adapta workspaces,
  catálogos e grupos externos por variáveis de ambiente.
- Execução e verificação remota continuam pendentes nesta spec de fundação.
- Contratos de negócio específicos continuam sendo definidos em specs futuras.
