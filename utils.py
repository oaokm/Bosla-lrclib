import os

def touch(file_name:str):
    if not os.path.exists(file_name):
        with open(file_name, 'w+') as file:
            file.close()
    else:
        pass
