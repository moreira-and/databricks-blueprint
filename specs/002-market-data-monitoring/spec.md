# Feature Specification: Market Data Monitoring

**Feature Branch**: `002-market-data-monitoring`

**Created**: 2026-12-09

**Updated**: 2026-12-10

**Status**: Draft

**Input**: User description: "Market Data Monitoring para 10 ativos brasileiros configuráveis, indicadores de Bollinger, job agendado que executa o pipeline antes de dois alertas Databricks distintos para as bandas superior e inferior, acionamento de função de exemplo no catálogo como futura entrada de tickets, decisão por modelo e abertura controlada de tickets. Todos os recursos devem ser versionados e implantados via bundle."

## Clarifications

### Session 2026-12-10

- Q: Os indicadores e alertas devem considerar apenas candles de 5 minutos já encerrados ou também o candle ainda em formação? → A: Apenas candles encerrados; o candle em formação é ignorado nos indicadores e alertas.
- Q: Qual desvio-padrão deve ser usado para calcular as bandas sobre os 20 fechamentos? → A: Desvio-padrão populacional, com divisor 20.
- Q: Nesta feature, o aplicativo deve apenas receber e acompanhar tickets ou também permitir que agentes operem sobre eles? → A: Receber e acompanhar tickets, permitindo análise e recomendações por agentes sem alteração de estado ou execução de ações.
- Q: Como devem ser formados os candles de 4 horas quando a sessão de negociação não termina em um bloco completo de quatro candles horários? → A: Blocos ancorados na abertura da sessão, publicados somente com quatro candles de 1 hora completos; a sobra é registrada como bloco incompleto.
- Q: Como deve ser medida a magnitude do toque ou rompimento de uma banda? → A: Percentual além da banda, calculado como 100 × distância absoluta entre fechamento e banda ÷ valor absoluto da banda; zero no toque exato e indisponível se a banda for zero.
- Q: Quando um alerta é disparado, qual caminho deve chamar a função do catálogo? → A: Cada alerta envia mudanças de estado para um endpoint webhook compartilhado do aplicativo; o aplicativo encaminha cada evento elegível à função. O destino webhook deve ser provisionado sem configuração manual e integrado ao fluxo via bundle.
- Q: Você aceita uma identidade de implantação dedicada com papel de workspace admin para provisionar o webhook pelo fluxo do bundle? → A: Sim. A identidade de deploy pode ter workspace admin somente durante o provisionamento; identidades de runtime permanecem com privilégios mínimos.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Monitorar o mercado e detectar rompimentos (Priority: P1)

Como responsável por monitoramento de mercado, quero receber dados consistentes dos ativos configurados, com indicadores e rompimentos identificados, para analisar movimentos fora das bandas esperadas sem reprocessar manualmente o histórico.

**Why this priority**: A detecção confiável é o valor central da funcionalidade e sustenta todas as etapas posteriores.

**Independent Test**: Implantar os recursos via bundle em desenvolvimento e executar um ciclo do job com dados fictícios para os 10 ativos. Confirmar que o pipeline disponibiliza os indicadores antes das avaliações dos dois alertas e que cada novo toque ou rompimento chama a função de exemplo, sem duplicidade por reprocessamento e sem depender do modelo ou da abertura de tickets.

**Acceptance Scenarios**:

