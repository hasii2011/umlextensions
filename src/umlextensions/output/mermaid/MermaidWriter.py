
from typing import Set
from typing import List
from typing import Tuple
from typing import NewType

from logging import Logger
from logging import getLogger

from enum import Enum

from os import linesep as eol

from datetime import datetime

from pathlib import Path

from umlmodel.ReturnType import ReturnType
from umlmodel.Field import Field
from umlmodel.Field import Fields
from umlmodel.Interface import Interface
from umlmodel.Link import Link
from umlmodel.Link import LinkDestination
from umlmodel.Link import LinkSource
from umlmodel.Method import Method
from umlmodel.ModelTypes import Implementors
from umlmodel.Note import Note
from umlmodel.Parameter import Parameter
from umlmodel.Parameter import Type
from umlmodel.Text import Text

from umlmodel.enumerations.Stereotype import Stereotype
from umlmodel.enumerations.Visibility import Visibility
from umlshapes.ShapeTypes import UmlLinkGenre
from umlshapes.ShapeTypes import UmlShapeGenre

from umlshapes.links.UmlAggregation import UmlAggregation
from umlshapes.links.UmlAssociation import UmlAssociation
from umlshapes.links.UmlComposition import UmlComposition
from umlshapes.links.UmlInheritance import UmlInheritance
from umlshapes.links.UmlInterface import UmlInterface
from umlshapes.links.UmlLink import UmlLink

from umlshapes.links.UmlLollipopInterface import UmlLollipopInterface
from umlshapes.links.UmlNoteLink import UmlNoteLink
from umlshapes.shapes.UmlClass import UmlClass
from umlshapes.shapes.UmlNote import UmlNote
from umlshapes.shapes.UmlText import UmlText

from umlextensions.ExtensionsPreferences import ExtensionsPreferences
from umlextensions.output.mermaid.MermaidDirection import MermaidDirection

indent1: str = '    '
indent2: str = f'{indent1}    '
indent3: str = f'{indent2}    '
indent4: str = f'{indent3}    '
indent5: str = f'{indent4}    '

VERSION: str = '1.0'


class MermaidArrow(Enum):
    INHERITANCE_ARROW = '<|--'  # Points to parent class
    AGGREGATION_LINK  = 'o--'   #
    COMPOSITION_LINK  = '*--'   #
    INTERFACE_LINK    = '..|>'  #
    ASSOCIATION_LINK  = '--'
    LOLLIPOP_LINK     = '()--'  # left side is interface, right is implementor


LinkedNoteIds = NewType('LinkedNoteIds', Set[str])
#
# TODO: https://github.com/hasii2011/umlshapes/issues/150
# Will not need this when the above is fixed
#
ExtendedUmlShapes = NewType('ExtendedUmlShapes', List[UmlShapeGenre | UmlLinkGenre | UmlLollipopInterface])
# ExtendedUmlShapes: TypeAlias = List[UmlShapeGenre | UmlLinkGenre | UmlLollipopInterface]


