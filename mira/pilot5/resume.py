"""Retry only a failed pre-launch device enumeration, never a generated answer."""
import argparse
import time
from .study import collect


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--large",action="store_true")
    args=parser.parse_args()
    for attempt in range(8):
        try:
            collect(args.large)
            break
        except RuntimeError as exc:
            if str(exc)!="Expected Vulkan device not present" or attempt==7:
                raise
            print("Device enumeration paused",attempt+1,flush=True)
            time.sleep(10)