1. **Given** que os 10 ativos padrões estão configurados e o mercado está aberto, **When** uma execução de ingestão ocorre, **Then** os novos candles são preservados em sua versão original e disponibilizados de forma deduplicada e ordenada para análise.
2. **Given** um ativo com 20 candles consecutivos de 5 minutos, **When** o último fechamento atinge ou ultrapassa a banda superior ou inferior calculada com 3 desvios-padrão, **Then** um único evento para a banda correspondente é criado com preço, bandas, magnitude e direção.
3. **Given** um mesmo candle já processado, **When** uma nova execução o recebe novamente, **Then** nenhum novo alerta é produzido nem o registro original é sobrescrito.
4. **Given** candles de 1 hora para um ativo, **When** se solicita a janela de 4 horas, **Then** quatro candles horários consecutivos da sessão são consolidados no candle de 4 horas.
5. **Given** um alerta Databricks que mudou para o estado disparado, **When** a notificação webhook chega ao aplicativo, **Then** o aplicativo valida e registra a entrega duravelmente e o job encaminha cada evento elegível, sem duplicidade, à função de exemplo registrada no catálogo.
6. **Given** que o disparo é reentregue ou a chamada da função falha, **When** o processamento é repetido, **Then** o evento não é duplicado e o resultado ou a falha da chamada permanece rastreável.
7. **Given** a configuração de um ambiente no bundle e as identidades autorizadas, **When** o fluxo de implantação via bundle termina, **Then** job, agendamento, pipeline, dois alertas, aplicativo, função no catálogo, dependências e permissões ficam disponíveis sem configuração manual adicional de recursos.
8. **Given** os dois recursos de alerta implantados e bandas distintas, **When** o fechamento atinge a banda superior, **Then** somente o alerta da banda superior é disparado para esse evento; **When** atinge a banda inferior, **Then** somente o alerta da banda inferior é disparado para esse evento.
9. **Given** o job agendado, **When** chega o horário de execução, **Then** o pipeline é executado e, somente após seu sucesso e a disponibilização dos indicadores atualizados, os alertas superior e inferior são avaliados sobre os resultados desse ciclo.
10. **Given** uma execução do pipeline que falha, **When** o job processa o resultado, **Then** os alertas não são avaliados nessa execução e a falha fica registrada para reprocessamento.

---

### User Story 2 - Obter uma decisão explicável do modelo (Priority: P2)

Como analista de risco, quero que cada alerta seja avaliado pelo modelo com uma resposta estruturada e evidências rastreáveis, para decidir com transparência se vale a pena abrir um ticket.

**Why this priority**: A recomendação do modelo reduz o esforço de triagem, mas precisa ser segura, auditável e verificável antes de qualquer ação.

**Independent Test**: Enviar um alerta preparado para o modelo e verificar que somente uma resposta completa, válida e dentro do contrato produz uma recomendação; respostas inválidas devem ser registradas como falha sem ação externa.

**Acceptance Scenarios**:

1. **Given** um alerta elegível com contexto suficiente, **When** o modelo Haiku responde, **Then** a decisão contém `open_ticket`, `reason`, `confidence`, `risk_factors`, `evidence` e `model_version`.
2. **Given** uma resposta inválida, incompleta ou com tipos incorretos, **When** a validação ocorre, **Then** nenhuma sugestão de ticket é gerada e a falha permanece auditável.
3. **Given** uma decisão válida indicando que o ticket não deve ser aberto, **When** a triagem termina, **Then** a decisão é registrada, correlacionada ao alerta e nenhuma ação externa é executada.

---

### User Story 3 - Aprovar e abrir tickets de forma controlada (Priority: P3)

Como aprovador humano, quero revisar a recomendação do modelo e aprovar seletivamente a abertura de tickets, para que nenhuma sugestão automatizada gere efeitos externos sem política e responsabilidade identificáveis.

**Why this priority**: Protege a operação contra ações incorretas e garante prestação de contas, embora dependa da detecção e da decisão já prontas.

**Independent Test**: A partir de uma decisão válida, aprovar a abertura, repetir a mesma solicitação e comprovar que apenas um ticket foi criado, vinculado ao alerta e à identidade do aprovador.

**Acceptance Scenarios**:

1. **Given** uma decisão válida que recomenda abrir ticket, **When** um aprovador autorizado confirma a ação, **Then** o ticket é criado pelo adaptador da integração, com referência ao alerta e à decisão.
2. **Given** um ticket já criado para um alerta e uma decisão, **When** a solicitação é repetida, **Then** o ticket existente é preservado e retornado sem criar duplicata.
3. **Given** que uma decisão recomenda abrir ticket, **When** não há aprovação humana, **Then** nenhuma integração externa é acionada.
4. **Given** um ticket disponível no aplicativo, **When** um analista solicita sua análise por agentes, **Then** a análise e as recomendações são registradas com referência ao ticket, sem alteração de estado ou execução de ações pelos agentes.

