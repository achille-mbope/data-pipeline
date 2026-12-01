"""Abstraktes interface für Pipeline-Schritte"""
from abc import ABC, abstractmethod
import pandas as pd

class PipelineStep(ABC):
    """
    Abstrakte Basisklasse für einen Pipeline-Schritt. 
    
    Jeder Schritt nimmt einen Dataframe, verarbeitet ihn und gibt
    eineen DataFrame zurück. Die Pipeline kennt nur dieses Interface - 
    nicht die konerete Implementierung (Dependency inversion).
    """
    @abstractmethod
    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        """Verarbeitet den Datenframe und gibt das Ergebnis zurück"""
        raise NotImplementedError("Subclasses must implement the run method.")