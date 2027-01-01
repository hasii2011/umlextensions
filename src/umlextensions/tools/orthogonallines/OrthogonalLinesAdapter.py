
from typing import Dict
from typing import List
from typing import NewType
from typing import Optional
from typing import TypeAlias

from logging import Logger
from logging import getLogger

from orthogonalrouting import RoutingBox

from umlshapes.ShapeTypes import UmlShapes
from umlshapes.shapes.UmlClass import UmlClass
from umlshapes.shapes.UmlNote import UmlNote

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
