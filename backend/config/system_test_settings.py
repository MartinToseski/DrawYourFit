from config.settings import *

DEBUG = False

DATABASES["default"]["TEST"] = {

    "MIRROR": "default"

}