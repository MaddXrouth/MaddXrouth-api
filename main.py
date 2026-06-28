import asyncio
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import APIKeyHeader
import httpx

app = FastAPI(title="API Emas MaddXrouth")

# 1. Kunci Pengaman API Anda
API_KEY_NAME = "X-KernelX-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=True)
VALID_API_KEYS = {"kunci_rahasia_saya"}

def verify_api_key(api_key: str = Depends(api_key_header)):
    if api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=403, detail="Kunci API Salah!")
    return api_key

# 2. Endpoint Utama untuk Mengambil Harga Emas Secara Live
@app.get("/v1/gold")
async def ambil_harga_emas(symbol: str, token: str = Depends(verify_api_key)):
    if symbol.lower() != "xau_usd":
        raise HTTPException(status_code=404, detail="Simbol tidak didukung")
        
    # Mengambil data harga langsung dari server hulu saat dipanggil
    SOURCE_API_URL = "https://api.coingecko.com/api/v3/simple/price?ids=pax-gold&vs_currencies=usd"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(SOURCE_API_URL, timeout=5.0)
            if response.status_code == 200:
                data = response.json()
                harga_emas = data.get("pax-gold", {}).get("usd", 0)
                
                return {
                    "symbol": "XAU_USD",
                    "price": harga_emas,
                    "status": "Real-Time via Cloud Server"
                }
            else:
                raise HTTPException(status_code=502, detail="Gagal mengambil data dari hulu")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