### Edge Cases

- Ausência de novos candles por feriado, manutenção do provedor ou suspensão do ativo não deve gerar alerta falso.
- A ordem de chegada fora de sequência deve ser normalizada pelo horário do candle, não pelo horário de processamento.
- Correções ou substituições publicadas pelo provedor devem produzir nova versão rastreável sem alterar o registro bronze original.
- Falhas transitórias do provedor ou do modelo devem ser registradas e passíveis de reexecução idempotente, sem disparar ações externas.
- A indisponibilidade histórica de 1 minuto deve ser tratada como limitação conhecida: a coleta não pode prometer backfill além da janela fornecida pelo provedor e deve registrar essa lacuna.
- Mudanças do símbolo de um ativo, suspensões, desdobramentos e fechamentos de mercado devem ser visíveis nos metadados e evidências.
- Respostas do modelo com confiança fora do intervalo permitido, referências inexistentes ou evidências insuficientes são rejeitadas.
- Falhas após a criação de um ticket devem reconciliar a correlação existente antes de tentar nova abertura.
- Se a função de exemplo estiver indisponível, a notificação webhook falhar ou não houver permissão para executá-la, a falha deve ser registrada e permitir reprocessamento idempotente; não deve ser apresentada como sucesso nem criar ticket.
- Se a identidade de implantação não puder provisionar o destino webhook, a implantação deve falhar explicitamente; não deve deixar o recurso ausente nem exigir configuração manual como fallback.
- Se as bandas superior e inferior coincidirem, um fechamento igual a ambas deve ser tratado como evento das duas direções, sem duplicidade dentro de cada direção.
- Se uma execução agendada ainda estiver em andamento quando chegar a próxima, o job não deve iniciar uma execução concorrente que possa duplicar eventos; a ocorrência deve ser registrada.
- Uma falha na avaliação de um dos alertas deve ser registrada sem ocultar o resultado do outro e permitir reprocessamento idempotente.
- Um candle de 5 minutos ainda em formação não deve contribuir para os indicadores nem gerar alerta, mesmo que seu preço provisório toque uma banda.
- A sobra da sessão sem quatro candles horários completos deve ser registrada como bloco incompleto, sem publicar candle de `4h` nem completar o bloco com candles de outra sessão.
- Quando a banda atingida for zero, a magnitude percentual deve ser marcada como indisponível com motivo explícito, sem divisão por zero nem substituição por zero válido.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema DEVE manter exatamente 10 ativos brasileiros configurados por ambiente, inicialmente `PETR4.SA`, `VALE3.SA`, `ITUB4.SA`, `BBDC4.SA`, `B3SA3.SA`, `BBAS3.SA`, `MGLU3.SA`, `WEGE3.SA`, `RENT3.SA` e `LREN3.SA`.
- **FR-002**: O sistema DEVE validar que cada símbolo configurado usa o sufixo `.SA` e rejeitar configurações duplicadas ou inválidas antes do processamento.
- **FR-003**: O sistema DEVE permitir alteração da lista de ativos sem reescrever dados históricos já coletados.
- **FR-004**: O sistema DEVE obter candles via Yahoo Finance, por meio de `yfinance`, para as janelas `1min`, `5min`, `15min`, `1h` e `1d`.
- **FR-005**: O sistema DEVE produzir `4h` a partir de blocos ancorados na abertura da sessão, com quatro candles consecutivos e completos de `1h` da mesma sessão de negociação. Blocos incompletos DEVEM ser registrados sem publicar candle de `4h` nem usar candles de outra sessão. A agregação DEVE usar a primeira abertura, a maior máxima, a menor mínima, o último fechamento e a soma dos volumes do bloco, sem apresentar `4h` como intervalo nativo do provedor.
- **FR-006**: A representação temporal oficial dos candles DEVE usar `America/Sao_Paulo`; o registro também DEVE preservar o instante absoluto da origem quando disponível.
- **FR-007**: A camada bronze DEVE preservar de forma imutável cada extração recebida, incluindo data e hora da coleta, janela solicitada, símbolo, origem, janela histórica consultada, identificador da execução e versão do coletor.
- **FR-008**: Reprocessamentos e reentregas na bronze DEVEM criar eventos rastreáveis ou ser reconhecidos pela mesma chave de extração, sem alterar registros anteriores.
- **FR-009**: A camada silver DEVE produzir uma visão incremental, deduplicada e ordenada de candles, considerando símbolo, janela e horário do candle como identidade lógica.
- **FR-010**: O sistema DEVE preservar correções do provedor como novas versões na silver e identificar qual versão é vigente.
- **FR-011**: O sistema DEVE documentar para operadores que dados de `1min` possuem histórico limitado pelo Yahoo Finance e que a disponibilidade histórica exata pode variar conforme a política vigente do provedor.
- **FR-012**: Para cada ativo e candle encerrado de `5min`, o sistema DEVE calcular média móvel simples dos últimos 20 fechamentos, incluindo o fechamento desse candle e os 19 anteriores, após haver histórico suficiente. Candles em formação NÃO DEVEM contribuir para indicadores nem gerar alertas.
- **FR-013**: O sistema DEVE calcular bandas de Bollinger usando os mesmos 20 fechamentos de FR-012 e seu desvio-padrão populacional (divisor 20): banda superior igual à média mais 3 desvios-padrão e banda inferior igual à média menos 3 desvios-padrão.
- **FR-014**: O sistema DEVE marcar o método de cálculo, a quantidade de observações usada e a versão das regras em cada resultado.
- **FR-015**: A camada gold DEVE disponibilizar símbolo, horário, preço de referência, média móvel, banda superior, banda inferior, breakout, magnitude e direção, permitindo representar as duas direções quando ambas se aplicarem. Para cada direção de breakout, a magnitude DEVE ser o percentual além da banda correspondente: `100 × |fechamento - banda| / |banda|`, com zero no toque exato. Se a banda for zero, a magnitude DEVE ser indisponível com motivo explícito.
- **FR-016**: Um breakout DEVE ser classificado como superior quando o preço de referência for maior ou igual à banda superior e como inferior quando for menor ou igual à banda inferior. Se as bandas coincidirem e o preço for igual a ambas, as duas classificações se aplicam.
- **FR-017**: Um candle sem dados suficientes para a janela completa NÃO DEVE produzir indicador ou alerta, devendo manter essa condição identificada.
- **FR-018**: O sistema DEVE criar um evento de alerta somente para um novo rompimento que não seja repetição do mesmo estado ainda em curso para o mesmo ativo, janela e direção.
- **FR-019**: O sistema DEVE identificar um alerta de forma estável e correlacionar nele o candle, o ativo, a versão das regras e os identificadores dos indicadores usados.
- **FR-020**: O sistema DEVE reunir evidências suficientes para a avaliação do modelo, incluindo preço, bandas, magnitude, direção, horário de mercado, histórico recente do estado e qualidade dos dados.
- **FR-021**: O sistema DEVE usar o modelo Haiku configurado no Databricks para avaliar cada alerta elegível.
- **FR-022**: A resposta do modelo DEVE seguir o contrato estruturado `open_ticket` (booleano), `reason` (texto), `confidence` (0 a 1), `risk_factors` (lista), `evidence` (lista) e `model_version` (texto não vazio).
- **FR-023**: O sistema DEVE validar tipos, campos obrigatórios, limites, correlação das evidências e versão do modelo antes de permitir qualquer ação.
- **FR-024**: O sistema DEVE registrar toda decisão válida, inclusive quando `open_ticket` for falso, com alerta, horário, versão do contrato, resposta validada e resultado da validação.
- **FR-025**: Respostas inválidas ou falhas de modelo DEVEM ser registradas como decisões não executáveis, sem abrir ticket nem executar integração externa.
- **FR-026**: A decisão `open_ticket=true` DEVE representar apenas uma sugestão; nenhuma abertura de ticket pode ocorrer sem política habilitada e aprovação humana da pessoa autenticada responsável.
- **FR-027**: A política de abertura DEVE definir claramente elegibilidade, aprovadores autorizados, escopo da autorização e validade da aprovação.
- **FR-028**: O sistema DEVE integrar-se ao módulo de tickets do aplicativo publicado no Databricks, por adaptador separado da decisão do modelo. O módulo DEVE permitir receber, listar e consultar tickets e sua auditoria, além de solicitar análises e registrar recomendações por agentes correlacionadas ao ticket. Agentes NÃO DEVEM alterar o estado dos tickets nem executar ações nesta feature.
- **FR-029**: A abertura DEVE ser idempotente por alerta e decisão, retornando a referência existente se já houver ticket correlacionado.
- **FR-030**: Cada ticket DEVE registrar referência ao alerta, decisão, aprovador, horário da aprovação, evidências disponibilizadas e versão das regras e do modelo.
- **FR-031**: Todas as tentativas de abertura, falhas, reconciliações e resultados externos DEVEM ser auditáveis.
- **FR-032**: Dados lógicos DEVEM ser organizados no catálogo `monitoramento_mercado`, com schemas `bronze`, `silver`, `gold`, `alertas`, `decisoes` e `auditoria`.
- **FR-033**: Bronze, silver, gold, alertas, decisões e auditoria DEVEM permanecer imutáveis por 5 anos, sem expurgo automático nesse período.
- **FR-034**: Expurgos e retenção DEVEM preservar as relações de correlação entre alertas, decisões, tickets e auditoria enquanto qualquer um desses registros estiver ativo.
- **FR-035**: O sistema DEVE impedir o uso de segredos em configurações versionadas e DEVE manter decisões, dados e prompts de modelo como entradas não confiáveis.
- **FR-036**: Os alertas de rompimento DEVEM ser dois recursos Databricks distintos: um para a banda superior e outro para a banda inferior. Ambos DEVEM ser declarados e versionados no bundle, que é a fonte de verdade para sua implantação e configuração em cada ambiente.
- **FR-037**: Cada alerta Databricks DEVE enviar mudanças para o estado disparado a um endpoint webhook compartilhado do aplicativo. O aplicativo DEVE validar e registrar a notificação duravelmente, correlacionando-a ao alerta e à avaliação. Após as avaliações dos alertas, o job DEVE drenar as entregas pendentes, identificar eventos elegíveis da direção correspondente e encaminhar cada evento individualmente à função de exemplo no catálogo `monitoramento_mercado`, com identificador estável, ativo, horário do candle, direção e versão das regras. A função é um ponto de integração demonstrativo, futuramente substituível pela entrada de tickets.
- **FR-038**: A função de exemplo DEVE retornar o identificador do evento recebido como confirmação, sem abrir ticket ou executar outra ação externa. Seu acionamento NÃO substitui a validação da decisão do modelo, a política de abertura nem a aprovação humana exigidas para tickets.
- **FR-039**: Cada tentativa de acionamento da função DEVE registrar a correlação com o evento, a versão da função, o resultado ou a falha e o horário; reentregas e tentativas após falha DEVEM ser idempotentes e passíveis de reprocessamento.
- **FR-040**: A identidade usada no acionamento DEVE ter apenas as permissões necessárias para acessar e executar a função de exemplo, sem autorização implícita para abrir tickets.
- **FR-041**: O pipeline de ingestão DEVE ser declarado e versionado como recurso Databricks no bundle, incluindo suas dependências e configurações por ambiente, e implantado por meio dele.
- **FR-042**: Um job Databricks DEVE orquestrar o pipeline e as avaliações dos dois alertas, ser declarado e versionado no bundle e ser implantado com suas dependências e configurações por ambiente.
- **FR-043**: O job DEVE ser agendado a cada 5 minutos por padrão, com frequência configurável por ambiente e horários interpretados em `America/Sao_Paulo`.
- **FR-044**: Em cada execução do job, o pipeline DEVE concluir com sucesso e disponibilizar os indicadores gold atualizados antes da avaliação dos alertas superior e inferior; se o pipeline falhar, ambos os alertas DEVEM ser ignorados nessa execução. O job DEVE controlar as duas avaliações, sem agendamento independente dos alertas que contorne essa dependência.
- **FR-045**: O job DEVE registrar o resultado e a correlação de cada execução do pipeline e de cada avaliação de alerta, incluindo falhas e avaliações ignoradas, e permitir reprocessamento idempotente.
- **FR-046**: O job NÃO DEVE executar ciclos concorrentes; um horário agendado que coincida com uma execução em andamento DEVE ser registrado sem iniciar outro ciclo.
- **FR-047**: Todos os recursos necessários à funcionalidade DEVEM ser declarados, versionados e implantados via bundle, incluindo job, agendamento, pipeline, alertas, aplicativo, função de exemplo no catálogo, destino webhook e respectivas dependências e permissões. Quando um recurso exigir criação por uma etapa de implantação em vez de suporte declarativo direto, essa etapa também DEVE ser versionada e executada pelo bundle; configuração manual fora desse fluxo NÃO DEVE ser necessária.
- **FR-048**: O provisionamento do destino webhook DEVE usar identidade de implantação dedicada, separada das identidades de execução do aplicativo e dos jobs. Como a API do workspace exige papel de workspace admin para gerenciar destinos, esse privilégio DEVE ser usado somente no passo de implantação, nunca pelo aplicativo ou pelo job em runtime; segredos de webhook DEVEM ser obtidos de armazenamento seguro, nunca do Git.
- **FR-049**: Como alertas SQL notificam mudanças de estado e podem permanecer disparados, o job DEVE drenar todos os eventos elegíveis ainda não processados da direção correspondente. Eventos novos surgidos enquanto o alerta permanece disparado DEVEM ser encaminhados por notificações de repetição ou por reconciliação idempotente versionada via bundle.
- **FR-050**: O endpoint webhook DEVE autenticar e validar a origem e o formato da notificação, persistir a notificação de forma durável e idempotente antes de confirmar seu recebimento, e processar o encaminhamento à função de forma recuperável.

