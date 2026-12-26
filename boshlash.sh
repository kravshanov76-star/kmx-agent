#!/bin/bash
cd ~/dasturchi-agent
source venv/bin/activate
pkill -f web.py; pkill -f "http.server"; sleep 1
nohup python3 web.py > agent.log 2>&1 &
nohup python3 -m http.server 8000 -d oyin2048 > /dev/null 2>&1 &
nohup python3 -m http.server 8001 -d xarajat > /dev/null 2>&1 &
nohup python3 -m http.server 8002 -d yangilik > /dev/null 2>&1 &
nohup python3 -m http.server 8003 -d parol > /dev/null 2>&1 &
nohup python3 -m http.server 8004 -d loyihalar > /dev/null 2>&1 &
pkill -f tg_agent.py; sleep 1
nohup python3 tg_agent.py > tg_agent.log 2>&1 &
pkill -f "python3 bot.py"; sleep 3; pkill -9 -f "python3 bot.py"; sleep 1
nohup python3 bot.py > bot.log 2>&1 &
