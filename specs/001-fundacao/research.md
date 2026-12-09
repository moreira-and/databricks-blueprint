# Research: Fundação reutilizável

## Resource discovery

**Decision**: usar inclusão recursiva `resources/**/*.yml`.
**Rationale**: diretórios por tipo podem crescer sem alterar o manifesto raiz.
**Alternatives considered**: listar cada subdiretório explicitamente; rejeitado
porque cada novo tipo exigiria alteração adicional e possibilidade de omissão.

## Promotion model

**Decision**: validar um único artefato e promovê-lo entre `dev`, `staging` e
`prod`.
**Rationale**: reduz drift e preserva evidência entre ambientes.
**Alternatives considered**: rebuild por target; rejeitado porque permite que
o artefato implantado difira do artefato validado.

## Local validation

**Decision**: combinar testes Python, validação do manifesto e scans de
conformidade sem autenticação.
**Rationale**: torna a fundação executável em checkout limpo e mantém o feedback
rápido.
**Alternatives considered**: depender de workspace dev; rejeitado pelo requisito
de CI sem credenciais e pelo escopo sem deploy remoto.

## Bundle authentication fields

**Decision**: manter `workspace.host` e `workspace.profile` literais nos targets
e parametrizar catalog, schema, grupo e identities como variáveis de resource.
**Rationale**: o Databricks CLI 1.30 resolve autenticação antes de interpolar
variáveis de Bundle; referências variáveis nesses campos são tratadas
literalmente e quebram a resolução do perfil.
**Alternatives considered**: parametrizar host e profile; rejeitado para a
versão fixada porque o CLI não os resolve nessa ordem.

## Deployment and execution identities

**Decision**: modelar deploy e execução como principais diferentes em produção.
Development pode usar o usuário autenticado com exceção documentada quando uma
separação não for aplicável à fundação local.
**Rationale**: reduz privilégio e blast radius sem transformar validação local
em implantação produtiva.
**Alternatives considered**: usar sempre o usuário autenticado; rejeitado por
não atender à promoção segura e ao menor privilégio.

## Incremental data guidance

**Decision**: exigir CDC, expectativas de qualidade, idempotência e
reprocessamento apenas como padrão para workloads incrementais; casos batch
justificam exceção.
**Rationale**: promove produção segura sem impor um modelo de processamento a
casos pontuais.
**Alternatives considered**: CDC universal; rejeitado por workloads sem
alterações incrementais ou sem origem CDC.

## Unsupported resources

**Decision**: fornecer exemplo somente quando a plataforma suportar resource
declarativo; registrar os demais como exceções operacionais.
**Rationale**: evita inventar abstrações ou APIs locais que mascarariam
capabilidades reais da plataforma.
**Alternatives considered**: provisionamento por scripts customizados; rejeitado
para a fundação por criar drift e duplicar o papel do Bundle.
