# -*- coding: utf-8 -*-
from pushsafer import Client, init
import os


class NotificationService:
    PUSHSAFER_PRIVATEKEY_VAR = 'PUSHSAFER_PRIVATEKEY'

    def __init__(self, use_email=False, device_group=None):
        if use_email:
            raise NotImplementedError("Email service was not implemented yet")
        elif device_group is None:
            raise ValueError("Device group shall not be None if PushSafer Service is used")
        elif not isinstance(device_group, str):
            raise TypeError("Device group shall be String")
        self.device_group = device_group
        self.use_email = use_email

        private_key = os.environ.get(self.PUSHSAFER_PRIVATEKEY_VAR)

        if private_key is None:
            raise Exception("Private key for PushSafer service was not found. Please define PUSHSAFER_PRIVATEKEY global variable.")

        init(private_key)
        self.client = Client("")


    def send_notification(self, message):
        if(self.use_email):
            raise NotImplementedError("Email service was not implemented yet")
        else:
            self.client.send_message(
                message["Message"],
                message["Title"],
                self.device_group,
                "81", "41", "2",
                message["URL"],
                message["URL Title"],
                "0", "1", "120", "1200", "0", "", "", "")


if __name__ == "__main__":
    print("Not runnable")