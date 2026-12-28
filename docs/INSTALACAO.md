# Instalação, atualização e reversão

**Criado e elaborado por AJ Network.**

## 1. Preparar o ambiente

- Zabbix 8.0, com coleta SNMP e ICMP já funcionando no servidor/proxy responsável pelo host.
- Cisco ASR1001-X expondo as MIBs descritas em [METRICAS.md](METRICAS.md). Acesso SNMP somente leitura, restrito ao servidor/proxy de monitoramento.
- Grafana, plugin Icon Stat 1.2.3 e datasource MySQL/MariaDB com acesso de leitura ao banco Zabbix.
- Backup/exportação do template e dashboard atuais antes de qualquer substituição. Não é necessário reiniciar o Cisco.

O pacote não configura SNMP no roteador, não altera AAA/RADIUS, NAT, encaminhamento ou IPv6 e não solicita senha SSH do Cisco. Se SNMP ainda não estiver disponível, configure-o conforme a política da sua rede. Não reduza SNMPv3 para v2c apenas para reproduzir o ambiente de validação; v3 exige configurar a interface Zabbix e testar as mesmas OIDs.

## 2. Importar o template

1. Em **Coleta de dados → Templates → Importar**, escolha `Template-Cisco-ASR1001-X-Zabbix-8.0.json`.
2. Revise as opções de importação. Na primeira instalação, crie os objetos; não habilite exclusão indiscriminada de objetos ausentes.
3. O template se chama **Cisco ASR1001-X BRAS - AJ Network**. Não depende de template pai.
4. Crie ou selecione o host do Cisco. Configure interface SNMP, endereço/porta e credenciais locais. Para v2c, pode usar uma macro de host secreta `{$SNMP_COMMUNITY}` no campo de comunidade. A credencial não é fornecida neste pacote.
5. Configure os índices abaixo antes de associar o template ao host. O índice de pool `0` é um placeholder e precisa ser substituído.
6. Associe o template e aguarde a coleta e as seis descobertas. Confira Dados recentes e a coluna de erro de itens/descobertas.

### Índices e macros

| Macro / configuração | Padrão | O que revisar |
| --- | --- | --- |
| `{$ASR.CPU.INDEX}` | `7` | Índice da tabela de CPU de um minuto. |
| `{$ASR.QFP.INDEX}` | `9026` | Entidade QFP; confirmar no destino. |
| `{$ASR.POOL.INDEX}` | `0` | **Obrigatório:** sufixo completo do pool IPv4. Não é apenas o nome do pool. |
| `{$ASR.IF.MATCHES}` | `^(Te\|Gi\|Lo)[0-9].*` | Interfaces descobertas; exclui Virtual-Access por padrão. |
| `{$ASR.IF.CONTROL}` | `1` | Monitora portas; contexto por nome permite exceções justificadas. |
| `{$ASR.IF.MIN.SPEED}` | `0` | Piso em bps por contexto; zero desabilita apenas esse piso. |
| CPU / memória / QFP warning | `85 / 90 / 85` | Limiares percentuais adequados à operação. |
| Temperatura warning / critical | `75 / 90` | Fallbacks; sensores com limites próprios usam esses limites. |
| `{$ASR.POOL.FREE.MIN}` | `50` | Quantidade mínima de endereços IPv4 livres. |

Use uma ferramenta SNMP já configurada com credencial protegida para consultar:

```text
CPU 1 minuto:       1.3.6.1.4.1.9.9.109.1.1.1.1.7
QFP:                1.3.6.1.4.1.9.9.715
Pool IPv4 livres:   1.3.6.1.4.1.9.9.326.1.1.2.1.5
Pool IPv4 em uso:   1.3.6.1.4.1.9.9.326.1.1.2.1.6
```

Copie para a macro de pool **todo o sufixo após a coluna**, correspondente ao pool desejado, e confira se livres/em uso correspondem ao mesmo pool. Não coloque credenciais em comandos que ficam no histórico ou em capturas de tela.

A memória IOS usa o índice `1` do pool Processor; o serial usa o índice de entidade definido no item. Revise essas OIDs diretamente se o seu equipamento usar outros índices. A descoberta de interfaces e sensores é dinâmica, mas isso não torna todas as métricas independentes do modelo.

Para uma porta sem uso, uma exceção de monitoramento pode ser definida como macro de host `{$ASR.IF.CONTROL:"Gi0"}=0`. Só use isso após confirmar que a porta não deve alertar. Para piso de velocidade, por exemplo, `{$ASR.IF.MIN.SPEED:"Te0/0/0"}=10000000000` representa 10 Gb/s. Esses ajustes não alteram a configuração da interface no Cisco.

## 3. Preparar o Grafana

Em instalação Linux por pacote, usando a CLI da versão validada:

```bash
sudo grafana cli plugins install orchestracities-iconstat-panel 1.2.3
sudo systemctl restart grafana-server
```

O reinício causa breve indisponibilidade da interface Grafana; programe-o conforme sua operação. Se o plugin já está instalado e carregado, não é necessário reinstalar. Em Docker, configure o plugin de forma persistente na imagem/volume/configuração do contêiner. Não execute o comando no host esperando alterar uma instalação isolada em Docker.

### Datasource MySQL/MariaDB

Crie um datasource **MySQL** apontando ao banco Zabbix. Use um usuário dedicado somente leitura, rede privada e TLS conforme o ambiente. Não exponha a porta do banco publicamente e não use o usuário administrador.

