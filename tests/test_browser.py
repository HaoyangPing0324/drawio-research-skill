"""Optional rendered-check tests. Run with DRS_BROWSER_TESTS=1 after browser setup."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]

@unittest.skipUnless(os.environ.get('DRS_BROWSER_TESTS')=='1','Optional: set DRS_BROWSER_TESTS=1 with Playwright/Chromium available')
class BrowserTests(unittest.TestCase):
    def inspect(self,body,expect=None):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'fixture.svg';report=Path(tmp)/'result.json'
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="120" viewBox="0 0 240 120">'+body+'</svg>')
            args=[]
            if expect is not None:
                spec=Path(tmp)/'expect.json'
                spec.write_text(json.dumps(expect))
                args=['--expect',str(spec)]
            result=subprocess.run(['node',str(ROOT/'scripts/review_svg.mjs'),str(path),'--report',str(report),*args],capture_output=True,text=True)
            self.assertTrue(report.exists(),result.stderr)
            return result.returncode,json.loads(report.read_text())
    def test_visible_svg_text(self):
        code,report=self.inspect('<text x="20" y="40" font-size="16">Readable</text>')
        self.assertEqual(code,0);self.assertEqual(report['labels'],1)
    def test_text_overlap_is_rejected(self):
        code,report=self.inspect('<text x="20" y="40" font-size="16">First label</text><text x="20" y="40" font-size="16">Second label</text>')
        self.assertEqual(code,1);self.assertTrue(report['textOverlaps'])
    def test_frame_contact_is_rejected(self):
        code,report=self.inspect('<rect x="20" y="20" width="100" height="60" fill="none" stroke="black" stroke-width="2"/><text x="15" y="45" font-size="16">Touches</text>')
        self.assertEqual(code,1);self.assertTrue(report['ruleContacts'])
    def test_no_text_is_not_success(self):
        code,report=self.inspect('<rect x="20" y="20" width="100" height="60"/>')
        self.assertEqual(code,1);self.assertEqual(report['labels'],0)
    def test_counts_and_transformed_alignment(self):
        body='<text x="10" y="40">Panel A</text><g transform="translate(100,10)"><text y="30">Panel B</text></g>'
        spec={'counts':{'Panel  A':1,'Old':0},'align':[{'edge':'top','labels':['Panel A','Panel B'],'tolerancePx':0.5}]}
        code,report=self.inspect(body,spec)
        self.assertEqual(code,0)
        self.assertTrue(report['expectations']['pass'])
        code,report=self.inspect(body.replace('100,10','100,14'),spec)
        self.assertEqual(code,1)
        self.assertAlmostEqual(report['expectations']['alignment'][0]['spreadPx'],4)
    def test_replacement_with_same_total(self):
        code,report=self.inspect('<text y="30">A</text><text y="70">A</text>',{'counts':{'A':1,'B':1}})
        self.assertEqual(code,1)
        self.assertEqual([e['actual'] for e in report['expectations']['countErrors']],[2,0])
    def test_repeated_anchor_is_ambiguous(self):
        spec={'align':[{'edge':'left','labels':['A','B'],'tolerancePx':1}]}
        code,report=self.inspect('<text y="30">A</text><text y="60">A</text><text y="90">B</text>',spec)
        self.assertEqual(code,1)
        self.assertEqual(report['expectations']['alignment'][0]['missingOrRepeated'],['A'])
