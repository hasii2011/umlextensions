
from typing import List
from typing import NewType
from typing import TypeAlias

from logging import Logger
from logging import getLogger

from orthogonalrouting import ConnectorEndpoint
from orthogonalrouting import ConnectorOrientation
from orthogonalrouting import DEFAULT_MARGIN
from orthogonalrouting import OrthogonalRouter
from orthogonalrouting import RoutingBox
from orthogonalrouting import RoutingResult

from umlshapes.ShapeTypes import UmlShapes

from umlshapes.shapes.UmlClass import UmlClass
from umlshapes.shapes.UmlNote import UmlNote

from umlextensions.IExtensionsFacade import IExtensionsFacade
from umlextensions.extensiontypes.ExtensionDataTypes import Author
from umlextensions.extensiontypes.ExtensionDataTypes import ExtensionName
from umlextensions.extensiontypes.ExtensionDataTypes import Version
from umlextensions.tools.BaseToolExtension import BaseToolExtension
from umlextensions.tools.orthogonallines.OrthogonalLinesAdapter import OrthogonalLinesAdapter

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


class ToolOrthogonalLines(BaseToolExtension):

    def __init__(self, extensionsFacade: IExtensionsFacade):

        super().__init__(extensionsFacade=extensionsFacade)
        self.logger: Logger = getLogger(__name__)

        self._name      = ExtensionName('Orthogonal Lines')
        self._author    = Author('Humberto A. Sanchez II')
        self._version   = Version('1.0')

    def setOptions(self) -> bool:
        return True

    def doAction(self):

        self.logger.info(f'Begin Orthogonal lines')

        selectedUmlShapes: UmlShapes = self._frameInformation.selectedUmlShapes

        orthogonalAdapter: OrthogonalLinesAdapter = OrthogonalLinesAdapter(umlShapes=selectedUmlShapes)

        orthogonalAdapter.doLayout()
    #     umlShapeBoxes: UmlShapeBoxes = self._createRoutedShapes(umlShapes=selectedUmlShapes)
    #
    #     router: OrthogonalRouter = OrthogonalRouter()
    #     router.prepare(items=umlShapeBoxes, maxWidth=1280, maxHeight=960, margin=DEFAULT_MARGIN)
    #
    #     sourceConnector:      ConnectorEndpoint = ConnectorEndpoint(item=umlShapeBoxes[0], orientation=ConnectorOrientation.LEFT)
    #     destinationConnector: ConnectorEndpoint = ConnectorEndpoint(item=umlShapeBoxes[2], orientation=ConnectorOrientation.LEFT)
    #
    #     routingResult: RoutingResult = router.routeConnector(
    #         source=sourceConnector,
    #         destination=destinationConnector
    #     )
    #
    #     self.logger.debug(f'{routingResult=}')
    #
        self.logger.info('End Orthogonal Routing')
