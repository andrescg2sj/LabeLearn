
import json
import cherrypy
import os
import logging
from labeler.platform.labelserver import LabelServer
from labeler.platform.taskmanager import TaskManager

CONFIG_FILENAME = "server.conf"
LOG_FILENAME = 'lblsrv.log'

def setup_conf():
    config = dict()
    if os.path.exists(CONFIG_FILENAME):
        with open(CONFIG_FILENAME, "rt") as file_in:
            config = json.load(file_in)
    if not "SERVERMODE" in config:
        config = {"SERVERMODE": "local"}
    return config


def setup_logs(config):
    loglevel = logging.INFO
    levels = {"INFO": logging.INFO, "DEBUG": logging.DEBUG, "WARNING":logging.WARNING, "CRITICAL":logging.CRITICAL}
    
    if "loglevel" in config:
        loglevel = levels[config["loglevel"]]

    #logging.basicConfig(filename=LOG_FILENAME, filemode='w', format='%(name)s - %(levelname)s - %(message)s',level=loglevel)
    logging.basicConfig(format='%(name)s - %(levelname)s - %(message)s',level=loglevel)
    logging.info("INSTANCE:"+ config.get("INSTANCE_ID",""))

if __name__ == '__main__':


    config  = setup_conf()
    setup_logs(config)
    logging.info("Starting Labeler Server")


    if config["SERVERMODE"] == 'production':
        SERVER_HOST = config["host"]
        cherrypy.config.update({'server.socket_host':SERVER_HOST})
        cherrypy.config.update({'server.socket_port': 12345}) #See devel repo    
    else:  
        SERVER_HOST = '127.0.0.1'

    cp_conf = {'/': 
               {'tools.sessions.on': True,
                'tools.staticdir.root': os.path.abspath(os.path.join(os.getcwd(), "stc"))
                },
                '/static': {                    
                    'tools.staticdir.on': True,
                    'tools.staticdir.dir': './public'
                }
            }

    ts = TaskManager()
    cherrypy.quickstart(LabelServer(task_manager=ts,config=config), '/', cp_conf)
