from abc import ABC, abstractmethod


class Provider(ABC):
    """
    an abstract provider class
    """
    @abstractmethod
    def process(self, data_source):
        """
        process the data source
        """
