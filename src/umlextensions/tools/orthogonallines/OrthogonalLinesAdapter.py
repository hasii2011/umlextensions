
from typing import Set
from typing import Dict
from typing import List
from typing import NewType
from typing import Optional
from typing import TypeAlias

from logging import Logger
from logging import getLogger

from dataclasses import dataclass

from orthogonalrouting import ConnectorEndpoint
from orthogonalrouting import ConnectorOrientation
from orthogonalrouting import RoutingBox

from umlshapes.ShapeTypes import UmlLinks
from umlshapes.ShapeTypes import UmlLinkGenre
from umlshapes.ShapeTypes import UmlShapes
from umlshapes.shapes.UmlClass import UmlClass
from umlshapes.shapes.UmlNote import UmlNote
from umlshapes.types.Common import EndPositions
from umlshapes.types.UmlPosition import UmlPosition

ANCHOR_POINT_ADJUSTMENT: int = 1

RoutedUmlShapeType:  TypeAlias = UmlClass | UmlNote
"""
Which UML Shapes we can route around
"""
RoutedUmlShapeTypes: TypeAlias = List[RoutedUmlShapeType]
"""
A container that hold many of the RoutedUmlShapeType's
"""


class UmlShapeBox(RoutingBox[RoutedUmlShapeType]):
    pass


UmlShapeBoxes  = NewType('UmlShapeBoxes', List[UmlShapeBox])
BoxesByShapeId = NewType('BoxesByShapeId', Dict[str, UmlShapeBox])


@dataclass
class ResolvedEndpoints:
    """
    Outcome of resolving a link's source and destination routing boxes.
    """
    sourceBox:      Optional[UmlShapeBox] = None
    destinationBox: Optional[UmlShapeBox] = None
    skipLink:       bool                  = False


@dataclass
class RoutedConnection:
    """
    A unique UML link paired with its source and destination routing endpoints.
    """
    umlLink:     UmlLinkGenre
    source:      ConnectorEndpoint
    destination: ConnectorEndpoint


RoutedConnections = NewType('RoutedConnections', List[RoutedConnection])


