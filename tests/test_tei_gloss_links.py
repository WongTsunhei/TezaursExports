from io import StringIO
import unittest
from xml.etree import ElementTree

from lv.ailab.tezaurs.dbobjects.relations import GlossLink
from lv.ailab.tezaurs.exports.tei.tei_output import TEIWriter


def write_definition(gloss, entry_links = None, sense_links = None):
    output = StringIO()
    writer = TEIWriter(output, 'test')
    writer._do_smart_leaf_node('def', {}, gloss, entry_links, sense_links)
    return ElementTree.fromstring(output.getvalue())


class TestGlossLinks(unittest.TestCase):
    def test_missing_entry_keeps_mention_and_following_sense_link(self):
        definition = write_definition('_[Saule]{e:7}_ un [Mēness]{s:12}', {},
                                      {12: GlossLink(2, 'mēness:1/sense_1')})
        self.assertEqual(''.join(definition.itertext()), 'Saule un Mēness')
        self.assertEqual(definition.findtext('mentioned'), 'Saule')
        self.assertEqual(len(definition.findall('.//ref')), 1)
        self.assertEqual(definition.find('ref').get('target'), 'test__mēness__1__sense_1')

    def test_missing_sense_keeps_preceding_entry_link(self):
        definition = write_definition('[Saule]{e:7} un [Mēness]{s:12}',
                                      {7: GlossLink(1, 'saule:1')}, {})
        self.assertEqual(''.join(definition.itertext()), 'Saule un Mēness')
        self.assertEqual(len(definition.findall('ref')), 1)
        self.assertEqual(definition.find('ref').get('target'), 'test__saule__1')

    def test_missing_link_does_not_hide_another_link_of_the_same_kind(self):
        definition = write_definition('[Saule]{e:7} un [Mēness]{e:8}',
                                      {8: GlossLink(2, 'mēness:1')})
        self.assertEqual(definition.text, 'Saule un ')
        self.assertEqual(definition.findtext('ref'), 'Mēness')

    def test_link_without_target_is_plain_text(self):
        definition = write_definition('[Saule]{e:7}', {7: GlossLink(1)})
        self.assertEqual(definition.text, 'Saule')
        self.assertIsNone(definition.find('ref'))

    def test_markup_around_a_link_is_independent_of_link_availability(self):
        gloss = r'A\_B [Saule]{e:7} H~2~O'
        with_link = write_definition(gloss, {7: GlossLink(1, 'saule:1')})
        without_link = write_definition(gloss)
        self.assertEqual(''.join(with_link.itertext()), 'A_B Saule H₂O')
        self.assertEqual(''.join(with_link.itertext()), without_link.text)
