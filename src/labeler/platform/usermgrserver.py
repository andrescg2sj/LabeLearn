import hashlib
import os
from labeler._version import __version__
from labeler.platform.exercisebrowser import FileIndex
from labeler.platform.interface import LOGIN_REQUIRED, RETURN_LINK
from labeler.platform.resetmail import send_reset_email
from labeler.platform.usermanager import ADMIN_USERNAME, TEST_PASS, TEST_USER, UserManager
from datetime import datetime, timedelta


import logging

import cherrypy
from cherrypy.lib import static

log = logging.getLogger(__name__)
log.setLevel(logging.DEBUG)

EXPIRE_TIME_DELTA = timedelta(minutes=5)

MINIMAL_WELCOME = f"""<html><body>
                    <h2>Te damos la bienvenida</h2>
                    <p>Servidor de etiquetado de ejercicios. Versión {__version__}</p>
                    <a href='/login'>Login</a><br>
                  </body></html>"""

# Helper function to generate a simple session ID
import uuid
def generate_session_id():
    return str(uuid.uuid4())

class UserManagerServer:

    def __init__(self, user_manager=None,config={}):
        #super().__init__()
        self.usrMgr = user_manager
        if user_manager is None:
            self.usrMgr = UserManager()
        self.config = config
        self.sessions = {}
        self.reset_codes = {}
        self.usrMgr.salt = config.get("salt", "")


    def auto_login(self):
        """
        Sample user for testing purposes
        """
        user = TEST_USER
        password = TEST_PASS
        return self.perform_login(user,password)

    def show_profile(self, user):
        html = "basic profile. <br>" +user.info
        return html


    def defaultpage(self,user):
        email = user.email if user.email else "No email set"
        return f"""Hola {user.username}!<br>{self.show_profile(user)}
        <p>Opciones de sistema</p>
        <ul>
        <li><a href='/chpass'>Cambiar contraseña</a></li>
        <li>Email registrado: ({email})</li>
        <li><a href='/download'>Descargar datos (json)</a></li>
        <li><a href='/logout'>Logout</a></li>
        </ul>
        """
    
    def generate_reset_code(self, username):

            now = datetime.now()
            expire_time = now + EXPIRE_TIME_DELTA

            info = username + ":" + now.isoformat()
            code = hashlib.md5(info.encode()).hexdigest()

            #self.reset_codes = {"time": now, }
            self.reset_codes[username] = {"expire": expire_time, 
                                        "code": code }
            return code
    
    def generate_reset_link(self, user) -> str:
        code = self.generate_reset_code(user.username)
        #server_host = cherrypy.config.get("server.socket_host")
        server_host = cherrypy.server.socket_host
        url = f"https://{server_host}/resetpw?code={code}"
        return url

    def server_send_reset_email(self, email):
        user = self.usrMgr.get_user_by_email(email)
        logging.info(f"Starting password reset process for user: {user.username} email:{email}")
        if user is None:
            logging.warning("User not found while trying to reset password.")
            return False
        reset_link = self.generate_reset_link(user)
        try:
            send_reset_email(email, reset_link,config=self.config)
        except ConnectionRefusedError as e:
            logging.error("Connectiong refused. Is there a server listening?")
            return False
        except Exception as e:
            logging.error("Error while sending password reset email")
            logging.error(str(e))
            return False
        
        return True

    def find_username_by_code(self, code):
        for username in self.reset_codes:
            if self.reset_codes[username]["code"] == code:
                expire_time = self.reset_codes[username]["expire"]
                now = datetime.now()
                if now > expire_time:
                    return None
                return username
        return None


    @cherrypy.expose
    def resetpw(self, email=None, code=None):
        if code is not None:
            username = self.find_username_by_code(code)
            if username is None:
                return """El enlace es inválido o el plazo del token ha expirado. Por favor, vuelva a solictar el cambio de contraseña."""+ RETURN_LINK
            
            return f"""<html>
        <body>
        <h2>Restablecer contraseña</h2>
        <form method="POST" action="/performreset">
        <input type="hidden" name="code" value="{code}">
        <label>Introduzca su nueva contraseña</label><input type="password" name="password1" ><br/>
        <label>Repita la contraseña</label><input type="password" name="password2" ><br/>
        <input type="submit" value="Enviar">
        </form>
        {RETURN_LINK}
        </body>
        </html>
        """
            
            pass
        elif email is not None:
            logging.info("Reset password for:"+ email)
            self.server_send_reset_email(email)
            return """Si tu email estaba registrado, 
            recibirás un enlace en tu correo para reiniciar tu contraseña.
            """ + RETURN_LINK


        return f"""<html>
        <body>
        <h2>Restablecer contraseña</h2>
        <form method="POST" action="/resetpw">
        <label>Introduzca su email para reiniciar</label><input type="email" name="email" ><br/>
        <input type="submit" value="Enviar" >
        </form>
        {RETURN_LINK}
        </body>
        </html>
        """
            

    @cherrypy.expose
    def performreset(self, code = None, password1 = None, password2 = None):
        """Performs the password reset, using the data from the password reset form.
        This form includes two password fields, to avoid mispellings.

        Args:
            password1 (str): plain password (from first field)
            password2 (str): plain password (from second field)
        """
        if code is None:
            logging.warning("Attempting to reset password without a code.")
            return """Solicitud inválida.""" + RETURN_LINK

        username = self.find_username_by_code(code)
        if username is None:
            logging.warning("Invalid code for password reset:"+code)
            return """Solicitud inválida.""" + RETURN_LINK
        if password1 != password2:
            logging.info("Password change attempt, but passwords were different.")
            return """Las contraseñas no coinciden.""" + RETURN_LINK
        user = self.usrMgr.get_user(username)
        self.usrMgr.reset_password(user, password1)
        return """Contraseña cambiada exitosamente.""" + RETURN_LINK


    @cherrypy.expose
    def adminreset(self, adminname, adminpass, username):
        if self.usrMgr.user_exists(adminname):
            if adminname == ADMIN_USERNAME:
                admin = self.usrMgr.get_secure_user(adminname, adminpass)
                if admin:
                    #perform reset
                    #FIXME: This needs a better design
                    user = self.usrMgr.get_user(username)
                    new_password = username
                    self.usrMgr.reset_password(user, new_password)

                    return "password reset."
        return "nothing done."


    @cherrypy.expose
    def chpass(self,execute=None, oldpass=None,newpass=None,newpassrep=None):
        if self.is_logged_in():
            user = self.get_logged_in_user()
            self.keep_session_alive()
            if execute:
                if oldpass != user.password:
                    return  "La contraseña antigua no es correcta <br>" + RETURN_LINK
                if newpass != newpassrep:
                    return  "Las contraseñas nuevas no coinciden <br>" + RETURN_LINK

                self.usrMgr.reset_password(user, newpass)
                return  "Contraseña actualizada <br>" + RETURN_LINK

            return """<html><body>
                        <h2>Cambiar contraseña</h2>
                        <form method='post' action='/chpass'>
                            Contraseña antigua: <input type='password' name='oldpass'/><br>
                            Contraseña nueva: <input type='password' name='newpass'/><br>
                            Contraseña nueva (repetir): <input type='password' name='newpassrep'/><br>
                            <input type='hidden' name='execute' value='True' />
                            <input type='submit' value="Enviar" />
                        </form>
                    </body></html>"""

            #return self.defaultpage(user)
        return LOGIN_REQUIRED


    
    @cherrypy.expose
    def user(self):
        return self.index()


    @cherrypy.expose
    def index(self):
        if self.is_logged_in():
            user = self.get_logged_in_user()
            self.keep_session_alive()
            return self.defaultpage(user)
        log.debug("No user logged in.")

        if "AUTO_LOGIN" in self.config and self.config["AUTO_LOGIN"]:
            log.debug("auto-login.")
            return self.auto_login()


        # Para opción de registrar nuevo usuario, incluir link a "/register"        


        #return MINIMAL_WELCOME
        return static.serve_file(os.path.abspath("stc/public/welcome.html"), 'text/html')



    @cherrypy.expose
    def register(self, username=None, password=None):
        """
        Register new user (create user)
        """
        if cherrypy.request.method == "POST":
            if not username or not password:
                return "Username and password are required!" + RETURN_LINK
            if self.usrMgr.user_exists(username):
                return "Username already exists!"+ RETURN_LINK
            self.usrMgr.create_user(username, password)
            return "Registration successful! <a href='/login'>Login here</a>."
        return """<html><body>
                    <h2>Register</h2>
                    <form method='post' action='/register'>
                        Username: <input type='text' name='username'/><br>
                        Password: <input type='password' name='password'/><br>
                        <input type='submit' value="Enviar" />
                    </form>
                  </body></html>"""


    @staticmethod
    def email_format(text):
        if "@" in text:
            return True
        return False



    def perform_login(self, username, password):
        #if user and user.password == password:
        user = self.usrMgr.get_secure_user(username, password)
        if user is None and self.email_format(username):
            email = username
            user = self.usrMgr.get_secure_user_by_email(email, password)
        if user:
            session_id = generate_session_id()
            self.sessions[session_id] = user.username
            cherrypy.response.cookie['session_id'] = session_id
            #try:

            if not self.usrMgr.context_ready(user):
                self.usrMgr.load_user_info(user)
            #except:
            #    logging.info("Could not load user info.")
            #return f"Login successful! <a href='/'>Go to your profile</a>."
            return self.defaultpage(user)
        return "Invalid username or password!"

    @cherrypy.expose
    def login(self, username=None, password=None):
        if cherrypy.request.method == "POST":
            if not username or not password:
                return "Username and password are required!"
            return self.perform_login(username,password)
        return """<html><body>
                    <h2>Login</h2>
                    <form method='post' action='/login'>
                        Username: <input type='text' name='username'/><br>
                        Password: <input type='password' name='password'/><br>
                        <input type='submit' value="Acceder" ><br />
                        <a href="/resetpw">¿Olvidaste tu contraseña?</a>
                    </form>
                    <p><a href="/">Inicio</a></p>
                  </body></html>"""

    @cherrypy.expose
    def logout(self):
        session_id = cherrypy.request.cookie.get('session_id')
        if session_id:
            user = self.get_logged_in_user(session_id)
            self.usrMgr.save_user_info(user)
            self.sessions.pop(session_id.value, None)
        return "You have been logged out. <a href='/'>Go to homepage</a>."

    @cherrypy.expose
    def set_info(self, info=None):
        if not self.is_logged_in():
            return "You need to log in first!"
        if cherrypy.request.method == "POST" and info:
            user = self.get_logged_in_user()
            user.info = info
            return "Information updated! <a href='/'>Go back to profile</a>."
        return """<html><body>
                    <h2>Set Information</h2>
                    <form method='post' action='/set_info'>
                        Info: <input type='text' name='info'/><br>
                        <input type='submit'/>
                    </form>
                  </body></html>"""

    def is_logged_in(self):
        session_id = cherrypy.request.cookie.get('session_id')
        return session_id and session_id.value in self.sessions

    def get_logged_in_user(self,session_id=None):
        if not session_id:
            session_id = cherrypy.request.cookie.get('session_id')
        if session_id:
            username = self.sessions.get(session_id.value)
            if username:
                return self.usrMgr.get_user(username)
        return None

    def keep_session_alive(self):
        session_id = cherrypy.request.cookie.get('session_id')
        cherrypy.response.cookie['session_id'] = session_id