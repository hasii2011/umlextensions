
from typing import cast
from typing import Optional

from unittest import main
from unittest.mock import MagicMock

from codeallybasic.UnitTestBase import UnitTestBase

from orthogonalrouting import ConnectorOrientation

from umlshapes.ShapeTypes import UmlLinks
from umlshapes.ShapeTypes import UmlShapes
from umlshapes.ShapeTypes import umlShapesFactory
from umlshapes.links.UmlAssociation import UmlAssociation
from umlshapes.shapes.UmlActor import UmlActor
from umlshapes.shapes.UmlClass import UmlClass
from umlshapes.shapes.UmlNote import UmlNote
from umlshapes.shapes.UmlText import UmlText
from umlshapes.types.Common import EndPositions
from umlshapes.types.UmlDimensions import UmlDimensions
from umlshapes.types.UmlPosition import UmlPosition

from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import ANCHOR_POINT_ADJUSTMENT
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import BoxesByShapeId
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import OrthogonalLinesAdapter
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import ResolvedEndpoints
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import RoutedConnection
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import RoutedConnections
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import UmlShapeBox
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import UmlShapeBoxes

MOCK_NOTE_ID:            str = 'note-1'
MOCK_CLASS_ID:           str = 'class-1'
MOCK_DUPLICATE_CLASS_ID: str = 'dup-1'
MOCK_MISSING_SHAPE_ID:   str = 'missing-1'
MOCK_LINK_ID_FIRST:      str = 'link-1'
MOCK_LINK_ID_SECOND:     str = 'link-2'
MOCK_LINK_ID_SELF_LOOP:  str = 'link-self'
MOCK_LINK_ID_MISSING:    str = 'link-missing'
ADAPTER_LOGGER_NAME:     str = 'umlextensions.tools.orthogonallines.OrthogonalLinesAdapter'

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

MOCK_WIDE_BOX_X:      int = 10
MOCK_WIDE_BOX_Y:      int = 20
MOCK_WIDE_BOX_WIDTH:  int = 200
MOCK_WIDE_BOX_HEIGHT: int = 50