### Key Entities *(include if feature involves data)*

- **Ativo configurado**: Símbolo brasileiro acompanhado de status, período de vigência e parâmetros de coleta.
- **Extração bronze**: Registro imutável recebido do provedor, com contexto da execução e referência de origem.
- **Candle silver**: Observação normalizada, deduplicada, ordenada e versionada para símbolo, janela e horário.
- **Indicador gold**: Resultado de média móvel e Bollinger, vinculado ao candle vigente e à versão das regras.
- **Alerta**: Evento estável de rompimento, deduplicado e acompanhado de evidências para avaliação.
- **Recurso de alerta**: Definição Databricks versionada no bundle que avalia a condição e aciona a função de exemplo quando disparada.
- **Notificação de alerta**: Mudança de estado do alerta recebida pelo endpoint webhook, validada, correlacionada à avaliação e processada idempotentemente.
- **Acionamento da função**: Tentativa correlacionada a um evento de alerta, com versão da função e resultado ou falha auditáveis.
- **Execução do job**: Ciclo agendado que correlaciona o resultado do pipeline e as avaliações dos dois alertas.
- **Decisão de modelo**: Resposta validada ou falha de validação correlacionada ao alerta, ao contrato e à versão do modelo.
- **Aprovação**: Manifestação de uma pessoa autenticada que autoriza, dentro de política, uma ação externa específica.
- **Ticket correlacionado**: Registro da integração externa com chave idempotente, aprovador, decisão, alerta e trilha de auditoria.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Em 100% das execuções válidas, os 10 símbolos configurados são avaliados ou recebem motivo explícito de indisponibilidade no mesmo ciclo.
- **SC-002**: Ao reprocessar o mesmo conjunto de candles, zero alertas duplicados e zero tickets adicionais são produzidos.
- **SC-003**: 99% dos alertas têm evidências completas, versão das regras, candle de origem e correlação disponíveis antes de serem enviados ao modelo.
- **SC-004**: 100% das respostas do modelo destinadas à ação são validadas contra o contrato antes de aparecerem para aprovação.
- **SC-005**: 100% das decisões, incluindo negativas e respostas inválidas, podem ser recuperadas por alerta e pelo identificador do modelo.
- **SC-006**: 100% das aberturas de ticket exigem uma aprovação humana atribuível, e nenhuma ação externa ocorre sem aprovação e política vigentes.
- **SC-007**: Tickets aprovados ficam disponíveis em até 5 minutos após a conclusão da aprovação em 95% dos casos bem-sucedidos.
- **SC-008**: Analistas conseguem reconstruir preço, bandas, breakout, evidências, decisão, aprovação e resultado do ticket a partir de um alerta em até 2 minutos.
- **SC-009**: Durante reexecuções controladas, falhas transitórias são reconciliadas sem alterar o alerta de origem nem criar mais de um ticket por alerta e decisão.
- **SC-010**: A solução sinaliza 100% das lacunas de `1min` causadas por limite histórico do provedor sem representar dados ausentes como zero ou preço nulo válido.
- **SC-011**: Em testes controlados, 100% dos alertas disparados invocam a função de exemplo com o identificador e o contexto corretos, ou registram falha recuperável.
- **SC-012**: Em testes de reentrega e reprocessamento, zero eventos duplicados ou tickets são criados pela função de exemplo.
- **SC-013**: Em testes do job, 100% das avaliações de alerta ocorrem após o sucesso do pipeline da mesma execução; nenhuma ocorre quando o pipeline falha.
- **SC-014**: Em testes com bandas distintas, 100% dos novos toques ou rompimentos superiores geram eventos apenas na direção superior, e 100% dos inferiores apenas na direção inferior.
- **SC-015**: Em desenvolvimento, uma implantação reproduzível disponibiliza 100% dos recursos necessários ao ciclo de monitoramento sem criação ou configuração manual adicional desses recursos.
- **SC-016**: Em testes com o alerta permanecendo disparado, 100% dos eventos elegíveis novos são encaminhados à função sem perda ou duplicidade, inclusive após reentrega da notificação.

