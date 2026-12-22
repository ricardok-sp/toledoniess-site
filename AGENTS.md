

<!-- shared-principles:begin -->
## Principios compartilhados

Referencia local: versao 6.0.0. Agente principal: ler `.agent-principles/PRINCIPIOS.md` uma vez por sessao.
Agente principal: conferir recibo local em `.agent-principles/state.json`; se ausente, invalido ou com 24h, chamar `vault_principles` no MCP. Reconciliar instrucoes locais quando mudar.
Subagentes: herdar versao e regras relevantes do principal; nao executar bootstrap nem atualizar convencoes.
Preservar regras locais; recebimento de texto nao comprova revisao.
<!-- shared-principles:end -->
