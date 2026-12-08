# Deploy Databricks: dev, após autorização

**Estado:** CLI 1.30.0 e schema disponíveis localmente; `bundle validate`
autenticado, deploy, execução do Job, inicialização e saúde do App pendentes.
Não há configuração de produção nem deploy remoto nesta entrega.

## Pré-requisitos e responsabilidades

A equipe proprietária do workspace deve aprovar workspace dev isolado,
Databricks Apps, serverless para Python Job (environment version 2), acesso
às dependências Python e permissões efetivas. Se serverless não estiver
disponível, a equipe deve aprovar e validar outra configuração de compute
antes de alterar o Bundle; não há fallback externo. A pessoa responsável pelo
produto coordena contrato, revisão e evidências; a equipe de plataforma
concede e revoga permissões e credenciais. O Bundle não cria rede, conta,
identidades, alertas ou especialistas.

| Operação | Identidade / permissão a definir por ambiente |
| --- | --- |
| Deploy e rollback | Service principal de deploy autorizado a gerenciar apenas recursos próprios e gravar no caminho de workspace; separado da execução quando aplicável. |
| App frontend | Identidade própria atribuída ao App, permissões mínimas aos recursos usados; pessoas autenticadas e autorizadas individualmente. |
| Job / processamento | Identidade de execução de serviço autorizada ao compute e aos recursos próprios; verificar identidade efetiva do run. |
| Webhook futuro | Identidade do emissor e receptor, rede e autenticação verificadas com a equipe; não presumir compatibilidade OAuth. |
| Modelo / especialistas futuros | Identidade de execução autorizada aos endpoints e agentes acordados, com limites e permissões mínimos. |
| Dados / observabilidade futuros | Identidade autorizada ao storage e Unity Catalog necessários; acesso e retenção auditáveis. |
| API / MCP e integrações futuras | Identidades de serviço autorizadas por operação e direção; chamadas externas usam credenciais aprovadas e escopo mínimo. |
| Aprovação humana futura | Pessoa autenticada e autorizada; auditar pessoa e serviço executor separadamente. |

Para cada ambiente registre responsáveis, IDs e permissões efetivas fora do
Git. Valide o principal de cada App e não suponha um único principal para tudo.
Use federação OIDC ou OAuth M2M com credenciais de serviço gerenciadas
conforme suporte e política corporativa. Plataforma define concessão, rotação,
revogação, armazenamento seguro e recuperação das credenciais; nunca registre
segredos em Bundle, repositório, logs ou prompts.

## Código e validação

Use Databricks CLI **1.30.0** (também fixada no Bundle e CI). O perfil
`blueprint-dev` fornece o host do target; não há host fictício no YAML.
Git é a fonte de verdade; o Bundle sincroniza arquivos de workspace, com
`source_code_path` na raiz para fornecer `app.yaml`, `requirements.txt` e
`src/`. O App propõe `PYTHONPATH=src`; o smoke não importa o core. A spec 003
deve validar disponibilização/import do core nos Apps e Jobs que o usam, o
diretório de execução, porta atribuída, dependências e inicialização reais antes de considerá-los
funcionais. O runtime remoto e acesso às dependências ainda não foram testados.
O lock uv cobre desenvolvimento local; o App usa `requirements.txt` e sua
resolução transitiva é responsabilidade do runtime, a validar. Nunca
sincronize dados ou credenciais; inspecione os arquivos locais e exclusões
antes de cada deploy. Git Folders são opcionais para desenvolvimento, não
uma segunda origem de deploy.

Exemplo **interativo**, somente após autorização; use o mesmo workspace para
o perfil e target. Substitua o placeholder pelo host real, sem versioná-lo:

```bash
databricks auth login --host https://<host-do-workspace> --profile blueprint-dev
databricks bundle validate -t dev --profile blueprint-dev
databricks bundle deploy -t dev --profile blueprint-dev
databricks bundle run -t dev --profile blueprint-dev smoke
databricks bundle run -t dev --profile blueprint-dev frontend
```

Após `bundle run frontend`, aguarde saúde, verifique serviço e revisão; deploy
de recursos não inicia necessariamente a nova versão do App. Registre revisão,
resultado de validação, ID do run e saúde. A operação automatizada requer
autenticação de serviço aprovada e validada separadamente; login pessoal não
é requisito operacional.

## Recuperação e CI/CD futuro

Na spec 004, usar GitHub Environments e OIDC com service principals, menor
privilégio, aprovação aplicável e deploy serializado por ambiente. Implantar
somente revisões verificadas, registrar revisão, iniciar/atualizar Apps via
Bundle e fazer smoke após saúde. Ensaiar reimplantação da última revisão válida
e registrar resultado; recuperação de dados é procedimento separado de
rollback de código. Não há promoção automática a produção nesta fundação.

Referências: [Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks),
[recursos](https://docs.databricks.com/aws/en/dev-tools/bundles/resources#apps),
[runtime de Apps](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/system-env),
[autorização Apps](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/auth),
[OAuth M2M](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m),
[payload SQL Alerts](https://docs.databricks.com/aws/en/sql/user/alerts/webhook-payload),
[destinos de notificação](https://docs.databricks.com/aws/en/admin/workspace-settings/notification-destinations),
[GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github) e
[CI/CD Apps](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/cicd-github-actions).