As consultas desta versão precisam de `SELECT` nas tabelas:

```text
items, item_rtdata, item_tag, history, history_uint,
history_str, history_text, problem, functions
```

O administrador do banco deve conceder somente as permissões necessárias ao usuário e origem escolhidos. Salve usuário/senha no datasource do Grafana; não os inclua no JSON do dashboard. Execute **Save & test** antes de importar.

Os painéis usam histórico, não tabelas de trends: o intervalo selecionado deve estar dentro da retenção de cada item. O padrão de 6 horas está dentro da retenção do pacote. Períodos longos podem ficar sem dados ou aumentar o custo das consultas.

## 4. Importar e configurar o dashboard

1. Em **Dashboards → New/Novo → Import**, envie `Dashboard-Cisco-ASR1001-X-IMPORTAR.json`.
2. Selecione o datasource MySQL solicitado. O placeholder `${DS_MYSQL}` é resolvido pelo fluxo de importação do Grafana.
3. O UID público é `cisco-asr1001x-import`. Se já houver um dashboard com esse UID, exporte-o e revise antes de substituir.
4. Abra **Settings/Configurações → Variables/Variáveis → HostID**. Troque `0` pelo ID numérico do host Cisco e salve o dashboard. Esse ID aparece na URL do host Zabbix; não é seu endereço IP.
5. Confira o seletor **Enlace**. Ele usa nomes e descrições coletados no host escolhido.
6. Ajuste o texto de identificação, fuso horário e títulos à sua operação, preservando a autoria AJ Network.

Para provisionamento por arquivos, resolva primeiro o placeholder de datasource e o HostID. Copiar o JSON de importação diretamente para uma pasta de provisionamento não executa a substituição de `__inputs`. Não reutilize IDs de outro ambiente.

### Índices de hardware no dashboard

Os cards de fontes e ventiladores usam o perfil validado: fontes `13/33`; ventiladores `14/34/54/55/56/57`. Em outro equipamento, confira os itens `asr.hardware.oper[...]` em Dados recentes e ajuste as consultas desses dois cards. O resumo FAN só apresenta OK quando todas as seis leituras esperadas são válidas. A tabela detalhada de hardware lista os itens disponíveis.

## 5. Validar antes de considerar pronto

- Conferir disponibilidade, uptime, CPU/memória e PPPoE contra as leituras do equipamento.
- Confirmar seis descobertas sem erros; aguardar os ciclos configurados, que variam por item.
- Conferir pool IPv4 e QFP. O pool fica sem coleta até o índice ser configurado corretamente.
- Conferir nomes/descrições, tráfego e unidades das portas. Sem descrição significa alias vazio; Sem coleta indica ausência de leitura válida.
- RX/TX só aparece nas portas com sensor exposto. Não preencha zero nem copie índices ópticos de outra porta.
- Para VLANs, confirmar `asr.vlan.snapshot` e soma de `asr.vlan.online[...]`. Um snapshot incoerente deve ser rejeitado, não convertido em queda total.
- O alerta de VLAN requer histórico inicial: ao menos dez amostras na janela anterior aos cinco minutos mais recentes, além das três amostras de confirmação. Não espere avaliação imediata após importar.
- Conferir eventos reais e dependências no Zabbix. Não derrube portas ou reinicie o roteador apenas para testar o pacote.

## 6. Atualização, migração e reversão

Antes de atualizar: exporte o template e o dashboard **salvos na aplicação**, anote macros, vínculos e versões, e preserve mudanças locais. O arquivo de provisionamento pode estar desatualizado em relação a edições feitas na interface.

Para atualizar este mesmo template público, preserve nome e UUIDs e revise o diff da nova versão. Não use “desvincular e limpar” se deseja preservar histórico. Importar sem regras de exclusão não remove automaticamente objetos antigos.

Se você já utiliza uma versão personalizada com as mesmas chaves, **não associe as duas simultaneamente**. Nome/UUID públicos são próprios. Planeje a migração no Zabbix com exportação prévia e teste de correspondência dos itens; não há conversão automática nem garantia de preservação de histórico entre templates diferentes.

Para reverter o dashboard, reimporte o backup salvo; em ambiente provisionado, restaure o arquivo anterior no mesmo caminho. Para interromper somente a coleta, desabilite o host/itens apropriados sem excluir seus históricos. Para reverter o template, compare e reimporte o backup com regras de atualização adequadas; avalie separadamente itens acrescentados pela versão nova.

## Problemas comuns

| Sintoma | Verificação |
| --- | --- |
| Todos os painéis vazios | HostID diferente de zero, datasource correto, permissões e coleta recente. |
| Ícones ausentes | Plugin Icon Stat instalado/carregado e compatível com o Grafana. |
| Somente pool vazio | Macro do índice completo do pool; colunas livres e em uso do mesmo pool. |
| CPU/QFP/fontes sem dados | Índices do equipamento, não apenas HostID. |
| VLAN sem coleta | NAS-port suportado, estado das sessões, igualdade com total PPPoE; ler erro do item mestre. |
| Porta down sem alerta | Administração em shutdown, macro de controle, confirmação de amostras ou dependência ativa. |
| Óptica ausente | Sensor não exposto/inválido; nem todo transceptor ou firmware fornece DOM. |
| Erros/descartes de subinterfaces desabilitados | Override aplicado para subinterfaces sem esses OIDs no perfil validado. |

Para suporte comunitário, envie apenas informações sanitizadas nas Issues do repositório.
