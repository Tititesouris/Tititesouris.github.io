SSH onto Kindle (get IP from router's connected devices)
```
ssh root@192.168.0.X
```
# Kindle-side Commands
Start Python script in background
```
(python3 /mnt/us/kindle_code.py >/tmp/kindle_code.log 2>&1 </dev/null &)
```
Check if script is running (first number outputted is the PID)
```
ps aux | grep python3
```
Stop the script
```
kill <PID>
```
Read logs
```
cat /tmp/kindle_code.log
```

Exit SSH
```
exit
```