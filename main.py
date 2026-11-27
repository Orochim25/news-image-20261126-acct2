#!/usr/bin/env python3
"""Entrypoint: copy the pre-built front page to /output/entry.png.

Stdlib only, no network, deterministic: the same entry.png is copied
on every run, so two runs are byte-identical.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "entry.png"), "/output/entry.png")


if __name__ == "__main__":
    main()
