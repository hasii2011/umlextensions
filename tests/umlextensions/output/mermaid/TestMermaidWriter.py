
from typing import List
from typing import cast

from os import environ

from pathlib import Path

from unittest import TestSuite
from unittest import main as unitTestMain

from codeallybasic.UnitTestBase import UnitTestBase

from umlio.IOTypes import UmlDocument
from umlio.IOTypes import UmlDocumentTitle

from umlio.deserializer.XmlToUmlShapes import XmlToUmlShapes

from umlshapes.ShapeTypes import UmlLinkGenre

from wx.lib.ogl import OGLInitialize

from tests.ProjectTestBase import ProjectTestBase
from umlextensions.ExtensionsPreferences import ExtensionsPreferences
from umlextensions.output.mermaid.MermaidDirection import MermaidDirection
from umlextensions.output.mermaid.MermaidWriter import ExtendedUmlShapes
from umlextensions.output.mermaid.MermaidWriter import MermaidWriter

# The base file names
REALIZATION:       str = 'MermaidRealization'
COMPOSITION:       str = 'MermaidComposition'
AGGREGATION:       str = 'MermaidAggregation'
INHERITANCE:       str = 'MermaidInheritance'
SIMPLE:            str = 'MermaidSimpleClass'
BASIC_ASSOCIATION: str = 'MermaidBasicAssociation'
FIELDS:            str = 'MermaidFields'
NOTES:             str = 'MermaidNotes'
LOLLIPOPS:         str  = 'MermaidLollipopInterfaces'

SUFFIX_MARKDOWN: str = '.md'
SUFFIX_XML:      str = '.xml'
# File names to delete at end of tests
GENERATED_FILE_NAMES: List[str] = [f'{REALIZATION}{SUFFIX_MARKDOWN}',
                                   f'{COMPOSITION}{SUFFIX_MARKDOWN}',
                                   f'{AGGREGATION}{SUFFIX_MARKDOWN}',
                                   f'{INHERITANCE}{SUFFIX_MARKDOWN}',
                                   f'{SIMPLE}{SUFFIX_MARKDOWN}',
                                   f'{BASIC_ASSOCIATION}{SUFFIX_MARKDOWN}',
                                   f'{FIELDS}{SUFFIX_MARKDOWN}'
                                   ]

RESOURCES_TEST_DATA_PACKAGE_NAME:    str = f'{UnitTestBase.RESOURCES_PACKAGE_NAME}.testdata'
RESOURCES_TEST_MERMAID_PACKAGE_NAME: str = f'{RESOURCES_TEST_DATA_PACKAGE_NAME}.mermaid'
# noinspection SpellCheckingInspection
GOLDEN_MERMAID_PACKAGE_NAME: str = f'{RESOURCES_TEST_DATA_PACKAGE_NAME}.mermaidgolden'

