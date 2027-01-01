
from typing import cast

from unittest import main
from unittest.mock import MagicMock

from codeallybasic.UnitTestBase import UnitTestBase

from umlshapes.ShapeTypes import UmlShapes
from umlshapes.ShapeTypes import umlShapesFactory
from umlshapes.links.UmlAssociation import UmlAssociation
from umlshapes.shapes.UmlActor import UmlActor
from umlshapes.shapes.UmlClass import UmlClass
from umlshapes.shapes.UmlNote import UmlNote
from umlshapes.shapes.UmlText import UmlText
from umlshapes.types.UmlDimensions import UmlDimensions
from umlshapes.types.UmlPosition import UmlPosition

from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import BoxesByShapeId
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import OrthogonalLinesAdapter
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import UmlShapeBox
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import UmlShapeBoxes

MOCK_NOTE_ID:            str = 'note-1'
MOCK_CLASS_ID:           str = 'class-1'
MOCK_DUPLICATE_CLASS_ID: str = 'dup-1'

MOCK_CLASS_NAME:   str = 'MyClass'
MOCK_NOTE_CONTENT: str = 'MyNote'
MOCK_CLASS_X:      int = 10
MOCK_CLASS_Y:      int = 20
MOCK_CLASS_WIDTH:  int = 100
MOCK_CLASS_HEIGHT: int = 50
MOCK_NOTE_X:       int = 200
MOCK_NOTE_Y:       int = 25
MOCK_NOTE_WIDTH:   int = 80
MOCK_NOTE_HEIGHT:  int = 40


