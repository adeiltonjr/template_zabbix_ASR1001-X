# Copyright 2026 AJ Network. SPDX-License-Identifier: GPL-3.0-only
import json
import re
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template=json.loads((ROOT/'Template-Cisco-ASR1001-X-Zabbix-8.0.json').read_text(encoding='utf-8'))
        cls.dashboard=json.loads((ROOT/'Dashboard-Cisco-ASR1001-X-IMPORTAR.json').read_text(encoding='utf-8'))

    def test_public_identity_and_references(self):
        exp=self.template['zabbix_export'];t=exp['templates'][0]
        self.assertEqual(exp['version'],'8.0')
        self.assertEqual(t['template'],'Cisco ASR1001-X BRAS - AJ Network')
        self.assertEqual(len(t['discovery_rules']),6)
        raw=json.dumps(exp,ensure_ascii=False)
        self.assertNotIn('Acesso Simples',raw)
        self.assertNotIn('JAMACARU',raw)
        self.assertNotIn('Ã',raw)
        uuids=re.findall(r'"uuid": "([a-f0-9]{32})"',raw)
        self.assertEqual(len(uuids),len(set(uuids)))
        self.assertEqual(next(m['value'] for m in t['macros'] if m['macro']=='{$ASR.POOL.INDEX}'),'0')

    def test_queries_use_selected_host_and_datasource(self):
        d=self.dashboard
        self.assertEqual(d['uid'],'cisco-asr1001x-import')
        self.assertEqual(len(d['panels']),40)
        self.assertEqual(d['templating']['list'][0]['name'],'HostID')
        self.assertEqual(d['templating']['list'][0]['query'],'0')
        queries=[t for p in d['panels'] for t in p.get('targets',[])]
        self.assertEqual(len(queries),38)
        for q in queries:
            self.assertIn('${HostID:sqlstring}',q['rawSql'])
            self.assertNotRegex(q['rawSql'],r'hostid\s*=\s*\d+')
            self.assertEqual(q['datasource']['uid'],'${DS_MYSQL}')
        self.assertEqual(len({p['id'] for p in d['panels']}),40)

    def test_no_operational_identifiers(self):
        for name in ['Template-Cisco-ASR1001-X-Zabbix-8.0.json','Dashboard-Cisco-ASR1001-X-IMPORTAR.json']:
            text=(ROOT/name).read_text(encoding='utf-8')
            for forbidden in ['JAMACARU','Acesso Simples','/root/','Bearer ']:
                self.assertFalse(forbidden in text,f'Identificador operacional encontrado em {name}')
            self.assertFalse(re.search(r'https?://\d',text),'URL com IP fixo')
            self.assertFalse(re.search(r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])',text),'Endereco IPv4 fixo')

    def test_authorship_and_donation(self):
        readme=(ROOT/'README.md').read_text(encoding='utf-8')
        self.assertIn('Criado e elaborado por AJ Network.',readme)
        self.assertIn('adeiltonjr@gmail.com',readme)
        self.assertIn('voluntária',readme)
        footer=self.dashboard['panels'][-1]['options']['content']
        self.assertIn('Criado e elaborado por AJ Network.',footer)
        self.assertIn('adeiltonjr@gmail.com',footer)

if __name__=='__main__':unittest.main()
