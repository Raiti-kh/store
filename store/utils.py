from kavenegar import *



def send_otp_code(phone_number, code):
    try:
        api = KavenegarAPI('4E3557375676533963626B7363614F6D634153476C65557641333973567972384E476A6C2B6756773667633D')
        phone_str = str(phone_number)
        params = { 'sender' : '2000660110', 'receptor': phone_str, 'message' :f'کد تایید شما {code}' }
        response = api.sms_send(params)
        print(response)

    except APIException as e:
        print(e)

    except HTTPException as e:
        print(e)


