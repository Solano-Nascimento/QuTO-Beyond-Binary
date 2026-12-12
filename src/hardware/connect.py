from dotenv import load_dotenv
from iqm.qiskit_iqm import IQMProvider

load_dotenv()

def get_backend(machine="garnet"):
    """Подключение к IQM Resonance. Токен берётся из IQM_TOKEN в .env"""
    provider = IQMProvider("https://resonance.meetiqm.com", quantum_computer=machine)
    return provider.get_backend()