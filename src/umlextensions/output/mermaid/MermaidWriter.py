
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

from umlmodel.Method import Methods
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

from umlshapes.ShapeTypes import UmlShapes
from umlshapes.ShapeTypes import UmlLinkGenre
from umlshapes.ShapeTypes import UmlShapeGenre

from umlshapes.links.UmlLink import UmlLink
from umlshapes.links.UmlNoteLink import UmlNoteLink
from umlshapes.links.UmlInterface import UmlInterface
from umlshapes.links.UmlAggregation import UmlAggregation
from umlshapes.links.UmlAssociation import UmlAssociation
from umlshapes.links.UmlComposition import UmlComposition
from umlshapes.links.UmlInheritance import UmlInheritance
from umlshapes.links.UmlLollipopInterface import UmlLollipopInterface

from umlshapes.shapes.UmlNote import UmlNote
from umlshapes.shapes.UmlText import UmlText
from umlshapes.shapes.UmlClass import UmlClass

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

    def translate(self, umlShapes: UmlShapes | ExtendedUmlShapes):

        mermaidString: str              = f'```mermaid{eol}'
        direction:     MermaidDirection = self._preferences.mermaidLayoutDirection
        mermaidString = f'{mermaidString}classDiagram{eol}{indent1}{direction.value}{eol}'

        linkedNoteIds: LinkedNoteIds = self._getLinkedNoteIds(umlShapes=umlShapes)
        linksStanza:   str           = self._generateLinksStanza(umlShapes=umlShapes)

        mermaidString = f'{mermaidString}{linksStanza}'

        for oglObject in umlShapes:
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

    def _mermaidStandaloneNoteStanza(self, umlText: UmlText) -> str:

        pyutText: Text = umlText.modelText
        escapedContent: str = self._escapeNoteContent(pyutText.content)
        generatedString: str = (
            f'{indent1}note "{escapedContent}"{eol}'
        )

        return generatedString

    def _generateStandaloneNoteStanza(self, umlNote: UmlNote) -> str:
        """
        Generates a Mermaid standalone note stanza for an unlinked UmlNote.
        Only notes whose model ID is not in linkedNoteIds should be passed here,
        because notes attached via a UmlNoteLink are already emitted as
        `note for <Class> "..."` in _generateLinksStanza.

        Args:
            umlNote: The unlinked UmlNote shape to emit

        Returns: Mermaid standalone note string
        """

        pyutNote: Note = umlNote.modelNote
        escapedContent: str = self._escapeNoteContent(pyutNote.content)
        generatedString: str = (
            f'{indent1}note "{escapedContent}"{eol}'
        )

        return generatedString

    def _escapeNoteContent(self, content: str) -> str:
        """
        Escapes double quotes in note text using Mermaid's entity code so
        note syntax parses cleanly.

        Args:
            content: Raw note text from the UML model

        Returns: Note text with double quotes escaped
        """
        return content.replace('"', '#quot;')

    def _generateClassStanza(self, umlClass: UmlClass) -> str:
        """

        Args:
            umlClass:  A UmlDiagrammer Class Definition

        Returns:  A Mermaid class definition
        """
        from umlmodel.Class import Class
        pyutClass: Class = umlClass.modelClass

        fields:         Fields  = pyutClass.fields
        fieldsRefrain:  str     = self._generateFieldsRefrain(fields)
        methods:        Methods = pyutClass.methods
        methodsStr:     str     = self._generateMethods(methods)

        if pyutClass.stereotype == Stereotype.NO_STEREOTYPE:
            stereotypeRefrain: str = ''
        else:
            stereotypeRefrain = f'{indent2}<<{pyutClass.stereotype.value}>>{eol}'

        generatedString: str = (
            f'{indent1}class {pyutClass.name} {{ {eol}'
            f'{stereotypeRefrain}'
            f'{fieldsRefrain}'
            f'{methodsStr}'
            f'{indent1}}}{eol}'
        )
        return generatedString

    def _getLinkedNoteIds(self, umlShapes: UmlShapes | ExtendedUmlShapes) -> LinkedNoteIds:
        """
        Collects the model IDs of notes referenced by a UmlNoteLink.

        Because linked and standalone notes are both UmlNote instances in
        umlShapes, translate uses this set to skip notes that were already
        emitted as `note for <Class> "..."` so they are not duplicated as
        standalone notes.

        Args:
            umlShapes: All UML shapes and links to inspect

        Returns: Set of model IDs for notes attached via a UmlNoteLink
        """
        linkedNoteIds: LinkedNoteIds = LinkedNoteIds(set())

        for oglObject in umlShapes:
            match oglObject:
                case UmlNoteLink():
                    pyutLink: Link       = oglObject.modelLink
                    pyutNote: LinkSource = pyutLink.source
                    assert isinstance(pyutNote, Note), 'Diagram error;  Source must be the note'
                    linkedNoteIds.add(pyutNote.id)
                case _:
                    pass

        return linkedNoteIds

    def _generateLinksStanza(self, umlShapes: UmlShapes | ExtendedUmlShapes) -> str:
        """
        Make a pass through creating links
        Args:
            umlShapes:

        Returns:

        """
        linksStanza: str = f'{indent1}%% Links follow{eol}'

        for oglObject in umlShapes:
            linkRefrain: str = ''
            match oglObject:
                case UmlInheritance():
                    linkRefrain = self._getInheritanceLinkRefrain(umlLink=oglObject)
                case UmlAggregation():
                    oglAggregation: UmlAggregation =  oglObject
                    linkRefrain = self._getAssociationLinkRefrain(umlAssociation=oglAggregation, arrowType=MermaidArrow.AGGREGATION_LINK)
                case UmlComposition():
                    oglComposition: UmlComposition = oglObject
                    linkRefrain = self._getAssociationLinkRefrain(umlAssociation=oglComposition, arrowType=MermaidArrow.COMPOSITION_LINK)
                case UmlInterface():
                    oglInterface: UmlInterface = oglObject
                    linkRefrain = self._getRealizationLinkRefrain(oglInterface)
                case UmlNoteLink():
                    oglNoteLink: UmlNoteLink = oglObject
                    linkRefrain = self._getNoteLinkRefrain(oglNoteLink)
                case UmlAssociation():      # Most general needs to be last
                    oglAssociation: UmlAssociation = oglObject
                    linkRefrain = self._getAssociationLinkRefrain(umlAssociation=oglAssociation, arrowType=MermaidArrow.ASSOCIATION_LINK)
                case UmlLollipopInterface():
                    oglInterface2: UmlLollipopInterface = oglObject
                    linkRefrain = self._generateLollipopRefrain(oglInterface2)
                case _:
                    pass        # Ignore non links
            linksStanza += linkRefrain

        return linksStanza

    def _getInheritanceLinkRefrain(self, umlLink: UmlLink) -> str:
        """
        Produces strings of the form:

        Animal<|--Duck

        Where Animal is the parent class and Duck is the subclass

        Args:
            umlLink:  The inheritance link

        Returns:  Mermaid string for inheritance
        """
        pyutLink: Link = umlLink.modelLink

        subClassName:  str = pyutLink.source.name
        baseClassName: str = pyutLink.destination.name
        self.logger.info(f'{subClassName=} {pyutLink.linkType=} {baseClassName=}')

        linkRefrain: str  = (
            f'{indent1}{baseClassName}{MermaidArrow.INHERITANCE_ARROW.value}{subClassName}{eol}'
        )

        return linkRefrain

    def _getRealizationLinkRefrain(self, umlInterface: UmlInterface) -> str:
        pyutLink: Link = umlInterface.modelLink
        interfaceName:   str = pyutLink.source.name
        implementorName: str = pyutLink.destination.name
        linkRefrain: str = (
            f'{indent1}{interfaceName} {MermaidArrow.INTERFACE_LINK.value} {implementorName}{eol}'
        )

        return linkRefrain

    def _getAssociationLinkRefrain(self, umlAssociation: UmlAssociation, arrowType: MermaidArrow) -> str:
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
            umlAssociation:
            arrowType:

        Returns:
        """
        modelLink:       Link = umlAssociation.modelLink
        sourceName:      str  = modelLink.source.name
        destinationName: str  = modelLink.destination.name
        self.logger.info(f'{umlAssociation} {sourceName=} {destinationName=}')

        sourceCardinality, destinationCardinality = self._getCardinalityStrings(modelLink)
        linkParts: List[str] = [sourceName]
        if sourceCardinality != '':
            linkParts.append(sourceCardinality)
        linkParts.append(arrowType.value)
        if destinationCardinality != '':
            linkParts.append(destinationCardinality)
        linkParts.append(destinationName)

        space: str = ' '
        linkRefrain: str = f'{indent1}{space.join(linkParts)}'
        if modelLink.name != '':
            linkRefrain = f'{linkRefrain} : {modelLink.name}'
        linkRefrain = f'{linkRefrain}{eol}'
        return linkRefrain

    def _getNoteLinkRefrain(self, umlNoteLink: UmlNoteLink) -> str:
        """

        Args:
            umlNoteLink: The note link

        Returns:  Mermaid string for a note link
        """
        pyutLink:   Link        = umlNoteLink.modelLink
        destObject: LinkDestination = pyutLink.destination
        pyutNote:   LinkSource      = pyutLink.source

        assert isinstance(pyutNote, Note), 'Diagram error;  Source must be the note'

        escapedContent: str = self._escapeNoteContent(pyutNote.content)
        linkRefrain: str = (
            f'{indent1}note for {destObject.name} "{escapedContent}"{eol}'
        )
        return linkRefrain

    def _generateLollipopRefrain(self, umlLollipopInterface: UmlLollipopInterface) -> str:
        """
        Interface1 ()-- Interface1Impl
        Args:
            umlLollipopInterface:

        Returns:
        """

        pyutInterface: Interface = umlLollipopInterface.modelInterface
        implementors:  Implementors = pyutInterface.implementors

        linkRefrain: str = ''
        for implementor in implementors:
            lollipopRefrain: str = f'{indent1}{pyutInterface.name} {MermaidArrow.LOLLIPOP_LINK.value} {implementor} {eol}'
            linkRefrain += lollipopRefrain

        return linkRefrain

    def _getCardinalityStrings(self, modelLink: Link) -> Tuple[str, str]:
        """

        Args:
            modelLink:

        Returns: A tuple of source, destination cardinality strings

        """
        if modelLink.sourceCardinality == '':
            sourceCardinality: str = ''
        else:
            sourceCardinality = f'"{modelLink.sourceCardinality}"'

        if modelLink.destinationCardinality == '':
            destinationCardinality: str = ''
        else:
            destinationCardinality = f'"{modelLink.destinationCardinality}"'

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

    def _generateMethods(self, methods: Methods) -> str:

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

    def _generateParameters(self, modelMethod: Method) -> str:
        """
        Formats method parameters for Mermaid syntax, including the parameter
        type when present (e.g., `int size`).

        Args:
            modelMethod: The model method whose parameters are being rendered

        Returns: Comma-separated Mermaid parameter list
        """
        parameterParts: List[str] = []

        for parameter in modelMethod.parameters:
            pyutParameter: Parameter = parameter
            paramType:     str       = str(pyutParameter.type.value)
            if paramType == '':
                parameterParts.append(pyutParameter.name)
            else:
                parameterParts.append(f'{paramType} {pyutParameter.name}')

        return ', '.join(parameterParts)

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
