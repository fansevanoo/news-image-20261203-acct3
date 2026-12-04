"""Entrypoint: copy the pre-rendered entry.png to /output/entry.png.
Stdlib only.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT = "/output/entry.png"


def main():
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, OUT)


if __name__ == "__main__":
    main()
