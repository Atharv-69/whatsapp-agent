from app.services.whatsapp.base import WhatsAppProvider
from app.services.whatsapp.meta_cloud import MetaCloudWhatsAppProvider
from app.services.whatsapp.mock import MockWhatsAppProvider
from app.core.config import settings

_mock_instance = MockWhatsAppProvider()
_meta_instance = MetaCloudWhatsAppProvider()

def get_whatsapp_provider(provider_type: str = None) -> WhatsAppProvider:
    provider = provider_type or settings.WHATSAPP_PROVIDER
    if provider.lower() == "meta":
        return _meta_instance
    return _mock_instance