class TestMermaidWriter(ProjectTestBase):
    """
    """
    keep:      bool   = False

    @classmethod
    def setUpClass(cls):
        ProjectTestBase.setUpClass()

        if 'KEEP' in environ:
            keep: str = environ['KEEP']
            if keep.lower().strip() == 'true':
                cls.keep = True
            else:
                cls.keep = False
        else:
            cls.clsLogger.debug(f'No need to keep data files')
            cls.keep = False

    @classmethod
    def tearDownClass(cls):
        ProjectTestBase.tearDownClass()
        cls.clsLogger.debug(f'tearDownClass {cls.keep=}')
        if cls.keep is False:
            for fileName in GENERATED_FILE_NAMES:
                cls.cleanupGenerated(fileName=fileName)

    def setUp(self):
        super().setUp()
        pluginPreferences: ExtensionsPreferences = ExtensionsPreferences()

        self._saveLayoutDirection: MermaidDirection = pluginPreferences.mermaidLayoutDirection

        pluginPreferences.mermaidLayoutDirection = MermaidDirection.RightToLeft
        OGLInitialize()

    def tearDown(self):
        super().tearDown()
        pluginPreferences: ExtensionsPreferences = ExtensionsPreferences()

        pluginPreferences.mermaidLayoutDirection = self._saveLayoutDirection

    def testSimpleClass(self):
        baseFileName: str           = f'{SIMPLE}{SUFFIX_MARKDOWN}'
        fqFileName:    str           = ProjectTestBase.constructGeneratedName(baseFileName=baseFileName)
        mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=False)

        oglObjects: ExtendedUmlShapes = self._getTestUmlShapes(baseXmlFileName=f'{SIMPLE}{SUFFIX_XML}', documentTitle='SimpleDiagram')

        mermaidWriter.translate(oglObjects=oglObjects)

        status: int = ProjectTestBase.runDiff(goldenPackageName=GOLDEN_MERMAID_PACKAGE_NAME, baseFileName=baseFileName)

        self.assertEqual(0, status, 'Simple Mermaid generation failed')

    def testClassWithFields(self):
        baseFileName:  str           = f'{FIELDS}{SUFFIX_MARKDOWN}'
        fqFileName:    str           = ProjectTestBase.constructGeneratedName(baseFileName=baseFileName)
        mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=False)

        oglObjects: ExtendedUmlShapes = self._getTestUmlShapes(baseXmlFileName=f'{FIELDS}{SUFFIX_XML}', documentTitle='Fields')

        mermaidWriter.translate(oglObjects=oglObjects)

        status: int = ProjectTestBase.runDiff(goldenPackageName=GOLDEN_MERMAID_PACKAGE_NAME, baseFileName=baseFileName)
        self.assertEqual(0, status, 'Mermaid field generation failed')

    def testSimpleInheritance(self):

        baseFileName:  str           = f'{INHERITANCE}{SUFFIX_MARKDOWN}'
        fqFileName:    str           = ProjectTestBase.constructGeneratedName(baseFileName=baseFileName)
        mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=False)

        oglObjects: ExtendedUmlShapes = self._getTestUmlShapes(baseXmlFileName=f'{INHERITANCE}{SUFFIX_XML}', documentTitle='Inheritance')

        mermaidWriter.translate(oglObjects=oglObjects)

        status: int = ProjectTestBase.runDiff(goldenPackageName=GOLDEN_MERMAID_PACKAGE_NAME, baseFileName=baseFileName)
        self.assertEqual(0, status, 'Simple Inheritance failed')

    def testSimpleAggregation(self):
        baseFileName:  str           = f'{AGGREGATION}{SUFFIX_MARKDOWN}'
        fqFileName:    str           = ProjectTestBase.constructGeneratedName(baseFileName=baseFileName)
        mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=False)

        oglObjects: ExtendedUmlShapes = self._getTestUmlShapes(baseXmlFileName=f'{AGGREGATION}{SUFFIX_XML}', documentTitle='Aggregation')

        mermaidWriter.translate(oglObjects=oglObjects)

        status: int = ProjectTestBase.runDiff(goldenPackageName=GOLDEN_MERMAID_PACKAGE_NAME, baseFileName=baseFileName)
        self.assertEqual(0, status, 'Simple Aggregation failed')

    def testSimpleComposition(self):
        baseFileName:  str           = f'{COMPOSITION}{SUFFIX_MARKDOWN}'
        fqFileName:    str           = ProjectTestBase.constructGeneratedName(baseFileName=baseFileName)
        mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=False)

        oglObjects: ExtendedUmlShapes = self._getTestUmlShapes(baseXmlFileName=f'{COMPOSITION}{SUFFIX_XML}', documentTitle='Composition')
        mermaidWriter.translate(oglObjects=oglObjects)

        status: int = ProjectTestBase.runDiff(goldenPackageName=GOLDEN_MERMAID_PACKAGE_NAME, baseFileName=baseFileName)
        self.assertEqual(0, status, 'Simple Composition failed')

    def testSimpleRealization(self):
        baseFileName:  str           = f'{REALIZATION}{SUFFIX_MARKDOWN}'
        fqFileName:    str           = self.constructGeneratedName(baseFileName=baseFileName)
        mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=False)

        oglObjects: ExtendedUmlShapes = self._getTestUmlShapes(baseXmlFileName=f'{REALIZATION}{SUFFIX_XML}', documentTitle='Realization')
        mermaidWriter.translate(oglObjects=oglObjects)

        status: int = ProjectTestBase.runDiff(goldenPackageName=GOLDEN_MERMAID_PACKAGE_NAME, baseFileName=baseFileName)
        self.assertEqual(0, status, 'Simple Realization failed')

    def testBasicAssociation(self):
        """
        Make Basic Association have a more intuitive aka natural layout
        """

        pluginPreferences: ExtensionsPreferences = ExtensionsPreferences()

        pluginPreferences.mermaidLayoutDirection = MermaidDirection.LeftToRight
        baseFileName:  str           = f'{BASIC_ASSOCIATION}{SUFFIX_MARKDOWN}'

        fqFileName:    str           = ProjectTestBase.constructGeneratedName(baseFileName=baseFileName)
        mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=False)

        oglObjects: ExtendedUmlShapes = self._getTestUmlShapes(baseXmlFileName=f'{BASIC_ASSOCIATION}{SUFFIX_XML}', documentTitle='Association')
        mermaidWriter.translate(oglObjects=oglObjects)

        status: int = ProjectTestBase.runDiff(goldenPackageName=GOLDEN_MERMAID_PACKAGE_NAME, baseFileName=baseFileName)
        self.assertEqual(0, status, 'Basic Association failed')

    def testNotes(self):
        baseFileName:  str           = f'{NOTES}{SUFFIX_MARKDOWN}'

        fqFileName:    str           = ProjectTestBase.constructGeneratedName(baseFileName=baseFileName)
        mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=False)

        oglObjects: ExtendedUmlShapes = self._getTestUmlShapes(baseXmlFileName=f'{NOTES}{SUFFIX_XML}', documentTitle='Notes')
        mermaidWriter.translate(oglObjects=oglObjects)

        status: int = ProjectTestBase.runDiff(goldenPackageName=GOLDEN_MERMAID_PACKAGE_NAME, baseFileName=baseFileName)
        self.assertEqual(0, status, 'Note Generation failed')

    def testLollipopInterfaces(self):
        baseFileName:  str           = f'{LOLLIPOPS}{SUFFIX_MARKDOWN}'

        fqFileName:    str           = ProjectTestBase.constructGeneratedName(baseFileName=baseFileName)
        mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=False)

        oglObjects: ExtendedUmlShapes = self._getTestUmlShapes(baseXmlFileName=f'{LOLLIPOPS}{SUFFIX_XML}', documentTitle='SampleIFace')
        mermaidWriter.translate(oglObjects=oglObjects)

        status: int = ProjectTestBase.runDiff(goldenPackageName=GOLDEN_MERMAID_PACKAGE_NAME, baseFileName=baseFileName)
        self.assertEqual(0, status, 'Lollipop Interface Generation failed')

    def _getTestUmlShapes(self, baseXmlFileName: str, documentTitle: str) -> ExtendedUmlShapes:
        """
        Deserializes a Mermaid test fixture XML file and extracts the UML shapes
        and links for the specified diagram document.

        Args:
            baseXmlFileName: Base filename of the XML fixture under the mermaid testdata package
            documentTitle:   Title of the UmlDocument to retrieve from the deserialized project

        Returns: ExtendedUmlShapes containing classes, links, notes, texts, and lollipop interfaces

        """

        fqFileName: str = ProjectTestBase.getFullyQualifiedResourceFileName(RESOURCES_TEST_MERMAID_PACKAGE_NAME, baseXmlFileName)

        xmlToUmlShapes: XmlToUmlShapes = XmlToUmlShapes()
        xmlToUmlShapes.deserializeXmlFile(fileName=Path(fqFileName))

        document:          UmlDocument       = xmlToUmlShapes.umlProject.umlDocuments[UmlDocumentTitle(documentTitle)]
        extendedUmlShapes: ExtendedUmlShapes = self._toUmlShapes(document=document)

        self.logger.info(f'{extendedUmlShapes=}')

        return extendedUmlShapes

    def _toUmlShapes(self, document: UmlDocument) -> ExtendedUmlShapes:

        umlShapes: ExtendedUmlShapes = ExtendedUmlShapes([])

        umlShapes.extend(document.umlClasses)
        umlShapes.extend(cast(List[UmlLinkGenre], document.umlLinks))
        umlShapes.extend(document.umlNotes)
        umlShapes.extend(document.umlTexts)
        umlShapes.extend(document.umlLollipopInterfaces)

        return umlShapes


def suite() -> TestSuite:
    import unittest

    testSuite: TestSuite = TestSuite()

    testSuite.addTest(unittest.defaultTestLoader.loadTestsFromTestCase(testCaseClass=TestMermaidWriter))

    return testSuite


if __name__ == '__main__':
    unitTestMain()
