from typing import List
from typing import NewType

from logging import Logger
from logging import getLogger
from typing import TypeAlias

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

UmlShapeBoxes = NewType('UmlShapeBoxes', List[UmlShapeBox])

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
        Create the router API boxes from
        Args:
            umlShapes:

        Returns:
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
