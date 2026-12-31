
from codeallybasic.Dimensions import Dimensions
from codeallybasic.SingletonV3 import SingletonV3
from codeallybasic.DynamicConfiguration import Sections
from codeallybasic.DynamicConfiguration import ValueDescriptions

from umlshapes.types.UmlColor import UmlColor
from umlshapes.types.UmlPosition import UmlPosition
from umlshapes.types.UmlFontFamily import UmlFontFamily

from umlextensions.Defaults import DEFAULT_ARRANGER as DEFAULT_ARRANGER
from umlextensions.Defaults import DEFAULT_GML_FILENAME as DEFAULT_GML_FILENAME
from umlextensions.Defaults import DEFAULT_BALLOON_COLOR as DEFAULT_BALLOON_COLOR
from umlextensions.Defaults import DEFAULT_MARKDOWN_NAME as DEFAULT_MARKDOWN_NAME
from umlextensions.Defaults import DEFAULT_TIP_TEXT_COLOR as DEFAULT_TIP_TEXT_COLOR
from umlextensions.Defaults import DEFAULT_MERMAID_DIRECTION as DEFAULT_MERMAID_DIRECTION
from umlextensions.Defaults import DEFAULT_SPRING_LAYOUT_METHOD as DEFAULT_SPRING_LAYOUT_METHOD
from umlextensions.Defaults import DEFAULT_TIP_TITLE_TEXT_COLOR as DEFAULT_TIP_TITLE_TEXT_COLOR
from umlextensions.Defaults import DEFAULT_SPRING_LAYOUT_CENTER_STR as DEFAULT_SPRING_LAYOUT_CENTER_STR
from umlextensions.Defaults import DEFAULT_INITIAL_SHAPE_POSITION_STR as DEFAULT_INITIAL_SHAPE_POSITION_STR
from umlextensions.Defaults import DEFAULT_ORTHOGONAL_LAYOUT_SIZE_STR as DEFAULT_ORTHOGONAL_LAYOUT_SIZE_STR
from umlextensions.Defaults import DEFAULT_ORTHOGONAL_LAYOUT_TOP_LEFT_STR as DEFAULT_ORTHOGONAL_LAYOUT_TOP_LEFT_STR

from umlextensions.output.mermaid.MermaidDirection import MermaidDirection
from umlextensions.tools.diagramarranger.ArrangerType import ArrangerType
from umlextensions.input.python.InitialShapePosition import InitialShapePosition
from umlextensions.tools.diagramarranger.configpanels.ForceDirectedMethod import ForceDirectedMethod

MODULE_NAME:          str
PREFERENCES_FILENAME: str

MIN_ARF_SPRING_STRENGTH: float
MAX_ARF_SPRING_STRENGTH: float
MIN_ITERATION_STEP_SIZE: float
MAX_ITERATION_STEP_SIZE: float

SECTION_EXTENSIONS:          ValueDescriptions
SECTION_FEATURES:            ValueDescriptions
SECTION_SHAPE_LAYOUT:        ValueDescriptions
SECTION_SPRING_LAYOUT:       ValueDescriptions
SECTION_ARF_LAYOUT:          ValueDescriptions
SECTION_PLANAR_LAYOUT:       ValueDescriptions
SECTION_FORCE_ATLAS2_LAYOUT: ValueDescriptions
SECTION_ARRANGER_COMMON:     ValueDescriptions
SECTION_ARRANGER_TOOLTIP:    ValueDescriptions
SECTION_DEBUG:               ValueDescriptions

EXTENSION_SECTIONS: Sections


class ExtensionsPreferences(metaclass=SingletonV3):
    # Extensions
    sugiyamaStepByStep:      bool
    defaultGMLFilename:      str
    orthogonalLayoutSize:    Dimensions
    orthogonalLayoutTopLeft: UmlPosition
    mermaidLayoutDirection:  MermaidDirection
    defaultMarkdownName:     str

    # Features
    startDirectory:           str
    diagnoseOrthogonalRouter: bool

    # Shape Layout
    initialShapePosition: InitialShapePosition
    xIncrement:           int
    maximumX:             int

    # Spring Layout
    iterations:           int
    frameSizeScaleFactor: int
    optimalNodeDistance:  float
    layoutMethod:         ForceDirectedMethod

    # ARF Layout
    arfMaxIterations:    int
    arfFrameScaleFactor: int
    arfSpringStrength:   float
    iterationStepSize:   float

    # Planar Layout
    planarFrameScaleFactor: int
    positionsScale:         int

    # Force Atlas2 Layout
    atlasMaxIterations:    int
    jitterTolerance:       float
    scalingRatio:          float
    gravity:               float
    distributedAction:     bool
    strongGravity:         bool
    logarithmicAttraction: bool
    preventShapeCrowding:  bool

    # Arranger Common
    layoutCenter:    UmlPosition
    defaultArranger: ArrangerType

    # ArrangerTooltip
    balloonColor:              UmlColor
    balloonTipTitleFontSize:   int
    balloonTipTitleBold:       bool
    balloonTipTitleItalicize:  bool
    balloonTipTitleFontFamily: UmlFontFamily
    balloonTipTitleColor:      UmlColor
    balloonTipTextFontSize:    int
    balloonTipTextBold:        bool
    balloonTipTextItalicize:   bool
    balloonTipTextFontFamily:  UmlFontFamily
    balloonTipTextColor:       UmlColor

    # Debug
    autoSelectAll:         bool
    debugTempFileLocation: bool
