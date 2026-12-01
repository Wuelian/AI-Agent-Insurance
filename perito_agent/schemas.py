#Entrada y salida de lo que recibe el agente

from typing import Literal
from pydantic import BaseModel, Field



class Siniestro(BaseModel):
    """Información que recibe el perito"""

    id_siniestro: int = Field(description="Identificador del siniestro en el sistema de la aseguradora" )
    descripcion_asegurado: str = Field(description="Relato del asegurado sobre qué ocurrió y qué daños ha sufrido")
    importe_reclamado: float = Field(description="Importe en euros que reclama el asegurado")
    tipo_producto: Literal["auto", "hogar", "salud"] = Field(description="Tipo de póliza a la que pertenece el siniestro")
    contexto: str = Field(description="Circunstancias del siniestro: lugar, fecha y cualquier dato relevante")


class InformeSiniestro(BaseModel):
    """Informe que el perito devuelve a la aseguradora"""

    id_siniestro: int = Field(description="Identificador del siniestro valorado, igual al recibido")
    importe_estimado: float = Field(description="Importe en euros que el perito estima para reparar o compensar los daños")
    danios: str = Field(description="Daños que el perito considera producidos por este siniestro")
    justificacion: str = Field(description="Explicación del perito sobre su valoración y sus conclusiones")
    es_sospechoso: bool = Field(description=(
            "True si hay indicios de fraude: daños incompatibles con el relato, "
            "importe reclamado muy superior al estimado o daños previos al siniestro"))