// Copyright 2026 AJ Network. SPDX-License-Identifier: GPL-3.0-only
const fs=require('fs'),assert=require('assert');
const t=JSON.parse(fs.readFileSync('Template-Cisco-ASR1001-X-Zabbix-8.0.json','utf8')).zabbix_export.templates[0];
const js=t.items.find(x=>x.key==='asr.vlan.snapshot').preprocessing[0].parameters[0];
const run=new Function('value',js);
const raw='.1.3.6.1.4.1.9.9.786.1.1.1.1.3.50 = INTEGER: 3\n.1.3.6.1.4.1.9.9.786.1.1.1.1.22.50 = STRING: "nas-port:0/0/1/123"\n.1.3.6.1.4.1.9.9.194.1.1.1.0 = Gauge32: 1';
assert.deepStrictEqual(JSON.parse(run(raw)),{total:1,groups:[{id:'0/0/1/123',port:'0/0/1',vlan:123,online:1}]});
assert.throws(()=>run(raw.replace('Gauge32: 1','Gauge32: 2')));
assert.throws(()=>run(raw.replace('0/0/1/123','unknown')));
assert.throws(()=>run(raw.replace('0/0/1/123','0/0/1/123/456')));
assert.throws(()=>run(raw.split('\n').slice(1).join('\n')));
assert.deepStrictEqual(JSON.parse(run('.1.3.6.1.4.1.9.9.194.1.1.1.0 = Gauge32: 0')),{total:0,groups:[]});
console.log('OK: snapshot consistente, zero confirmado e rejeição de inconsistência, formato inválido, QinQ e leitura incompleta.');
