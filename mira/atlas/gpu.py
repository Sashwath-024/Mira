"""Use only the local Windows GPU wheel for the research CLI."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"data/atlas-gpu"))
import torch


def setup():
    if torch.__version__!="2.15.0+cu132" or not torch.cuda.is_available():
        raise RuntimeError("GPU runtime unavailable")
    torch.manual_seed(42)
    torch.set_num_threads(3)
    torch.set_float32_matmul_precision("high")
    print(torch.__version__,torch.cuda.get_device_name(),flush=True)
