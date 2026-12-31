
from typing import Optional

from logging import Logger
from logging import getLogger

from pathlib import Path

from wx import OK
from wx import ICON_ERROR
from wx import MessageDialog

from umlio.IOTypes import UmlDocumentType

from umlextensions.IExtensionsFacade import IExtensionsFacade
from umlextensions.extensiontypes.ExtensionDataTypes import Author
from umlextensions.extensiontypes.ExtensionDataTypes import ExtensionDescription
from umlextensions.extensiontypes.ExtensionDataTypes import ExtensionName
from umlextensions.extensiontypes.ExtensionDataTypes import FileSuffix
from umlextensions.extensiontypes.ExtensionDataTypes import FormatName
from umlextensions.extensiontypes.ExtensionDataTypes import Version
from umlextensions.extensiontypes.SingleFileRequestResponse import SingleFileRequestResponse
from umlextensions.output.BaseOutputExtension import BaseOutputExtension
from umlextensions.output.OutputFormat import OutputFormat
from umlextensions.output.mermaid.MermaidWriter import MermaidWriter

FORMAT_NAME:           FormatName           = FormatName('Mermaid')
FILE_SUFFIX:           FileSuffix           = FileSuffix('md')
EXTENSION_DESCRIPTION: ExtensionDescription = ExtensionDescription('Mermaid')


class OutputMermaid(BaseOutputExtension):

    def __init__(self, extensionsFacade: IExtensionsFacade):

        super().__init__(extensionsFacade=extensionsFacade)
        self.logger: Logger = getLogger(__name__)

        self._name    = ExtensionName('UML to Mermaid')
        self._author  = Author('Humberto A. Sanchez II')
        self._version = Version('4.0')

        self._exportResponse: Optional[SingleFileRequestResponse] = None

        self._outputFormat  = OutputFormat(formatName=FORMAT_NAME, fileSuffix=FILE_SUFFIX, description=EXTENSION_DESCRIPTION)

    def setExportOptions(self) -> bool:

        defaultFileName: str = self._preferences.defaultMarkdownName

        self._exportResponse = self.askForFileToExport(defaultFileName=defaultFileName)

        assert self._exportResponse is not None, 'I need something'
        if self._exportResponse.cancelled is True:
            return False
        else:
            return True

    def write(self) -> bool:

        assert self._exportResponse is not None, 'setExportOptions must be called before write'

        ans: bool = True
        if self._frameInformation.diagramType == UmlDocumentType.CLASS_DOCUMENT:
            fqFileName: str = self._exportResponse.fileName
            self.logger.info(f'Export to {fqFileName=}')

            mermaidWriter: MermaidWriter = MermaidWriter(Path(fqFileName), writeCredits=True)
            mermaidWriter.translate(umlShapes=self._frameInformation.selectedUmlShapes)
        else:
            booBoo: MessageDialog = MessageDialog(parent=None, message='Currently Only Class Diagrams export is supported',
                                                  caption='Try Again!', style=OK | ICON_ERROR)
            booBoo.ShowModal()
            ans = False

        return ans
