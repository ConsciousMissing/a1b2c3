#!/data/data/com.termux/files/usr/bin/bash
case "" in
  stop) pkill -f run_bridges_daemon.py && echo STOPPED ;;
  log) tail -n 10 bridges.log ;;
  *) nohup python3 run_bridges_daemon.py >bridges.err 2>&1 & echo STARTED ;;
esac
