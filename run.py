import os
import uvicorn
from app.config import settings

def main():
    port = int(os.getenv("PORT", getattr(settings, "PORT", 8000)))
    host = os.getenv("HOST", "0.0.0.0")
    env = os.getenv("ENVIRONMENT", "production")
    gateway_name = getattr(settings, "GATEWAY_NAME", "S-Group Gateway")
    company_name = getattr(settings, "COMPANY_NAME", "Schäfer & SIS Interlogistik GmbH")
    
    print("=" * 65)
    print(f"  {gateway_name} - {company_name}")
    print(f"  Seaport Hub: Port of Hamburg (CTA / CTB / CTT / Eurogate CTH)")
    print(f"  Mode: {env.upper()} | Listening on: http://{host}:{port}")
    print("=" * 65)
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        proxy_headers=True,
        forwarded_allow_ips="*"
    )

if __name__ == "__main__":
    main()