## Assumptions

- O sistema é destinado a analistas e aprovadores autorizados da operação de monitoramento; não é produto de recomendação individual de investimento.
- O mercado de referência segue o calendário e os horários locais brasileiros, representados em `America/Sao_Paulo`.
- O fechamento do candle é o preço de referência inicial para os indicadores e para a detecção.
- Um rompimento permanece no mesmo estado até que o preço retorne estritamente para dentro das bandas; novos toques ou violações na mesma direção enquanto o estado persiste não geram alertas adicionais. Uma nova ocorrência na direção oposta é identificada separadamente.
- O catálogo `monitoramento_mercado` é reservado ao produto e os seis schemas separam dados por responsabilidade sem implicar uma escolha física específica.
- A política padrão é sugestão com aprovação humana, conforme os limites de ações controladas do produto.
- `yfinance` e o modelo Haiku configurado no Databricks são dependências externas mandatórias desta versão.
- A gestão de tickets pertence ao módulo operacional do próprio aplicativo publicado no Databricks; essa escolha não altera o contrato de alerta, decisão, aprovação ou auditoria.
- A operação com agentes nesta feature limita-se à análise e ao registro de recomendações; alterações de estado e execução de ações por agentes ficam fora do escopo.
- O webhook compartilhado desacopla os recursos SQL Alert do aplicativo. O callback encaminha eventos à função; ele não é uma abertura de ticket.
- O fluxo obrigatório é: execução agendada do job, execução bem-sucedida do pipeline com indicadores disponíveis, avaliação dos dois alertas e, para cada evento elegível, acionamento da função de exemplo. Avaliar um alerta não implica necessariamente dispará-lo.
- O agendamento padrão de 5 minutos acompanha a janela dos indicadores e pode ser alterado por ambiente; ele não pressupõe disponibilidade do mercado ou novos candles em cada execução.
- Dados fictícios são usados em testes determinísticos; integração real com mercado, modelo e tickets é validada separadamente no ambiente de desenvolvimento.
- Identidades de execução e de aprovação são distintas e possuem somente as permissões mínimas necessárias.
