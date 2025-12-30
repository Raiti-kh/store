import requests
from django.conf import settings

SANDBOX = getattr(settings, "ZARINPAL_SANDBOX", True)

if SANDBOX:
    subdom = "sandbox"
    paysub = "sandbox"
else:
    subdom = "payment"
    paysub = "www"

class ZarinPal:
    ZP_API_REQUEST = f"https://{subdom}.zarinpal.com/pg/v4/payment/request.json" #To request a transaction
    ZP_API_VERIFY = f"https://{subdom}.zarinpal.com/pg/v4/payment/verify.json" #Confirming the transaction after the user returns from the portal
    ZP_API_STARTPAY = f"https://{paysub}.zarinpal.com/pg/StartPay/" + "{authority}"#The address to which the user should be redirected.

    def __init__(self, merchant=None, call_back_url=None):
        self.MERCHANT = merchant or settings.ZARINPAL_MERCHANT_ID #Seller ID = MERCHANT
        self.callbackURL = call_back_url  #The address to which Zarrinpal redirects the user after payment.

    def send_request(self, amount, description, email=None, mobile=None):
        req_data = {
            "merchant_id": self.MERCHANT,
            "amount": amount,
            "callback_url": self.callbackURL,
            "description": description,
            "metadata": {}
        }
        req_header = {"accept": "application/json", "content-type": "application/json"}

        try:
            response = requests.post(self.ZP_API_REQUEST, json=req_data, headers=req_header)
        except Exception as e:
            return {"status": "error", "message": str(e)}

        data = response.json()

        if data.get("data", {}).get("code") == 100:
            authority = data["data"]["authority"] #Transaction ID
            return {
                "status": "pending",
                "payment_url": self.ZP_API_STARTPAY.format(authority=authority)
            }
        else:
            return {"status": "error", "message": data.get("errors", {}).get("message")}
    
    def verify(self, request, amount):
        status = request.GET.get("Status")
        authority = request.GET.get("Authority") 

        if status != "OK":
            return {"transaction": False, "pay": False, "message": "Canceled by user"}

        req_data = {
            "merchant_id": self.MERCHANT,
            "amount": amount,
            "authority": authority
        }
        req_header = {"accept": "application/json", "content-type": "application/json"}

        response = requests.post(self.ZP_API_VERIFY, json=req_data, headers=req_header)
        data = response.json()

        if data.get("data", {}).get("code") == 100:
            return {
                "transaction": True,
                "pay": True,
                "RefID": data["data"]["ref_id"]
            }

        return {"transaction": False, "pay": False, "message": data.get("errors", {}).get("message")}
