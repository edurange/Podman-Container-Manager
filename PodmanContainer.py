#!/usr/bin/env python3
# Best available resource: https://podman-py.readthedocs.io/en/stable/podman.client.html

### in order to run, the podman client must connect to a socket. a local socket can be started as so:
# systemctl --user enable --now podman.socket
# sudo loginctl enable-linger $USER
# export XDG_RUNTIME_DIR=/run/user/$UID/

''' 
Creates a container using specified parameters, then allows users to interact with 
the container through start, stop, and remove functions or through passed in CLI commands.
'''

import json
from podman import PodmanClient
from podman.errors.exceptions import NotFound
from abc import ABC, abstractmethod
import subprocess

__author__ = ["Justin Rickey", "Jimmy Davis"]
__date__ =    "2025/08/14"
__license__ = "MIT"
__version__ = "0.1.1"
__email__ =  ["justin.rickey2@gmail.com", "jimmy.davis@evergreen.edu"]
__status__ =  "Proof-of-concept"

URI = "unix:///run/user/1000/podman/podman.sock" # 1000 denotes rootless user
IMAGE = "docker://nginx:stable-perl" # default image when creating a container


### Utility functions
def is_client_connected(client):
    return client.ping()

def check_service(client):
    if is_client_connected(client):
        print("service OK")
    else:
        print("service not available")
        raise RuntimeError()

def report_versioning (client):
    version = client.version()
    print("Release: ", version["Version"])
    print("Compatible API: ", version["ApiVersion"]) #Docker compatibility not yet implimented
    print("Podman API: ", version["Components"][0]["Details"]["APIVersion"], "\n")

def print_images(client):
    for image in client.images.list():
        print(image, image.id, "\n")

def print_containers(client):
    for container in client.containers.list(all = True):
        # After a list call you would probably want to reload the container
        # to get the information about the variables such as status.
        # Note that list() ignores the sparse option and assumes True by default.
        container.reload()
        print(container, container.id, "\n")
        print(container, container.status, "\n")

        # available fields
        print(sorted(container.attrs.keys()))

    print(json.dumps(client.df(), indent=4))

def prune_all_containers(client):
    for container in client.containers.list(all = True):
        container.remove(force = True)

def pull_image(client):
    client.images.pull(repository = IMAGE, all_tags = False)

'''
def start_service():
    psswrd = input("Please enter root password")
    subprocess.run("systemctl --user enable --now podman.socket")
    subprocess.run("sudo loginctl enable-linger $USER", input=psswrd)
    subprocess.run("export XDG_RUNTIME_DIR=/run/user/$UID/")
'''

'''
def create_image (client, Path):
    Image = client.images.build(client = client, path = ".")
    return Image[0] # return only the Image object
'''

class AbstractContainer(ABC):
    
    @abstractmethod
    def __init__ (self, name):
        pass
    
    @abstractmethod
    def start(self):                        
        pass                             

    @abstractmethod
    def stop(self):
        pass

    @abstractmethod
    def remove(self):
        pass

class PodmanContainer(AbstractContainer):
    _client=None

    @classmethod
    def create_client(cls):
        try:
            cls._client = PodmanClient(base_url=URI)
        except:
            start_service()
            cls._client = PodmanClient(base_url=URI)

    '''        
    @classmethod
    def service_check(cls):
        while not cls._client.ping(): # type: ignore
            cls.create_client()
    '''

    def __init__(self, name):
        if self._client is None:
            self.create_client()

        try:
            self._container = self._client.containers.get(name) # type: ignore
        except NotFound:
            self._container = self._client.containers.create(   #Configuration information for creating a podman container # type: ignore
                image = self._client.images.list()[0],               #Image object  # type: ignore
                name = name,
                auto_remove = False                 # TRUE: automtatically delete the container when it is closed
            )

    def start(self):                        
        self._container.start()                             

    def stop(self):
        self._container.stop()

    def remove(self):
        self._container.remove()

    def status(self):
        return self._container.status

if __name__ == "__main__":
    # DEMO:

    cont_name = "default2"
    container = PodmanContainer(cont_name)
    client = PodmanContainer._client
    container.start()
    #container.stop()
    #container.remove()

    print(container.status)
    print_containers(client)
    #container.remove()
    
'''
containers.list() ONLY contains running containers by default
perameter "all = True" will list all containers
'''