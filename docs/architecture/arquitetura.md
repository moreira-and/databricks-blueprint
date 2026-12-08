# Arquitetura

## Atual

```text
Desenvolvedor → Streamlit local (página mínima)
Bundle dev → App frontend declarado + Job smoke sob demanda (não implantados)
```

O Job imprime uma mensagem e não lê nem grava dados. O `core` é um pacote
independente das camadas de entrada; ainda não contém regras de negócio.

## Alvo proposto, não implementado

```text
Equipe: ingestão → detecção → SQL Alert existente → webhook autenticado
Produto Databricks: App API → persistir recebimento → processamento assíncrono
 → LLM de triagem → decisão registrada → ticket quando indicado
 → especialistas existentes da equipe → impactos/recomendações → App Streamlit
 → política → aprovação individual quando exigida → execução autorizada
Eventos, decisões e falhas → trilha do produto + logs/traces disponíveis
```

Recursos de runtime e dados do produto devem ser Databricks, sujeitos a
disponibilidade e autorização; alertas e especialistas são externos ao Bundle,
mas mantidos pela equipe no Databricks. Sistemas externos integrados não são
infraestrutura gerenciada pelo produto. Futuramente: HTTP de entrada para
tickets, App MCP de entrada para consultar especialista e porta MCP de saída
para consultar agente externo; tools de ação são outra integração, sujeita à
política. Nenhuma está implementada ou presumida disponível.

Cada ocorrência deve ser identificada conforme contrato; reentregas são
idempotentes e novos disparos se vinculam ao ticket aberto. A spec definirá
concorrência e novo disparo após encerramento. Decisões negativas ficam
consultáveis sem revisão humana obrigatória, com risco de falsos negativos.
Falhas, respostas inválidas e inconclusivas devem gerar tentativas automáticas
e sinalização persistente, nunca uma negativa implícita; limites, intervalos
e destino da sinalização ainda serão acordados.

Registros devem correlacionar alerta, triagem, ticket, investigação, aprovação
e ação, preservando justificativas estruturadas e resultados disponibilizados.
Traces e logs acessíveis complementam, mas não substituem a trilha do produto;
não se presume acesso ao raciocínio interno completo dos modelos. Retenção,
acesso e proteção de dados seguem regras corporativas a definir.
