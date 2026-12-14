from abc import ABC, abstractmethod


class BaseDriverProvider(ABC):
    @abstractmethod
    def create_driver(self, **kwargs):
        """Create and return an Appium driver session."""
        raise NotImplementedError
