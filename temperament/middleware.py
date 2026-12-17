from django.conf import settings
from django.middleware.locale import LocaleMiddleware
from django.utils import translation
from django.utils.translation.trans_real import parse_accept_lang_header


class LangueMiddleware(LocaleMiddleware):
    """La langue du navigateur décide (ou le choix FR/EN/RO déjà fait).
    Si le navigateur ne parle ni français ni roumain : anglais."""

    def process_request(self, request):
        langue = translation.get_language_from_request(request)
        if langue == settings.LANGUAGE_CODE and not self.choix_francais(request):
            langue = "en"
        translation.activate(langue)
        request.LANGUAGE_CODE = translation.get_language()

    @staticmethod
    def choix_francais(request):
        if request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME) == settings.LANGUAGE_CODE:
            return True
        entete = request.META.get("HTTP_ACCEPT_LANGUAGE", "")
        return any(code.split("-")[0] == "fr" for code, _ in parse_accept_lang_header(entete))
