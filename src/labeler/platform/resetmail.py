


import json
import smtplib, ssl
import logging
from smtplib import SMTP as Client

from email.mime.text import MIMEText

LOCAL_DEBUG_MODE = False
PROFILE_PATH = "res/support-profile.json"

PRODUCTION_SERVER = "" #See devel repo
#DEBUG_SERVER = "localhost:8025"
DEBUG_SERVER = "127.0.0.1"

PRODUCTION_PORT = 465  # For SSL
DEBUG_PORT = 8025  # 


def get_server_address(config):
    server_host = PRODUCTION_SERVER
    port = PRODUCTION_PORT
    if config["SERVER"] == "local":
        server_host = DEBUG_SERVER
        port = DEBUG_PORT
    return server_host, port

def send_reset_email(to_email, reset_link, config={}):

    with open(PROFILE_PATH, "r") as f:
        profile = json.load(f)

    if config["SERVER"] == "local":
        send_reset_email_plain(to_email, reset_link, profile, config=config)
        logging.info("Sent plain email with resent link")
    else:
        send_reset_email_ssl(to_email, reset_link, profile, config=config)
        logging.info("Sent SSL email with resent link")
        return
    


def send_reset_email_plain(to_email, reset_link, profile, config={}):
    #host = "::1"
    host, port = get_server_address(config)

    print(host, port)
    client = Client(host, port)
    #print(client.getreply())

    r = client.sendmail(profile["sender"], [to_email], f"""\
From: <{profile["sender"]}>
To: <{to_email}>
Subject: Restablecer contrasenna (2)
Message-ID: <ant>

Este mensaje ha sido enviado desde (nombre de dominio).

Copia y pega el siguiente enlace en tu navegador para restablecer tu contrasenna:

{reset_link}
""")



def send_reset_email_ssl(to_email, reset_link, profile, config={}):

    sender_email = profile["sender"]
    receiver_email = to_email

    content = f"""Este mensaje ha sido enviado desde (nombre de dominio).

Copia y pega el siguiente enlace en tu navegador para restablecer tu contraseña:

{reset_link}"""

    sender = profile["sender"]
    message = MIMEText(content.encode('utf-8'), _charset='utf-8')
    message["Subject"] = "Restablecer contraseña"
    message["From"] = sender
    message["To"] = to_email
    

    # Send email here


    password = profile["password"]

    # Create a secure SSL context
    context = ssl._create_unverified_context()
    #context = ssl.SSLContext(ssl.PROTOCOL_SSLv23)


    server_host, port = get_server_address(config)

    with smtplib.SMTP_SSL(server_host, port, context=context) as server:
        server.login(sender_email, password)
        # TODO: Send email here

        server.sendmail(sender_email, [to_email], message.as_string())
