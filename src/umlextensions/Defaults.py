
from codeallybasic.Dimensions import Dimensions

from umlshapes.types.UmlColor import UmlColor
from umlshapes.types.UmlPosition import UmlPosition

from umlextensions.output.mermaid.MermaidDirection import MermaidDirection
from umlextensions.tools.diagramarranger.ArrangerType import ArrangerType
from umlextensions.input.python.InitialShapePosition import InitialShapePosition
from umlextensions.tools.diagramarranger.configpanels.ForceDirectedMethod import ForceDirectedMethod

DEFAULT_GML_FILENAME:  str = 'GmlDump.gml'
DEFAULT_MARKDOWN_NAME: str = 'Mermaid.md'

DEFAULT_ORTHOGONAL_LAYOUT_SIZE:     Dimensions = Dimensions(512, 512)
DEFAULT_ORTHOGONAL_LAYOUT_SIZE_STR: str        = str(DEFAULT_ORTHOGONAL_LAYOUT_SIZE)

DEFAULT_ORTHOGONAL_LAYOUT_TOP_LEFT:     UmlPosition = UmlPosition(x=25, y=25)
DEFAULT_ORTHOGONAL_LAYOUT_TOP_LEFT_STR: str         = str(DEFAULT_ORTHOGONAL_LAYOUT_TOP_LEFT)

DEFAULT_INITIAL_SHAPE_POSITION:     InitialShapePosition = InitialShapePosition(x=20, y=20)
DEFAULT_INITIAL_SHAPE_POSITION_STR: str                  = str(DEFAULT_INITIAL_SHAPE_POSITION)

DEFAULT_SPRING_LAYOUT_CENTER:     UmlPosition = UmlPosition(x=800, y=600)
DEFAULT_SPRING_LAYOUT_CENTER_STR: str         = str(DEFAULT_SPRING_LAYOUT_CENTER)
DEFAULT_SPRING_LAYOUT_METHOD:     str         = ForceDirectedMethod.ENERGY.value

DEFAULT_ARRANGER: ArrangerType = ArrangerType.SPRING

DEFAULT_MERMAID_DIRECTION: str = MermaidDirection.LeftToRight.value

DEFAULT_TIP_TITLE_TEXT_COLOR: str = UmlColor.BLACK.value
DEFAULT_TIP_TEXT_COLOR:       str = UmlColor.BLACK.value
DEFAULT_BALLOON_COLOR:        str = UmlColor.LIGHT_YELLOW.value
