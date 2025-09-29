from abc import ABC, abstractmethod
from typing import Union

class SerivceNowInterface(ABC):

    @abstractmethod
    async def create_business_rule(self) -> Union[dict[str, str], Exception]: 
        pass
    