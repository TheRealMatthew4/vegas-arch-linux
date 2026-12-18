#!/bin/sh
sleep 3
GSK_RENDERER=gl exec python3 -I /tmp/pf/tux.py >/tmp/pf/tux.log 2>&1