class MermaidWriter:

    def __init__(self, fqFileName: Path, writeCredits: bool = True):
        """

        Args:
            fqFileName:     Fully qualified file name to write to
            writeCredits:   We will always write credits.  Unit tests turn this off
            because of the time stamps
        """
        self.logger: Logger = getLogger(__name__)

        self._fqFileName: Path = fqFileName

        self._preferences: ExtensionsPreferences = ExtensionsPreferences()

        self._writeCredits(writeCredits=writeCredits)

    def translate(self, oglObjects: ExtendedUmlShapes):

        mermaidString: str              = f'```mermaid{eol}'
        direction:     MermaidDirection = self._preferences.mermaidLayoutDirection
        mermaidString = f'{mermaidString}classDiagram{eol}{indent1}{direction.value}{eol}'

        linkedNoteIds: LinkedNoteIds = self._getLinkedNoteIds(oglObjects=oglObjects)
        linksStanza:   str           = self._generateLinksStanza(oglObjects=oglObjects)

        mermaidString = f'{mermaidString}{linksStanza}'

        for oglObject in oglObjects:
            match oglObject:
                case UmlClass():
                    oglClass:  UmlClass  = oglObject
                    generatedString: str = self._generateClassStanza(oglClass)
                    mermaidString += f'{generatedString}'
                case UmlNote():
                    oglNote: UmlNote = oglObject
                    if oglNote.modelNote.id not in linkedNoteIds:
                        generatedString = self._generateStandaloneNoteStanza(oglNote)
                        mermaidString += f'{generatedString}'
                case UmlText():
                    oglText: UmlText = oglObject
                    generatedString = self._mermaidStandaloneNoteStanza(oglText)
                    mermaidString += f'{generatedString}'
                case UmlLink():
                    pass
                case UmlLollipopInterface():
                    pass
                case _:
                    self.logger.warning(f'Unsupported Ogl element: {oglObject}')

        mermaidString += f'```{eol}'
        with self._fqFileName.open(mode='a') as fd:
            fd.write(f'{mermaidString}')

    def _mermaidStandaloneNoteStanza(self, oglText: UmlText) -> str:

        pyutText: Text = oglText.modelText
        generatedString: str = (
            f'{indent1}note "{pyutText.content}"{eol}'
        )

        return generatedString

    def _generateStandaloneNoteStanza(self, oglNote: UmlNote) -> str:
        """
        Generates a Mermaid standalone note stanza for an unlinked UmlNote.
        Only notes whose model ID is not in linkedNoteIds should be passed here,
        because notes attached via a UmlNoteLink are already emitted as
        `note for <Class> "..."` in _generateLinksStanza.

        Args:
            oglNote: The unlinked UmlNote shape to emit

        Returns: Mermaid standalone note string
        """

        pyutNote: Note = oglNote.modelNote
        generatedString: str = (
            f'{indent1}note "{pyutNote.content}"{eol}'
        )

        return generatedString

    def _generateClassStanza(self, umlClass: UmlClass) -> str:
        """

        Args:
            umlClass:  A UmlDiagrammer Class Definition

        Returns:  A Mermaid class definition
        """
        from umlmodel.Class import Class
        pyutClass: Class = umlClass.modelClass

        fields:         Fields       = pyutClass.fields
        fieldsRefrain:  str          = self._generateFieldsRefrain(fields)
        methods:        List[Method] = pyutClass.methods
        methodsStr:     str          = self._generateMethods(methods)

        if pyutClass.stereotype == Stereotype.NO_STEREOTYPE:
            stereotypeRefrain: str = ''
        else:
            stereotypeRefrain = f'{indent2}<<{pyutClass.stereotype.value}>>{eol}'

        generatedString: str = (
            f'{indent1}class {pyutClass.name} {{ {eol}'
            f'{fieldsRefrain}'
            f'{stereotypeRefrain}'
            f'{methodsStr}'
            f'{indent1}}}{eol}'
        )
        return generatedString

    def _getLinkedNoteIds(self, oglObjects: ExtendedUmlShapes) -> LinkedNoteIds:
        """
        Collects the model IDs of notes referenced by a UmlNoteLink.

        Because linked and standalone notes are both UmlNote instances in
        oglObjects, translate uses this set to skip notes that were already
        emitted as `note for <Class> "..."` so they are not duplicated as
        standalone notes.

        Args:
            oglObjects: All UML shapes and links to inspect

        Returns: Set of model IDs for notes attached via a UmlNoteLink
        """
        linkedNoteIds: LinkedNoteIds = LinkedNoteIds(set())

        for oglObject in oglObjects:
            match oglObject:
                case UmlNoteLink():
                    pyutLink: Link       = oglObject.modelLink
                    pyutNote: LinkSource = pyutLink.source
                    assert isinstance(pyutNote, Note), 'Diagram error;  Source must be the note'
                    linkedNoteIds.add(pyutNote.id)
                case _:
                    pass

        return linkedNoteIds

    def _generateLinksStanza(self, oglObjects: ExtendedUmlShapes) -> str:
        """
        Make a pass through creating links
        Args:
            oglObjects:

        Returns:

        """
        linksStanza: str = f'{indent1}%% Links follow{eol}'

        for oglObject in oglObjects:
            linkRefrain: str = ''
            match oglObject:
                case UmlInheritance():
                    linkRefrain = self._getInheritanceLinkRefrain(oglLink=oglObject)
                case UmlAggregation():
                    oglAggregation: UmlAggregation =  oglObject
                    linkRefrain = self._getAssociationLinkRefrain(oglAssociation=oglAggregation, arrowType=MermaidArrow.AGGREGATION_LINK)
                case UmlComposition():
                    oglComposition: UmlComposition = oglObject
                    linkRefrain = self._getAssociationLinkRefrain(oglAssociation=oglComposition, arrowType=MermaidArrow.COMPOSITION_LINK)
                case UmlInterface():
                    oglInterface: UmlInterface = oglObject
                    linkRefrain = self._getRealizationLinkRefrain(oglInterface)
                case UmlNoteLink():
                    oglNoteLink: UmlNoteLink = oglObject
                    linkRefrain = self._getNoteLinkRefrain(oglNoteLink)
                case UmlAssociation():      # Most general needs to be last
                    oglAssociation: UmlAssociation = oglObject
                    linkRefrain = self._getAssociationLinkRefrain(oglAssociation=oglAssociation, arrowType=MermaidArrow.ASSOCIATION_LINK)
                case UmlLollipopInterface():
                    oglInterface2: UmlLollipopInterface = oglObject
                    linkRefrain = self._generateLollipopRefrain(oglInterface2)
                case _:
                    pass        # Ignore non links
            linksStanza += linkRefrain

        return linksStanza

    def _getInheritanceLinkRefrain(self, oglLink: UmlLink) -> str:
        """
        Produces strings of the form:

        Animal<|--Duck

        Where Animal is the parent class and Duck is the subclass

        Args:
            oglLink:  The inheritance link

        Returns:  Mermaid string for inheritance
        """
        pyutLink: Link = oglLink.modelLink

        subClassName:  str = pyutLink.source.name
        baseClassName: str = pyutLink.destination.name
        self.logger.info(f'{subClassName=} {pyutLink.linkType=} {baseClassName=}')

        linkRefrain: str  = (
            f'{indent1}{baseClassName}{MermaidArrow.INHERITANCE_ARROW.value}{subClassName}{eol}'
        )

        return linkRefrain

    def _getRealizationLinkRefrain(self, oglInterface: UmlInterface) -> str:
        pyutLink: Link = oglInterface.modelLink
        interfaceName:   str = pyutLink.source.name
        implementorName: str = pyutLink.destination.name
        linkRefrain: str = (
            f'{indent1}{interfaceName} {MermaidArrow.INTERFACE_LINK.value} {implementorName}{eol}'
        )

        return linkRefrain

    def _getAssociationLinkRefrain(self, oglAssociation: UmlAssociation, arrowType: MermaidArrow) -> str:
        """
        For Composition and Aggregation the diamond is on the source side
        Produces refrains of the form:

        For composition:
        Person "1" *-- "1" Heart

        Where Person is the 'composer' and Heart is the 'composed'

        For aggregation

        Author "1.*" o-- "0.*" Book

        Where Author aggregates Books

        Args:
            oglAssociation:
            arrowType:

        Returns:
        """
        pyutLink:        Link = oglAssociation.modelLink
        sourceName:      str  = pyutLink.source.name
        destinationName: str  = pyutLink.destination.name
        self.logger.info(f'{oglAssociation} {sourceName=} {destinationName=}')

        sourceCardinality, destinationCardinality = self._getCardinalityStrings(pyutLink)
        linkRefrain: str = (
            f'{indent1}{sourceName} {sourceCardinality} {arrowType.value} {destinationCardinality} {destinationName} : {pyutLink.name}{eol}'
        )
        return linkRefrain

    def _getNoteLinkRefrain(self, oglNoteLink: UmlNoteLink) -> str:
        """

        Args:
            oglNoteLink: The note link

        Returns:  Mermaid string for a note link
        """
        pyutLink:   Link        = oglNoteLink.modelLink
        destObject: LinkDestination = pyutLink.destination
        pyutNote:   LinkSource      = pyutLink.source

        assert isinstance(pyutNote, Note), 'Diagram error;  Source must be the note'

        linkRefrain: str = (
            f'{indent1}note for {destObject.name} "{pyutNote.content}"{eol}'
        )
        return linkRefrain

    def _generateLollipopRefrain(self, oglInterface2: UmlLollipopInterface) -> str:
        """
        Interface1 ()-- Interface1Impl
        Args:
            oglInterface2:

        Returns:
        """

        pyutInterface: Interface = oglInterface2.modelInterface
        implementors:  Implementors = pyutInterface.implementors

        linkRefrain: str = ''
        for implementor in implementors:
            lollipopRefrain: str = f'{indent1}{pyutInterface.name} {MermaidArrow.LOLLIPOP_LINK.value} {implementor} {eol}'
            linkRefrain += lollipopRefrain

        return linkRefrain

    def _getCardinalityStrings(self, pyutLink) -> Tuple[str, str]:
        """

        Args:
            pyutLink:

        Returns: A tuple of source, destination cardinality strings

        """
        if pyutLink.sourceCardinality == '':
            sourceCardinality: str = ''
        else:
            sourceCardinality = f'"{pyutLink.sourceCardinality}"'

        if pyutLink.destinationCardinality == '':
            destinationCardinality: str = ''
        else:
            destinationCardinality = f'"{pyutLink.destinationCardinality}"'

        return sourceCardinality, destinationCardinality

    def _generateFieldsRefrain(self, fields: Fields) -> str:
        fieldsRefrain: str = ''
        for field in fields:
            pyutField: Field = field
            visibility: Visibility = pyutField.visibility
            retType:    Type = pyutField.type

            fieldString: str = (
                f'{indent2}{visibility.value}{retType.value} {pyutField.name}{eol}'
            )
            fieldsRefrain += fieldString
        return fieldsRefrain

    def _generateMethods(self, methods: List[Method]) -> str:

        retString: str = f''

        for method in methods:
            pyutMethod: Method     = method
            visibility: Visibility = pyutMethod.visibility
            retType:    ReturnType = pyutMethod.returnType

            parameterString: str = self._generateParameters(pyutMethod)
            methodString: str = (
                f'{indent2}{visibility.value}{retType.value} {pyutMethod.name}'
                f'('
                f'{parameterString}'
                f'){eol}'
            )
            retString += methodString
        return retString

    def _generateParameters(self, pyutMethod: Method) -> str:
        retString: str = ''

        for parameter in pyutMethod.parameters:
            pyutParameter: Parameter = parameter
            parameterString: str = (
                f'{pyutParameter.name}, '
            )
            retString += parameterString
        return retString.strip(', ')

    def _writeCredits(self, writeCredits: bool):

        # ensure it is empty
        with self._fqFileName.open(mode='w') as fd:
            if writeCredits is True:

                fd.write(f'---{eol}')
                fd.write(f'Generated by Mermaid Writer Version: {VERSION}{eol}')

                now:      datetime = datetime.now()  # current date and time
                dateTime: str      = now.strftime('%d %b %Y, %H:%M:%S')

                fd.write(f'{dateTime}{eol}')
                fd.write(f'---{eol}')
            else:
                fd.write('')