class OrthogonalLinesAdapter:
    """
    Adapts OrthogonalRouter to our UML shapes
    """
    def __init__(self, umlShapes: UmlShapes):

        self.logger: Logger = getLogger(__name__)

        self._umlShapes:     UmlShapes     = umlShapes
        self._umlShapeBoxes: UmlShapeBoxes = self._createRoutedShapes(umlShapes=umlShapes)

    def doLayout(self):
        pass

    def _createRoutedShapes(self, umlShapes: UmlShapes) -> UmlShapeBoxes:
        """
        Create router API boxes from the supported UML shapes.

        Args:
            umlShapes:  UML shapes to convert into routing boxes.

        Returns:
            Routing boxes for UmlClass and UmlNote shapes.
        """

        umlShapeBoxes: UmlShapeBoxes = UmlShapeBoxes([])

        for umlShape in umlShapes:

            label:       str
            routedShape: RoutedUmlShapeType
            if isinstance(umlShape, UmlClass):
                routedShape = umlShape
                label = umlShape.modelClass.name
            elif isinstance(umlShape, UmlNote):
                routedShape = umlShape
                label = umlShape.modelNote.content
            else:
                continue

            umlShapeBox: UmlShapeBox = UmlShapeBox(
                x=routedShape.position.x,
                y=routedShape.position.y,
                width=routedShape.size.width,
                height=routedShape.size.height,
                label=label,
                tag=routedShape

            )
            umlShapeBoxes.append(umlShapeBox)

        return umlShapeBoxes

    def _indexBoxesByShapeId(self, umlShapeBoxes: UmlShapeBoxes) -> BoxesByShapeId:
        """
        Index routing boxes by their underlying UML shape ID.

        Args:
            umlShapeBoxes: Routing boxes created from UML shapes.

        Returns:
            Mapping from UML shape ID to its corresponding UmlShapeBox.
        """
        boxesByShapeId: BoxesByShapeId = BoxesByShapeId({})

        for umlShapeBox in umlShapeBoxes:
            routedShape: Optional[RoutedUmlShapeType] = umlShapeBox.tag
            assert routedShape is not None, f'Developer error; No tag for: {umlShapeBox.label}'
            assert routedShape.id not in boxesByShapeId, f'Developer error; Duplicate shape id: {routedShape.id}'
            boxesByShapeId[routedShape.id] = umlShapeBox

        return boxesByShapeId

    def _createRoutedConnections(self, umlShapes: UmlShapes, boxesByShapeId: BoxesByShapeId) -> RoutedConnections:
        """
        Collect unique links connecting routed shapes along with their attachment sides.

        Args:
            umlShapes:      Shapes from the diagram selection.
            boxesByShapeId: Lookup mapping UML shape ID to its UmlShapeBox.

        Returns:
            Unique RoutedConnection entries ready for OrthogonalRouter.
        """
        uniqueLinks:       UmlLinks          = self._collectUniqueLinks(umlShapes=umlShapes)
        routedConnections: RoutedConnections = RoutedConnections([])

        for umlLink in uniqueLinks:
            routedConnection: Optional[RoutedConnection] = self._buildRoutedConnection(
                umlLink=umlLink,
                boxesByShapeId=boxesByShapeId,
            )
            if routedConnection is not None:
                routedConnections.append(routedConnection)

        return routedConnections

    def _collectUniqueLinks(self, umlShapes: UmlShapes) -> UmlLinks:
        """
        Gather distinct links attached to UmlClass and UmlNote shapes.

        Args:
            umlShapes:  Shapes from the diagram selection.

        Returns:
            Deduplicated links keyed by link ID.
        """
        uniqueLinks: UmlLinks = UmlLinks([])
        seenLinkIds: Set[str] = set()

        for umlShape in umlShapes:
            if not isinstance(umlShape, UmlClass) and not isinstance(umlShape, UmlNote):
                continue

            for umlLink in umlShape.links:
                linkId: str = umlLink.id
                if linkId in seenLinkIds:
                    continue
                seenLinkIds.add(linkId)
                uniqueLinks.append(umlLink)

        return uniqueLinks

    def _buildRoutedConnection(self, umlLink: UmlLinkGenre, boxesByShapeId: BoxesByShapeId) -> Optional[RoutedConnection]:
        """
        Build a RoutedConnection for umlLink if both endpoints are routed and distinct.

        Args:
            umlLink:        Link connecting two UML shapes.
            boxesByShapeId: Lookup mapping UML shape ID to its UmlShapeBox.

        Returns:
            A RoutedConnection when valid, or None if missing an endpoint or self-looping.
        """
        endpoints: ResolvedEndpoints = self._resolveEndpointBoxes(
            umlLink=umlLink,
            boxesByShapeId=boxesByShapeId,
        )
        if endpoints.skipLink:
            return None

        sourceBox:      Optional[UmlShapeBox] = endpoints.sourceBox
        destinationBox: Optional[UmlShapeBox] = endpoints.destinationBox
        assert sourceBox is not None, 'Developer error; skipLink is False but sourceBox is None'
        assert destinationBox is not None, 'Developer error; skipLink is False but destinationBox is None'

        endPositions:           EndPositions         = umlLink.endPositions
        sourceOrientation:      ConnectorOrientation = self._determineConnectorOrientation(
            umlShapeBox=sourceBox,
            anchorPosition=endPositions.fromPosition,
        )
        destinationOrientation: ConnectorOrientation = self._determineConnectorOrientation(
            umlShapeBox=destinationBox,
            anchorPosition=endPositions.toPosition,
        )

        return RoutedConnection(
            umlLink=umlLink,
            source=ConnectorEndpoint(item=sourceBox, orientation=sourceOrientation),
            destination=ConnectorEndpoint(item=destinationBox, orientation=destinationOrientation),
        )

    def _resolveEndpointBoxes(
        self,
        umlLink: UmlLinkGenre,
        boxesByShapeId: BoxesByShapeId,
    ) -> ResolvedEndpoints:
        """
        Look up the source and destination routing boxes for umlLink.

        Logs an error if either endpoint is missing from boxesByShapeId and a
        warning if both endpoints resolve to the same box (self-loop).

        Args:
            umlLink:        Link connecting two UML shapes.
            boxesByShapeId: Lookup mapping UML shape ID to its UmlShapeBox.

        Returns:
            ResolvedEndpoints with both boxes when valid, or skipLink=True otherwise.
        """
        linkId:        str = umlLink.id
        sourceId:      str = umlLink.sourceShape.id
        destinationId: str = umlLink.destinationShape.id

        if sourceId not in boxesByShapeId:
            self.logger.error(
                f'Skipping link {linkId}: source endpoint missing from routed shapes '
                f'({sourceId=} -> {destinationId=})'
            )
            return ResolvedEndpoints(skipLink=True)

        if destinationId not in boxesByShapeId:
            self.logger.error(
                f'Skipping link {linkId}: destination endpoint missing from routed shapes '
                f'({sourceId=} -> {destinationId=})'
            )
            return ResolvedEndpoints(skipLink=True)

        sourceBox:      UmlShapeBox = boxesByShapeId[sourceId]
        destinationBox: UmlShapeBox = boxesByShapeId[destinationId]

        if sourceBox is destinationBox:
            self.logger.warning(f'Ignoring self-loop link {linkId} on shape {sourceId}')
            return ResolvedEndpoints(skipLink=True)

        return ResolvedEndpoints(sourceBox=sourceBox, destinationBox=destinationBox)

    def _determineConnectorOrientation(self, umlShapeBox: UmlShapeBox, anchorPosition: UmlPosition) -> ConnectorOrientation:
        """
        Determine which side of umlShapeBox is closest to anchorPosition.

        Uses minimum distance to each of the four box edges (accounting for
        ANCHOR_POINT_ADJUSTMENT on right and bottom edges to match OGL borders).

        Args:
            umlShapeBox:    The connected routing box.
            anchorPosition: The link endpoint coordinates in diagram space.

        Returns:
            The ConnectorOrientation side nearest to anchorPosition.
        """
        # Step 1: Compute the four box edge coordinates (adjust right/bottom to match OGL borders).
        minX: int = umlShapeBox.x
        maxX: int = umlShapeBox.x + umlShapeBox.width - ANCHOR_POINT_ADJUSTMENT
        minY: int = umlShapeBox.y
        maxY: int = umlShapeBox.y + umlShapeBox.height - ANCHOR_POINT_ADJUSTMENT

        # Step 2: Measure perpendicular distance from anchorPosition to each edge.
        leftDist:   int = abs(anchorPosition.x - minX)
        rightDist:  int = abs(anchorPosition.x - maxX)
        topDist:    int = abs(anchorPosition.y - minY)
        bottomDist: int = abs(anchorPosition.y - maxY)

        # Step 3: Find the smallest distance to any edge.
        minDist: int = min(leftDist, rightDist, topDist, bottomDist)

        # Step 4: Map the nearest edge distance to its orientation (tie order: LEFT, RIGHT, TOP, BOTTOM).
        if minDist == leftDist:
            orientation: ConnectorOrientation = ConnectorOrientation.LEFT
        elif minDist == rightDist:
            orientation = ConnectorOrientation.RIGHT
        elif minDist == topDist:
            orientation = ConnectorOrientation.TOP
        else:
            orientation = ConnectorOrientation.BOTTOM

        return orientation
