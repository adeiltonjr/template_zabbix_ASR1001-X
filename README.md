# Cisco ASR1001-X — template Zabbix e dashboard Grafana

**Criado e elaborado por AJ Network.**

Monitoramento de BRAS PPPoE, CGNAT, interfaces, sinais ópticos e hardware para Cisco ASR1001-X. Pacote v1.0.0, publicado em 28/12/2026, baseado em coleta validada em IOS XE 16.9.8, Zabbix 8.0.0 e Grafana 13.3.2.

## O que está incluído

| Arquivo | Conteúdo |
| --- | --- |
| [Template-Cisco-ASR1001-X-Zabbix-8.0.json](Template-Cisco-ASR1001-X-Zabbix-8.0.json) | 29 itens principais, 6 descobertas automáticas, itens dependentes e alertas. |
| [Dashboard-Cisco-ASR1001-X-IMPORTAR.json](Dashboard-Cisco-ASR1001-X-IMPORTAR.json) | 40 painéis, incluindo autoria e doações, seleção do datasource e HostID configurável. |
| [Guia de instalação](docs/INSTALACAO.md) | Pré-requisitos, importação, índices SNMP, validação, atualização e reversão. |
| [Métricas e limitações](docs/METRICAS.md) | Significado dos dados, OIDs e comportamento dos alertas. |
| `tests/` | Validação dos arquivos e do processamento de sessões, sem acesso a equipamentos. |

O pacote público não contém credenciais, IPs de gerenciamento, IDs de hosts da produção, históricos ou exportações do banco. O dashboard de importação usa UID próprio para não substituir o painel de origem.

## Visualização

![Resumo operacional: hardware e PPPoE](docs/images/visao-geral.png)

![Gráficos de clientes PPPoE e banda](docs/images/clientes-banda.png)

*Exemplo real de coleta, recortado para mostrar os indicadores sem identificar o ambiente. Os valores variam conforme o equipamento.*

## Métricas

- Disponibilidade, perda de pacotes e latência ICMP; uptime, versão e serial.
- PPPoE atual, pico e limite; clientes por porta/VLAN observada e alertas de queda.
- CGNAT: bindings de endereço e porta, pacotes traduzidos, erros de recursos e pool IPv4.
- Nome curto, nome completo e descrição das interfaces, tráfego, velocidade, estado, erros e descartes.
- RX/TX dos transceptores em dBm, quando expostos pelo equipamento, com limites do próprio sensor.
- CPU, memória IOS Processor, QFP, memória QFP e capacidade licenciada.
- Temperaturas, fontes e ventiladores; rotação somente quando existe sensor de RPM.
- Número de entradas IPv4 exposto por `ipCidrRouteNumber`.

**Não precisa de coletor externo, SSH no Cisco, serviço systemd ou zabbix_sender.** As VLANs são processadas pelo próprio Zabbix a partir de SNMP. O Grafana consulta o banco Zabbix por SQL, com usuário somente leitura.

## Instalação resumida

1. Faça backup do template e dashboard atuais, se existirem.
2. Importe o template **8.0** no Zabbix. Não há homologação deste pacote em Zabbix 7.x ou 6.x.
3. Configure a interface SNMP e as credenciais no host. Valide CPU, QFP e índice do pool antes de associar o template.
4. Aguarde as descobertas e confira Dados recentes. Não associe outro template que use as mesmas chaves.
5. Instale o plugin visual `orchestracities-iconstat-panel` **1.2.3** no Grafana e cadastre o datasource **MySQL/MariaDB** somente leitura.
6. Importe o dashboard, selecione o datasource e ajuste a variável constante **HostID** de `0` para o ID numérico do seu host Zabbix.
7. Confira os dados no Zabbix e no Grafana e salve a configuração.

Leia o [guia completo](docs/INSTALACAO.md) antes de instalar. Não existe instalador que altere automaticamente seu servidor ou roteador.

Baixe em **Code → Download ZIP** ou clone:

```bash
git clone https://github.com/adeiltonjr/template_zabbix_ASR1001-X.git
cd template_zabbix_ASR1001-X
```

## Compatibilidade e limites

- Validado em **ASR1001-X / IOS XE 16.9.8**, **Zabbix 8.0.0**, **Grafana 13.3.2**, banco **MySQL/MariaDB** e SNMPv2c. Outros modelos, firmwares e versões precisam de validação própria.
- O dashboard não funciona diretamente com PostgreSQL. O plugin de datasource Zabbix não substitui o datasource MySQL utilizado pelas consultas.
- Os índices de CPU, memória, QFP, pool e componentes não são universais. O HostID sozinho não adapta todos os índices de hardware.
- IPv6 WAN/PD, dual stack, IPoE e contagem de clientes com IPv4 público não fazem parte desta versão.
- O inventário de VLANs é das **observadas em sessões**, não de todas as VLANs configuradas. QinQ não está homologado; formatos de NAS-port diferentes são rejeitados.
- O alerta de queda usa referência móvel do histórico Zabbix. Não replica o estado persistente e a lógica completa do coletor Huawei NE8000.
- Ausência, leitura inválida ou amostra antiga aparece como **Sem coleta**, nunca como zero presumido.

## Atualizações e suporte

Importar novamente é uma alteração de configuração: revise diferenças e faça backup. O template público tem nome e UUIDs próprios. Ele não deve ser associado junto com a versão personalizada de origem ou outro template com chaves iguais. Consulte a seção de atualização no guia.

Relate problemas em [Issues](https://github.com/adeiltonjr/template_zabbix_ASR1001-X/issues), informando versões, chave do item e erro sanitizado. Não publique senhas, comunidade SNMP, tokens, usuários PPPoE, endereços de clientes ou exportações completas da rede. A existência do item não garante que o firmware exponha o OID.

## Autoria e doações

**Criado e elaborado por AJ Network.**

Se o template ou o dashboard ajudaram sua operação, você pode apoiar o projeto com uma **doação opcional via Pix**.

**Chave Pix (e-mail): `adeiltonjr@gmail.com`**

A doação é voluntária e não é necessária para utilizar os arquivos. Não implica contratação de suporte ou garantia de atendimento.

## Validação do pacote

```bash
python3 -m unittest discover -s tests -v
node tests/test-vlan.cjs
```

Os testes são locais, sem dependências externas, e usam dados fictícios. Validam a estrutura pública e a rejeição de sessões inconsistentes, NAS-port inválido, QinQ e leitura incompleta. O processamento também foi conferido com dados reais antes da publicação. Os testes locais não substituem a importação e a validação no equipamento de destino.

## Licença

**Copyright © 2026 AJ Network.** Licença [GNU GPL versão 3 — GPL-3.0-only](LICENSE), mantida conforme a escolha do autor. Consulte também o [aviso de autoria e licença](NOTICE.md). Preserve os avisos e cumpra as condições da licença ao redistribuir ou modificar os arquivos.
