"""Accept only the identical serialized lock. JSON arrays load as lists."""
import json
from . import collect


def design():
    return json.loads(json.dumps(collect.design()))


def resume():
    original=collect.save
    lock=collect.OUT/"lock.json"
    collect.ensure(collect.file(lock)==design(),"changed serialized lock")

    def save(path,value):
        if path==lock:
            value=json.loads(json.dumps(value))
        original(path,value)

    collect.save=save
    try:
        collect.collect(range(15))
    finally:
        collect.save=original


if __name__=="__main__":
    resume()
