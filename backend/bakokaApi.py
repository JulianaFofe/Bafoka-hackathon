import requests

BASE_URL = "https://sandbox.bafoka.network/api"
API_KEY = "26|EK4h4oPS9xwfzmJpYAQhtNtIzDMwEKEGRxn5R60I"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

def get_products():
    try:
        resp = requests.get(f"{BASE_URL}/products", headers=headers)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        return {"error": f"Failed to get products: {resp.text}"}
    except Exception as e:
        return {"error": str(e)}

def buy_product(product_id: str, buyer: str):
    try:
        resp = requests.post(
            f"{BASE_URL}/buy",
            headers=headers,
            json={"product_id": product_id, "buyer": buyer}
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        return {"error": f"Failed to buy product: {resp.text}"}
    except Exception as e:
        return {"error": str(e)}

def mint_voucher_bakoke(to: str, amount: int):
    try:
        resp = requests.post(
            f"{BASE_URL}/mint",
            headers=headers,
            json={"to": to, "amount": amount}
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        return {"error": f"Failed to mint voucher: {resp.text}"}
    except Exception as e:
        return {"error": str(e)}