WIDE_BOX_MIN_X:      int = MOCK_WIDE_BOX_X
WIDE_BOX_MAX_X:      int = MOCK_WIDE_BOX_X + MOCK_WIDE_BOX_WIDTH - ANCHOR_POINT_ADJUSTMENT
WIDE_BOX_MIN_Y:      int = MOCK_WIDE_BOX_Y
WIDE_BOX_MAX_Y:      int = MOCK_WIDE_BOX_Y + MOCK_WIDE_BOX_HEIGHT - ANCHOR_POINT_ADJUSTMENT
WIDE_BOX_MID_X:      int = MOCK_WIDE_BOX_X + MOCK_WIDE_BOX_WIDTH // 2
WIDE_BOX_MID_Y:      int = MOCK_WIDE_BOX_Y + MOCK_WIDE_BOX_HEIGHT // 2
NEAR_CORNER_OFFSET:  int = 10
OUTSIDE_EDGE_OFFSET: int = 1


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

    def testDetermineConnectorOrientationFourEdges(self):
        """
        Verify anchors on each box edge map to the matching ConnectorOrientation.
        """
        wideBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_WIDE_BOX_X,
            y=MOCK_WIDE_BOX_Y,
            width=MOCK_WIDE_BOX_WIDTH,
            height=MOCK_WIDE_BOX_HEIGHT,
            label=MOCK_CLASS_NAME,
        )

        self.assertEqual(
            self._adapter._determineConnectorOrientation(umlShapeBox=wideBox, anchorPosition=UmlPosition(x=WIDE_BOX_MIN_X, y=WIDE_BOX_MID_Y)),
            ConnectorOrientation.LEFT,
        )
        self.assertEqual(
            self._adapter._determineConnectorOrientation(umlShapeBox=wideBox, anchorPosition=UmlPosition(x=WIDE_BOX_MAX_X, y=WIDE_BOX_MID_Y)),
            ConnectorOrientation.RIGHT,
        )
        self.assertEqual(
            self._adapter._determineConnectorOrientation(umlShapeBox=wideBox, anchorPosition=UmlPosition(x=WIDE_BOX_MID_X, y=WIDE_BOX_MIN_Y)),
            ConnectorOrientation.TOP,
        )
        self.assertEqual(
            self._adapter._determineConnectorOrientation(umlShapeBox=wideBox, anchorPosition=UmlPosition(x=WIDE_BOX_MID_X, y=WIDE_BOX_MAX_Y)),
            ConnectorOrientation.BOTTOM,
        )

    def testDetermineConnectorOrientationWideBoxNearCorner(self):
        """
        Verify edge distance picks BOTTOM for an off-center bottom anchor on a wide box.
        """
        wideBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_WIDE_BOX_X,
            y=MOCK_WIDE_BOX_Y,
            width=MOCK_WIDE_BOX_WIDTH,
            height=MOCK_WIDE_BOX_HEIGHT,
            label=MOCK_CLASS_NAME,
        )

        orientation: ConnectorOrientation = self._adapter._determineConnectorOrientation(
            umlShapeBox=wideBox,
            anchorPosition=UmlPosition(x=WIDE_BOX_MIN_X + NEAR_CORNER_OFFSET, y=WIDE_BOX_MAX_Y),
        )

        self.assertEqual(orientation, ConnectorOrientation.BOTTOM)

    def testDetermineConnectorOrientationSlightlyOutsideEdges(self):
        """
        Verify anchors 1 px outside each edge still resolve to the nearest side.
        """
        wideBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_WIDE_BOX_X,
            y=MOCK_WIDE_BOX_Y,
            width=MOCK_WIDE_BOX_WIDTH,
            height=MOCK_WIDE_BOX_HEIGHT,
            label=MOCK_CLASS_NAME,
        )

        self.assertEqual(
            self._adapter._determineConnectorOrientation(
                umlShapeBox=wideBox,
                anchorPosition=UmlPosition(x=WIDE_BOX_MIN_X - OUTSIDE_EDGE_OFFSET, y=WIDE_BOX_MID_Y),
            ),
            ConnectorOrientation.LEFT,
        )
        self.assertEqual(
            self._adapter._determineConnectorOrientation(
                umlShapeBox=wideBox,
                anchorPosition=UmlPosition(x=WIDE_BOX_MAX_X + OUTSIDE_EDGE_OFFSET, y=WIDE_BOX_MID_Y),
            ),
            ConnectorOrientation.RIGHT,
        )
        self.assertEqual(
            self._adapter._determineConnectorOrientation(
                umlShapeBox=wideBox,
                anchorPosition=UmlPosition(x=WIDE_BOX_MID_X, y=WIDE_BOX_MIN_Y - OUTSIDE_EDGE_OFFSET),
            ),
            ConnectorOrientation.TOP,
        )
        self.assertEqual(
            self._adapter._determineConnectorOrientation(
                umlShapeBox=wideBox,
                anchorPosition=UmlPosition(x=WIDE_BOX_MID_X, y=WIDE_BOX_MAX_Y + OUTSIDE_EDGE_OFFSET),
            ),
            ConnectorOrientation.BOTTOM,
        )

    def testCollectUniqueLinksDeduplicatesSharedLink(self):
        """
        Verify a link present on both endpoint shapes appears once while distinct links remain.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.id = MOCK_CLASS_ID
        noteShape: MagicMock = MagicMock(spec=UmlNote)
        noteShape.id = MOCK_NOTE_ID

        sharedLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_FIRST,
            sourceShape=classShape,
            destinationShape=noteShape,
        )
        secondLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_SECOND,
            sourceShape=classShape,
            destinationShape=noteShape,
        )

        classShape.links = [sharedLink, secondLink]
        noteShape.links = [sharedLink]

        umlShapes:   UmlShapes = UmlShapes([cast(UmlClass, classShape), cast(UmlNote, noteShape)])
        uniqueLinks: UmlLinks  = self._adapter._collectUniqueLinks(umlShapes=umlShapes)

        self.assertEqual(len(uniqueLinks), 2)
        self.assertIs(uniqueLinks[0], sharedLink)
        self.assertIs(uniqueLinks[1], secondLink)

    def testCollectUniqueLinksSkipsUnsupportedShapes(self):
        """
        Verify non-routed shapes are skipped when collecting unique links.
        """
        actorShape: MagicMock = MagicMock(spec=UmlActor)
        textShape:  MagicMock = MagicMock(spec=UmlText)
        linkShape:  MagicMock = MagicMock(spec=UmlAssociation)

        umlShapes: UmlShapes = UmlShapes([
            cast(UmlActor, actorShape),
            cast(UmlText, textShape),
            cast(UmlAssociation, linkShape),
        ])
        uniqueLinks: UmlLinks = self._adapter._collectUniqueLinks(umlShapes=umlShapes)

        self.assertEqual(uniqueLinks, [])

    def testResolveEndpointBoxesReturnsBothBoxes(self):
        """
        Verify both routing boxes are returned when present and distinct.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.id = MOCK_CLASS_ID
        noteShape: MagicMock = MagicMock(spec=UmlNote)
        noteShape.id = MOCK_NOTE_ID

        classBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_WIDE_BOX_X,
            y=MOCK_WIDE_BOX_Y,
            width=MOCK_WIDE_BOX_WIDTH,
            height=MOCK_WIDE_BOX_HEIGHT,
            label=MOCK_CLASS_NAME,
            tag=cast(UmlClass, classShape),
        )
        noteBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_NOTE_X,
            y=MOCK_NOTE_Y,
            width=MOCK_NOTE_WIDTH,
            height=MOCK_NOTE_HEIGHT,
            label=MOCK_NOTE_CONTENT,
            tag=cast(UmlNote, noteShape),
        )
        boxesByShapeId: BoxesByShapeId = BoxesByShapeId({
            MOCK_CLASS_ID: classBox,
            MOCK_NOTE_ID: noteBox,
        })
        umlLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_FIRST,
            sourceShape=classShape,
            destinationShape=noteShape,
        )

        endpoints: ResolvedEndpoints = self._adapter._resolveEndpointBoxes(
            umlLink=cast(UmlAssociation, umlLink),
            boxesByShapeId=boxesByShapeId,
        )

        self.assertFalse(endpoints.skipLink)
        self.assertIs(endpoints.sourceBox, classBox)
        self.assertIs(endpoints.destinationBox, noteBox)

    def testResolveEndpointBoxesMissingSourceLogsError(self):
        """
        Verify a missing source endpoint logs an error and returns None.
        """
        missingSource: MagicMock = MagicMock(spec=UmlClass)
        missingSource.id = MOCK_MISSING_SHAPE_ID
        noteShape: MagicMock = MagicMock(spec=UmlNote)
        noteShape.id = MOCK_NOTE_ID

        noteBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_NOTE_X,
            y=MOCK_NOTE_Y,
            width=MOCK_NOTE_WIDTH,
            height=MOCK_NOTE_HEIGHT,
            label=MOCK_NOTE_CONTENT,
            tag=cast(UmlNote, noteShape),
        )
        boxesByShapeId: BoxesByShapeId = BoxesByShapeId({MOCK_NOTE_ID: noteBox})
        umlLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_MISSING,
            sourceShape=missingSource,
            destinationShape=noteShape,
        )

        with self.assertLogs(ADAPTER_LOGGER_NAME, level='ERROR'):
            endpoints: ResolvedEndpoints = self._adapter._resolveEndpointBoxes(
                umlLink=cast(UmlAssociation, umlLink),
                boxesByShapeId=boxesByShapeId,
            )

        self.assertTrue(endpoints.skipLink)
        self.assertIsNone(endpoints.sourceBox)
        self.assertIsNone(endpoints.destinationBox)

    def testResolveEndpointBoxesMissingDestinationLogsError(self):
        """
        Verify a missing destination endpoint logs an error and returns None.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.id = MOCK_CLASS_ID
        missingDestination: MagicMock = MagicMock(spec=UmlNote)
        missingDestination.id = MOCK_MISSING_SHAPE_ID

        classBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_CLASS_X,
            y=MOCK_CLASS_Y,
            width=MOCK_CLASS_WIDTH,
            height=MOCK_CLASS_HEIGHT,
            label=MOCK_CLASS_NAME,
            tag=cast(UmlClass, classShape),
        )
        boxesByShapeId: BoxesByShapeId = BoxesByShapeId({MOCK_CLASS_ID: classBox})
        umlLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_MISSING,
            sourceShape=classShape,
            destinationShape=missingDestination,
        )

        with self.assertLogs(ADAPTER_LOGGER_NAME, level='ERROR'):
            endpoints: ResolvedEndpoints = self._adapter._resolveEndpointBoxes(
                umlLink=cast(UmlAssociation, umlLink),
                boxesByShapeId=boxesByShapeId,
            )

        self.assertTrue(endpoints.skipLink)
        self.assertIsNone(endpoints.sourceBox)
        self.assertIsNone(endpoints.destinationBox)

    def testResolveEndpointBoxesSelfLoopLogsWarning(self):
        """
        Verify a self-loop link logs a warning and returns None.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.id = MOCK_CLASS_ID

        classBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_CLASS_X,
            y=MOCK_CLASS_Y,
            width=MOCK_CLASS_WIDTH,
            height=MOCK_CLASS_HEIGHT,
            label=MOCK_CLASS_NAME,
            tag=cast(UmlClass, classShape),
        )
        boxesByShapeId: BoxesByShapeId = BoxesByShapeId({MOCK_CLASS_ID: classBox})
        selfLoopLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_SELF_LOOP,
            sourceShape=classShape,
            destinationShape=classShape,
        )

        with self.assertLogs(ADAPTER_LOGGER_NAME, level='WARNING'):
            endpoints: ResolvedEndpoints = self._adapter._resolveEndpointBoxes(
                umlLink=cast(UmlAssociation, selfLoopLink),
                boxesByShapeId=boxesByShapeId,
            )

        self.assertTrue(endpoints.skipLink)
        self.assertIsNone(endpoints.sourceBox)
        self.assertIsNone(endpoints.destinationBox)

    def testBuildRoutedConnectionComputesOrientations(self):
        """
        Verify a valid link produces a RoutedConnection with expected boxes and orientations.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.id = MOCK_CLASS_ID
        noteShape: MagicMock = MagicMock(spec=UmlNote)
        noteShape.id = MOCK_NOTE_ID

        classBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_WIDE_BOX_X,
            y=MOCK_WIDE_BOX_Y,
            width=MOCK_WIDE_BOX_WIDTH,
            height=MOCK_WIDE_BOX_HEIGHT,
            label=MOCK_CLASS_NAME,
            tag=cast(UmlClass, classShape),
        )
        noteBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_NOTE_X,
            y=MOCK_NOTE_Y,
            width=MOCK_NOTE_WIDTH,
            height=MOCK_NOTE_HEIGHT,
            label=MOCK_NOTE_CONTENT,
            tag=cast(UmlNote, noteShape),
        )
        boxesByShapeId: BoxesByShapeId = BoxesByShapeId({
            MOCK_CLASS_ID: classBox,
            MOCK_NOTE_ID: noteBox,
        })
        endPositions: EndPositions = EndPositions(
            fromPosition=UmlPosition(x=WIDE_BOX_MIN_X + NEAR_CORNER_OFFSET, y=WIDE_BOX_MAX_Y),
            toPosition=UmlPosition(x=MOCK_NOTE_X, y=MOCK_NOTE_Y + MOCK_NOTE_HEIGHT // 2),
        )
        umlLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_FIRST,
            sourceShape=classShape,
            destinationShape=noteShape,
            endPositions=endPositions,
        )

        routedConnection: Optional[RoutedConnection] = self._adapter._buildRoutedConnection(
            umlLink=cast(UmlAssociation, umlLink),
            boxesByShapeId=boxesByShapeId,
        )

        self.assertIsNotNone(routedConnection)
        assert routedConnection is not None
        self.assertIs(routedConnection.umlLink, umlLink)
        self.assertIs(routedConnection.source.item, classBox)
        self.assertEqual(routedConnection.source.orientation, ConnectorOrientation.BOTTOM)
        self.assertIs(routedConnection.destination.item, noteBox)
        self.assertEqual(routedConnection.destination.orientation, ConnectorOrientation.LEFT)

    def testBuildRoutedConnectionReturnsNoneWhenEndpointMissing(self):
        """
        Verify _buildRoutedConnection returns None and logs an error when an endpoint is missing.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.id = MOCK_CLASS_ID
        missingShape: MagicMock = MagicMock(spec=UmlNote)
        missingShape.id = MOCK_MISSING_SHAPE_ID

        classBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_CLASS_X,
            y=MOCK_CLASS_Y,
            width=MOCK_CLASS_WIDTH,
            height=MOCK_CLASS_HEIGHT,
            label=MOCK_CLASS_NAME,
            tag=cast(UmlClass, classShape),
        )
        boxesByShapeId: BoxesByShapeId = BoxesByShapeId({MOCK_CLASS_ID: classBox})
        umlLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_MISSING,
            sourceShape=classShape,
            destinationShape=missingShape,
        )

        with self.assertLogs(ADAPTER_LOGGER_NAME, level='ERROR'):
            routedConnection: Optional[RoutedConnection] = self._adapter._buildRoutedConnection(
                umlLink=cast(UmlAssociation, umlLink),
                boxesByShapeId=boxesByShapeId,
            )

        self.assertIsNone(routedConnection)

    def testCreateRoutedConnectionsCollectsValidAndSkipsInvalid(self):
        """
        Verify valid links are deduplicated and kept while self-loops and missing endpoints are skipped.
        """
        classShape: MagicMock = MagicMock(spec=UmlClass)
        classShape.id = MOCK_CLASS_ID
        noteShape: MagicMock = MagicMock(spec=UmlNote)
        noteShape.id = MOCK_NOTE_ID
        missingShape: MagicMock = MagicMock(spec=UmlClass)
        missingShape.id = MOCK_MISSING_SHAPE_ID

        classBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_WIDE_BOX_X,
            y=MOCK_WIDE_BOX_Y,
            width=MOCK_WIDE_BOX_WIDTH,
            height=MOCK_WIDE_BOX_HEIGHT,
            label=MOCK_CLASS_NAME,
            tag=cast(UmlClass, classShape),
        )
        noteBox: UmlShapeBox = UmlShapeBox(
            x=MOCK_NOTE_X,
            y=MOCK_NOTE_Y,
            width=MOCK_NOTE_WIDTH,
            height=MOCK_NOTE_HEIGHT,
            label=MOCK_NOTE_CONTENT,
            tag=cast(UmlNote, noteShape),
        )
        boxesByShapeId: BoxesByShapeId = BoxesByShapeId({
            MOCK_CLASS_ID: classBox,
            MOCK_NOTE_ID: noteBox,
        })

        endPositions: EndPositions = EndPositions(
            fromPosition=UmlPosition(x=WIDE_BOX_MIN_X + NEAR_CORNER_OFFSET, y=WIDE_BOX_MAX_Y),
            toPosition=UmlPosition(x=MOCK_NOTE_X, y=MOCK_NOTE_Y + MOCK_NOTE_HEIGHT // 2),
        )
        validLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_FIRST,
            sourceShape=classShape,
            destinationShape=noteShape,
            endPositions=endPositions,
        )
        selfLoopLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_SELF_LOOP,
            sourceShape=classShape,
            destinationShape=classShape,
        )
        missingLink: MagicMock = self._makeMockLink(
            linkId=MOCK_LINK_ID_MISSING,
            sourceShape=classShape,
            destinationShape=missingShape,
        )

        classShape.links = [validLink, selfLoopLink, missingLink]
        noteShape.links = [validLink]

        umlShapes: UmlShapes = UmlShapes([cast(UmlClass, classShape), cast(UmlNote, noteShape)])

        with self.assertLogs(ADAPTER_LOGGER_NAME, level='WARNING') as logContext:
            routedConnections: RoutedConnections = self._adapter._createRoutedConnections(
                umlShapes=umlShapes,
                boxesByShapeId=boxesByShapeId,
            )

        self.assertEqual(len(routedConnections), 1)
        connection: RoutedConnection = routedConnections[0]
        self.assertIs(connection.umlLink, validLink)
        self.assertEqual(connection.source.orientation, ConnectorOrientation.BOTTOM)
        self.assertEqual(connection.destination.orientation, ConnectorOrientation.LEFT)
        loggedLevels: set[str] = {record.levelname for record in logContext.records}
        self.assertIn('WARNING', loggedLevels)
        self.assertIn('ERROR', loggedLevels)

    def _makeMockLink(
        self,
        linkId: str,
        sourceShape: MagicMock,
        destinationShape: MagicMock,
        endPositions: Optional[EndPositions] = None,
    ) -> MagicMock:
        """
        Create a mock UML link configured with ID, endpoints, and optional endPositions.
        """
        mockLink: MagicMock = MagicMock(spec=UmlAssociation)
        mockLink.id = linkId
        mockLink.sourceShape = sourceShape
        mockLink.destinationShape = destinationShape
        if endPositions is not None:
            mockLink.endPositions = endPositions
        return mockLink


if __name__ == '__main__':
    main()
