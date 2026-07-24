"""The reports domain: tracks chart-rendering activity and summarizes it.

This domain is intentionally independent of the charts domain: it has no
import-time knowledge that charts even exist. It only knows how to record
and list activity entries described in plain primitives. The entrypoint
layer is what connects the two, by calling both domains' use cases after a
chart is rendered - see ``entrypoints/api.py``.
"""
