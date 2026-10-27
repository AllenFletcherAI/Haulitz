import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    COMPANY_NAME: str = os.getenv("COMPANY_NAME", "Schäfer & SIS Interlogistik GmbH")
    PARTNER_NAME: str = os.getenv("PARTNER_NAME", "S-Group Global Logistics Network")
    GATEWAY_NAME: str = os.getenv("GATEWAY_NAME", "S-Group Gateway")
    HQ_LOCATION: str = os.getenv("HQ_LOCATION", "Sachsenbrücke, Schuppen 37, D-20457 Hamburg")
    REGISTER_NO: str = os.getenv("REGISTER_NO", "Amtsgericht Siegen HRB 3072")
    PORT_HUB: str = os.getenv("PORT_HUB", "Port of Hamburg (HHLA CTA, CTB, CTT & Eurogate CTH)")
    EORI: str = os.getenv("EORI", "DE-SIS-8921")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./sgroup_gateway.db")
    PORT: int = int(os.getenv("PORT", 8000))
    HOST: str = os.getenv("HOST", "0.0.0.0")

settings = Settings()