class TestOrthogonalLinesAdapter(UnitTestBase):
    """
    Unit tests for OrthogonalLinesAdapter.
    """

    def setUp(self):
        """
        Create a fresh OrthogonalLinesAdapter with no initial shapes.
        """
        super().setUp()
        self._adapter: OrthogonalLinesAdapter = OrthogonalLinesAdapter(umlShapes=umlShapesFactory())

    def testCreateRoutedShapesEmpty(self):
        """
        Verify an empty UmlShapes collection produces no routing boxes.
        """
        umlShapeBoxes: UmlShapeBoxes = self._adapter._createRoutedShapes(umlShapes=umlShapesFactory())

        self.assertEqual(umlShapeBoxes, [])

    def testCreateRoutedShapesWithClassAndNote(self):
        """
        Verify UmlClass and UmlNote shapes map to UmlShapeBox geometry, label, and tag.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.position = UmlPosition(x=MOCK_CLASS_X, y=MOCK_CLASS_Y)
        classShape.size = UmlDimensions(width=MOCK_CLASS_WIDTH, height=MOCK_CLASS_HEIGHT)
        classShape.modelClass.name = MOCK_CLASS_NAME

        noteShape: MagicMock = MagicMock(spec=UmlNote)
        noteShape.position = UmlPosition(x=MOCK_NOTE_X, y=MOCK_NOTE_Y)
        noteShape.size = UmlDimensions(width=MOCK_NOTE_WIDTH, height=MOCK_NOTE_HEIGHT)
        noteShape.modelNote.content = MOCK_NOTE_CONTENT

        umlShapes:     UmlShapes     = UmlShapes([cast(UmlClass, classShape), cast(UmlNote, noteShape)])
        umlShapeBoxes: UmlShapeBoxes = self._adapter._createRoutedShapes(umlShapes=umlShapes)

        self.assertEqual(len(umlShapeBoxes), 2)

        classBox: UmlShapeBox = umlShapeBoxes[0]
        self.assertEqual(classBox.x, MOCK_CLASS_X)
        self.assertEqual(classBox.y, MOCK_CLASS_Y)
        self.assertEqual(classBox.width, MOCK_CLASS_WIDTH)
        self.assertEqual(classBox.height, MOCK_CLASS_HEIGHT)
        self.assertEqual(classBox.label, MOCK_CLASS_NAME)
        self.assertIs(classBox.tag, classShape)

        noteBox: UmlShapeBox = umlShapeBoxes[1]
        self.assertEqual(noteBox.x, MOCK_NOTE_X)
        self.assertEqual(noteBox.y, MOCK_NOTE_Y)
        self.assertEqual(noteBox.width, MOCK_NOTE_WIDTH)
        self.assertEqual(noteBox.height, MOCK_NOTE_HEIGHT)
        self.assertEqual(noteBox.label, MOCK_NOTE_CONTENT)
        self.assertIs(noteBox.tag, noteShape)

    def testCreateRoutedShapesSkipsUnsupportedShapes(self):
        """
        Verify shapes other than UmlClass and UmlNote are skipped.
        """
        actorShape: MagicMock = MagicMock(spec=UmlActor)
        linkShape:  MagicMock = MagicMock(spec=UmlAssociation)

        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.position = UmlPosition(x=MOCK_CLASS_X, y=MOCK_CLASS_Y)
        classShape.size = UmlDimensions(width=MOCK_CLASS_WIDTH, height=MOCK_CLASS_HEIGHT)
        classShape.modelClass.name = MOCK_CLASS_NAME

        umlShapes: UmlShapes = UmlShapes([
            cast(UmlActor, actorShape),
            cast(UmlClass, classShape),
            cast(UmlAssociation, linkShape),
        ])
        umlShapeBoxes: UmlShapeBoxes = self._adapter._createRoutedShapes(umlShapes=umlShapes)

        self.assertEqual(len(umlShapeBoxes), 1)
        self.assertIs(umlShapeBoxes[0].tag, classShape)

    def testCreateRoutedShapesSkipsUmlText(self):
        """
        Verify an UmlText shape is skipped and produces no routing boxes.
        """
        textShape: MagicMock = MagicMock(spec=UmlText)

        umlShapes:     UmlShapes     = UmlShapes([cast(UmlText, textShape)])
        umlShapeBoxes: UmlShapeBoxes = self._adapter._createRoutedShapes(umlShapes=umlShapes)

        self.assertEqual(umlShapeBoxes, [])

    def testIndexBoxesByShapeIdEmpty(self):
        """
        Verify indexing an empty UmlShapeBoxes list returns an empty dict.
        """
        emptyBoxes:     UmlShapeBoxes  = UmlShapeBoxes([])
        boxesByShapeId: BoxesByShapeId = self._adapter._indexBoxesByShapeId(umlShapeBoxes=emptyBoxes)

        self.assertEqual(boxesByShapeId, {})

    def testIndexBoxesByShapeIdWithClassAndNote(self):
        """
        Verify boxes tagged with UmlClass and UmlNote are indexed by shape ID.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.id = MOCK_CLASS_ID
        noteShape: MagicMock = MagicMock(spec=UmlNote)
        noteShape.id = MOCK_NOTE_ID

        classBox: UmlShapeBox = UmlShapeBox(x=10, y=20,  width=100, height=50, label=MOCK_CLASS_NAME,  tag=cast(UmlClass, classShape))
        noteBox:  UmlShapeBox = UmlShapeBox(x=200, y=20, width=80,  height=40, label=MOCK_NOTE_CONTENT,tag=cast(UmlNote, noteShape))

        umlShapeBoxes:  UmlShapeBoxes  = UmlShapeBoxes([classBox, noteBox])
        boxesByShapeId: BoxesByShapeId = self._adapter._indexBoxesByShapeId(umlShapeBoxes=umlShapeBoxes)

        self.assertEqual(len(boxesByShapeId), 2)
        self.assertIs(boxesByShapeId[MOCK_CLASS_ID], classBox)
        self.assertIs(boxesByShapeId[MOCK_NOTE_ID], noteBox)

    def testIndexBoxesByShapeIdRaisesOnNoneTag(self):
        """
        Verify boxes whose tag is None raise AssertionError as a developer error.
        """
        untaggedBox: UmlShapeBox = UmlShapeBox(x=0, y=0, width=50, height=50, label='Untagged', tag=None)

        umlShapeBoxes: UmlShapeBoxes = UmlShapeBoxes([untaggedBox])

        with self.assertRaises(AssertionError) as raisedContext:
            self._adapter._indexBoxesByShapeId(umlShapeBoxes=umlShapeBoxes)

        self.assertEqual(str(raisedContext.exception), 'Developer error; No tag for: Untagged')

    def testIndexBoxesByShapeIdRaisesOnDuplicateId(self):
        """
        Verify duplicate shape IDs raise AssertionError as a developer error.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.id = MOCK_DUPLICATE_CLASS_ID

        firstBox:  UmlShapeBox = UmlShapeBox(x=0, y=0,   width=100, height=50, label='First',  tag=cast(UmlClass, classShape))
        secondBox: UmlShapeBox = UmlShapeBox(x=10, y=10, width=100, height=50, label='Second', tag=cast(UmlClass, classShape))

        umlShapeBoxes: UmlShapeBoxes = UmlShapeBoxes([firstBox, secondBox])

        with self.assertRaises(AssertionError) as raisedContext:
            self._adapter._indexBoxesByShapeId(umlShapeBoxes=umlShapeBoxes)

        self.assertEqual(str(raisedContext.exception), f'Developer error; Duplicate shape id: {MOCK_DUPLICATE_CLASS_ID}')


if __name__ == '__main__':
    main()
