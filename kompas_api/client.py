# -*- coding: utf-8 -*-

import pythoncom
from win32com.client import Dispatch, gencache


class KompasModules(object):
    def __init__(self, constants, api5, api7):
        self.constants = constants
        self.api5 = api5
        self.api7 = api7


class KompasClient(object):
    def __init__(self, visible=True):
        self.modules = self._load_modules()
        self.kompas_object = self.modules.api5.KompasObject(
            Dispatch("Kompas.Application.5")._oleobj_.QueryInterface(
                self.modules.api5.KompasObject.CLSID,
                pythoncom.IID_IDispatch,
            )
        )
        self.application = self.modules.api7.IApplication(
            Dispatch("Kompas.Application.7")._oleobj_.QueryInterface(
                self.modules.api7.IApplication.CLSID,
                pythoncom.IID_IDispatch,
            )
        )
        self.application.Visible = visible

    @staticmethod
    def _load_modules():
        constants = gencache.EnsureModule("{75C9F5D0-B5B8-4526-8681-9903C567D2ED}", 0, 1, 0).constants
        api5 = gencache.EnsureModule("{0422828C-F174-495E-AC5D-D31014DBBE87}", 0, 1, 0)
        api7 = gencache.EnsureModule("{69AC2981-37C0-4379-84FD-5DD2F3C0A520}", 0, 1, 0)
        return KompasModules(constants, api5, api7)

    def create_specification_document(self):
        return self.application.Documents.AddWithDefaultSettings(self.modules.constants.ksDocumentSpecification, True)

    def get_active_specification_api5(self):
        return self.kompas_object.SpcActiveDocument()

    def quit(self):
        self.kompas_object.Quit()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.quit()
