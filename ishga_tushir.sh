#!/bin/bash
cd ~/dasturchi-agent
if curl -s http://127.0.0.1:5000 > /dev/null; then
    xdg-open http://127.0.0.1:5000
else
    source venv/bin/activate
    python3 web.py
fi
