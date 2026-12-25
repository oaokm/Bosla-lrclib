
from config import config
import os

__main_path__ = os.path.dirname(__file__)

os.chdir(os.path.dirname(os.path.realpath(__file__)))

from tamga import Tamga

class logicError:
    pass


class logger:
    def __init__(self, _show_debugging_message=False, _showLogToConsole=True):
        os.makedirs('./logs', exist_ok=True)
        self._show_debugging_message = _show_debugging_message or config.debug
        logFile = os.path.join(__main_path__, config.loggerTextFilePath)
        
        if not os.path.exists(logFile):
            try:
                from utils import touch

                touch(logFile)
            except ImportError:
                with open(logFile, 'x+') as file:
                    file.close()

        self.logger = Tamga(
            logToFile=True,
            logToJSON=False,
            logFile=logFile,
            logToConsole=_showLogToConsole,
        )
        self.levels = ['info', 'warning', 'error', 'success', 'debug', 'critical']



    def write(self, level:str, message:str):
        if level in self.levels and message:
            match level:
                case 'info':
                    self.logger.info(message)
                case 'warning':
                    self.logger.warning(message)
                case 'error':
                    self.logger.error(message)
                case 'success':
                    self.logger.success(message)
                case 'debug':
                    if config.debug: self.logger.debug(message)
                case 'critical':
                    self.logger.critical(message)
                case _:
                    self.logger.custom(level=level, message=message , color='gray')
        else:
            self.logger.custom(level=level, message=message , color='gray')

        

if __name__ == '__main__':
    message = "This is test for `/plugin/logger.py` file"
    logger().write(
        level='debug',
        message=message,
        db_body={
            'd': 'world'
        }
    )

