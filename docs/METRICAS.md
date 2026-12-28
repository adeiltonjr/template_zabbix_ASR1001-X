# Métricas e comportamento

**Criado e elaborado por AJ Network.**

## Fontes SNMP principais

| Métrica | MIB / objeto |
| --- | --- |
| PPPoE atual / pico / limite | CISCO-PPPOE-MIB `1.3.6.1.4.1.9.9.194.1.1.1/2/3.0`; coluna 4 é limiar de aviso, não limite máximo. |
| Sessões por VLAN | CISCO-SUBSCRIBER-SESSION-MIB `1.3.6.1.4.1.9.9.786.1.1.1.1.3` (estado) e `.22` (NAS-port), conferidos contra PPPoE global. |
| CPU | CISCO-PROCESS-MIB `1.3.6.1.4.1.9.9.109.1.1.1.1.7.{índice}`. |
| Memória IOS | CISCO-MEMORY-POOL-MIB `1.3.6.1.4.1.9.9.48.1.1.1.5/6.1`; representa Processor, não toda a RAM do equipamento. |
| QFP | CISCO-ENTITY-QFP-MIB `1.3.6.1.4.1.9.9.715`; carga, tráfego, memória e licença. |
| Pool IPv4 | CISCO-IP-LOCAL-POOL-MIB `1.3.6.1.4.1.9.9.326.1.1.2.1.5/6.{índice completo}`. |
| NAT | NAT-MIB `1.3.6.1.2.1.123`; bindings e estatísticas suportadas no perfil. |
| Nome / descrição / velocidade | IF-MIB e IF-X-MIB, `ifName`, `ifDescr`, `ifAlias`, `ifHighSpeed`, contadores HC. |
| Sensores e óptica | CISCO-ENTITY-SENSOR-MIB `1.3.6.1.4.1.9.9.91`, ENTITY-MIB e mapeamento entidade/interface. |
| Fontes / ventiladores | ENTITY-STATE-MIB; 1 desconhecido, 2 desabilitado, 3 habilitado. Não equivale a RPM. |
| Rotas IPv4 | IP-FORWARD-MIB `1.3.6.1.2.1.4.24.3.0`; não mede ocupação física da TCAM. |

Referências oficiais: [MIBs Cisco](https://github.com/cisco/cisco-mibs/tree/main/v2), [CISCO-PPPOE-MIB](https://github.com/cisco/cisco-mibs/blob/main/v2/CISCO-PPPOE-MIB.my), [guia de MIBs ASR1000](https://www.cisco.com/c/en/us/td/docs/routers/asr1000/mib/guide/asr1kmib/asr1mib3.html).

## VLANs

Somente sessões com estado ativo são contadas. O formato validado é `nas-port:slot/subslot/porta/vlan`. Cada grupo é **porta física + VLAN**: VLANs com o mesmo número em portas diferentes têm itens distintos. O card “VLANs com clientes” conta números de VLAN distintos; o card “Grupos sem clientes” conta pares porta/VLAN.

A soma dos grupos deve ser igual ao contador PPPoE global do snapshot. Estado ausente, NAS-port desconhecido, VLAN fora de 1–4094 ou total divergente fazem a coleta falhar explicitamente. Mudanças de sessão durante o walk podem provocar rejeição transitória; o ciclo seguinte tenta novamente. Falha não produz um zero artificial.

Grupos previamente observados recebem zero somente quando um snapshot completo e consistente confirma ausência de sessões. A descoberta mantém grupos perdidos por 30 dias. VLANs configuradas que nunca apareceram em sessões não são inventariadas. QinQ e outros formatos não foram homologados. Não há cálculo de IPoE ou IPv6 nesta versão.

### Alerta de queda

- Referência: média dos 30 minutos anteriores à janela recente de cinco minutos.
- Exige pelo menos dez amostras nessa janela de referência e três amostras nos três minutos recentes, sem ausência de coleta.
- Queda de pelo menos 20% e 20 clientes; queda total de grupo com referência positiva também qualifica.
- A condição deve permanecer nas amostras de confirmação. Depende dos alertas gerais de ICMP/SNMP.
- **A referência é móvel**: adapta-se com o tempo e o evento pode encerrar ao se estabelecer um patamar novo. Não é o estado persistente com recuperação de 95% do coletor Huawei NE8000.

## Interfaces, sensores e alertas

- Porta DOWN: estado operacional down em três amostras, administração ativa e macro de controle habilitada. Shutdown administrativo não gera esse alerta.
- Velocidade reduzida: compara amostra atual com a anterior enquanto o enlace está UP. Piso de velocidade usa macro contextual, desativada por padrão.
- SFP: aviso/crítico para TX/RX alto ou baixo usando limites publicados pelo transceptor, escala e precisão corretas. Exige leitura válida e enlace UP. Falha de sensor tem alerta próprio.
- Temperatura: limites individuais do sensor; fallbacks 75/90 °C somente quando faltam limites próprios. Recuperação com margem de 2 °C.
- Fontes e ventiladores: estado operacional falho/desabilitado ou desconhecido. RPM só existe quando o sensor é exposto pelo equipamento.
- Dependências de indisponibilidade e falta de SNMP reduzem eventos derivados; não fecham artificialmente problemas reais.

## Interpretação dos dados

Bindings NAT não são clientes nem IPs públicos exclusivos. Pool IPv4 em uso não equivale necessariamente ao número de sessões. Interfaces físicas e subinterfaces não são somadas. Taxas de erros/descartes são por segundo; potência óptica é dBm.

Consultas numéricas e textuais ficam separadas para o Grafana reconhecer os tipos. Os dados recentes usam janelas de validade compatíveis com a frequência de coleta, incluindo uma janela maior para informações lentas como licença e identificação. Não há garantia de coleta exatamente a cada minuto.

Chaves originais `asr.if.*` convivem com itens dependentes `net.if.*` para integração. O alias configurado da porta é `net.if.alias[ifAlias.{índice}]`; `ifDescr` é o nome completo, não substitui a descrição configurada pelo operador.
